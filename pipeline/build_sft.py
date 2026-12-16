"""Generate SFT dataset v2.1 dengan teacher model (Qwen2.5-7B/3B/0.5B).

Output: ``data/sft_v21/rows_raw.jsonl`` + ``outputs/reports/sft_generation.json``.
Tidak ada padding: kuota modul diturunkan bila chunk tidak cukup, dan build gagal
bila total <3000 baris.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter, deque
from datetime import datetime, timezone
from pathlib import Path

from backend.prompts import ANSWER_CONTRACT
from pipeline.validate_sft import (
    check_names,
    check_numbers,
    normalize_ws,
    overlap_ratio,
    tokenize,
)

BASE_DIR = Path(__file__).resolve().parent.parent
KB_PATH = BASE_DIR / "data" / "kb" / "kb_all.jsonl"
OUT_DIR = BASE_DIR / "data" / "sft_v21"
REPORT_PATH = BASE_DIR / "outputs" / "reports" / "sft_generation.json"
DEFAULT_TEACHER = "hf:Qwen/Qwen2.5-7B-Instruct"
FALLBACK_TEACHER = "hf:Qwen/Qwen2.5-3B-Instruct"
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"

QUESTION_TYPES = (
    "definition", "cause_effect", "explanation", "comparison",
    "procedure", "analogy", "critical_thinking", "uncertainty",
)
QUOTAS = {1: 1750, 3: 1750, 4: 1500}

SYSTEM_PROMPT = (
    "Anda penulis dataset SFT untuk Nalar Warga. Keluarkan hanya satu objek JSON valid.\n"
    "Aturan:\n"
    "- Pertanyaan 4-30 kata, alami seperti warga bertanya, dan WAJIB diakhiri \"?\".\n"
    "- Jangan memakai frasa \"Tolong jelaskan\", \"Sebagai warga awam\", \"Apa yang perlu saya pahami\", "
    "\"Bisa jelaskan\", atau \"Apa yang dimaksud dengan\" kecuali jenis definition dan maksimal 1 dari 5 baris.\n"
    "- Jawaban 50-160 kata (minimal 18, maksimal 220), prosa sederhana, netral, langsung menjawab.\n"
    "- Jangan memakai label \"Inti:\", \"Batas:\", atau \"Sumber:\" dan jangan menulis sitasi.\n"
    "- Jangan menambah fakta, angka, nama, pasal, atau peristiwa yang tidak ada di KUTIPAN.\n"
    "- Sertakan 1-3 kutipan persis dari KUTIPAN pada field \"evidence\".\n"
    "- Field \"evidence\" HARUS array berisi 1-3 string kutipan persis; bukan satu string, bukan objek.\n"
    "- Kembalikan JSON dengan field \"question\", \"answer\", \"evidence\", \"topic\", "
    "\"question_type\", \"confidence\".\n"
    "- Field \"question_type\" WAJIB persis sama dengan nilai JENIS (contoh: cause_effect); "
    "jangan diterjemahkan atau diganti.\n"
    "- Jika KUTIPAN tidak cukup, kembalikan {\"skip\": true, \"reason\": \"...\"}."
)

USER_TEMPLATE = (
    "MODUL: {module_id}\n"
    "SUMBER: {source_title} halaman {page_start}-{page_end}\n"
    "JENIS: {question_type}\n"
    "PANDUAN: {guidance}\n"
    "PANJANG: pertanyaan 4-30 kata diakhiri '?'; jawaban 50-160 kata.\n"
    "KUTIPAN:\n{chunk_text}"
)

TYPE_GUIDE = {
    "definition": "jelaskan arti konsep yang ada di kutipan",
    "cause_effect": "jelaskan sebab dan akibat yang disebut di kutipan",
    "explanation": "jelaskan cara atau proses bekerja menurut kutipan",
    "comparison": "bandingkan dua konsep yang benar-benar ada di kutipan",
    "procedure": "jelaskan langkah atau tahapan yang ada di kutipan",
    "analogy": "ibaratkan dengan kehidupan sehari-hari, beri label \"Ibaratnya\", jangan menambah fakta",
    "critical_thinking": "jelaskan cara menilai atau memeriksa klaim/program menurut kutipan",
    "uncertainty": "jelaskan apa yang belum diketahui dan cara memverifikasinya",
}

FORBIDDEN_STARTS = (
    "tolong jelaskan", "sebagai warga awam", "apa yang perlu saya pahami",
    "bisa jelaskan", "apa yang dimaksud dengan",
)
FORBIDDEN_QUESTION_WORDS = ("dokumen", "kutipan", "sumber", "halaman", "chunk", ".pdf", ".txt")
STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "untuk", "dengan", "adalah", "itu", "ini", "apa",
    "bagaimana", "mengapa", "dalam", "pada", "sebagai", "atau", "juga", "akan", "tidak",
    "bisa", "saya", "kita", "para", "oleh", "agar", "karena", "jika", "saat", "warga",
}


def _now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def slugify(text: str, module_id: int) -> str:
    words = [w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if w not in STOPWORDS]
    slug = "-".join(words[:4]).strip("-")
    return slug or f"modul-{module_id}"


def allocate_types(total: int) -> dict[str, int]:
    base, remainder = divmod(total, len(QUESTION_TYPES))
    return {name: base + (1 if i < remainder else 0) for i, name in enumerate(QUESTION_TYPES)}


def build_user_prompt(chunk: dict, question_type: str) -> str:
    return USER_TEMPLATE.format(
        module_id=chunk["module_id"],
        source_title=chunk["source_title"],
        page_start=chunk["page_start"],
        page_end=chunk["page_end"],
        question_type=question_type,
        guidance=TYPE_GUIDE[question_type],
        chunk_text=chunk["text"],
    )


def parse_json(text: str):
    candidates = [text.strip()]
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = [line for line in stripped.splitlines() if not line.strip().startswith("```")]
        candidates.append("\n".join(lines).strip())
    for candidate in candidates:
        try:
            value = json.loads(candidate)
        except Exception:
            continue
        if isinstance(value, dict):
            return value
    return None


def _starts_forbidden(question: str) -> str | None:
    low = question.lower().strip()
    for phrase in FORBIDDEN_STARTS:
        if low.startswith(phrase):
            return phrase
    return None


def validate_generated(payload: dict, chunk: dict, question_type: str,
                       phrase_counts: Counter) -> tuple[dict | None, str]:
    """Validasi baris teacher sebelum masuk rows_raw. Return (row, reason)."""
    if payload.get("skip"):
        return None, f"skip:{str(payload.get('reason', ''))[:80]}"
    for key in ("question", "answer", "evidence", "question_type"):
        if key not in payload:
            return None, f"field_hilang:{key}"
    # Label guru dicatat apa adanya; `question_type` baris tetap jenis yang diminta prompt
    # (dipakai untuk stratifikasi split). Ketidaksesuaian dilaporkan di report, bukan
    # dibuang, agar acceptance tidak runtuh hanya karena guru menulis label berbeda.
    teacher_type = str(payload.get("question_type") or "").strip()
    if not teacher_type:
        return None, "field_hilang:question_type"
    question = str(payload["question"]).strip()
    answer = str(payload["answer"]).strip()
    evidence = payload["evidence"]
    if isinstance(evidence, str):
        evidence = [evidence]
    if not isinstance(evidence, list) or not evidence:
        return None, "evidence_jumlah"
    evidence = evidence[:3]
    if not question.endswith("?") or not 4 <= len(question.split()) <= 30:
        return None, f"pertanyaan_panjang:{len(question.split())}"
    low_q = question.lower()
    if any(word in low_q for word in FORBIDDEN_QUESTION_WORDS):
        return None, "pertanyaan_menyebut_sumber"
    phrase = _starts_forbidden(question)
    if phrase:
        allowed = question_type == "definition" and phrase_counts[phrase] < 0.05 * max(
            1, sum(phrase_counts.values()))
        if not allowed:
            return None, f"frasa_template:{phrase[:24]}"
    words = len(answer.split())
    if not 18 <= words <= 220:
        return None, f"jawaban_panjang:{words}"
    if re.search(r"(?im)^\s*(inti|batas|sumber)\s*:", answer):
        return None, "label_terlarang"
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", answer) if s.strip()]
    if not 1 <= len(sentences) <= 8:
        return None, "jumlah_kalimat"
    if any(len(s.split()) > 45 for s in sentences):
        return None, "kalimat_terlalu_panjang"
    if not all(isinstance(e, str) for e in evidence):
        return None, "evidence_bukan_string"
    evidence = [normalize_ws(e) for e in evidence]
    if any(not 40 <= len(e) <= 300 for e in evidence):
        return None, "evidence_panjang"
    haystack = normalize_ws(chunk["text"])
    if any(e not in haystack for e in evidence):
        return None, "evidence_bukan_kutipan"
    if sum(len(e) for e in evidence) < 80:
        return None, "evidence_total_pendek"
    if overlap_ratio(answer, chunk["text"] + " " + " ".join(evidence)) < 0.30:
        return None, "overlap_konten"
    source_blob = chunk["text"] + " " + " ".join(evidence)
    if check_numbers(answer, source_blob):
        return None, "angka_tidak_ada_di_sumber"
    if check_names(answer, source_blob):
        return None, "nama_tidak_ada_di_sumber"

    topic = str(payload.get("topic") or "").strip()
    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", topic) or not 2 <= len(topic.split("-")) <= 5:
        topic = slugify(question, chunk["module_id"])
    confidence = payload.get("confidence") if payload.get("confidence") in ("high", "medium", "low") else "medium"
    if phrase:
        phrase_counts[phrase] += 1

    row = {
        "id": "",
        "module_id": chunk["module_id"],
        "question_type": question_type,
        "teacher_question_type": teacher_type,
        "topic": topic,
        "source_title": chunk["source_title"],
        "source_url": chunk["source_url"],
        "source_file": chunk["source_file"],
        "page_start": chunk["page_start"],
        "page_end": chunk["page_end"],
        "access_date": chunk["access_date"],
        "chunk_id": chunk["chunk_id"],
        "chunk_text": chunk["text"],
        "question": question,
        "answer": answer,
        "messages": [
            {"role": "system", "content": ANSWER_CONTRACT},
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ],
        "evidence": evidence,
        "confidence": confidence,
        "answer_style": "prose",
        "generation_method": "sft-v2.1-teacher",
        "source_verified": True,
        "validation_status": "valid",
        "human_reviewed": False,
        "review_status": "auto_validated",
        "reviewed_by": "",
        "reviewed_at": None,
        "review_note": "Lolos validasi otomatis pipeline v2.1; menunggu review manusia.",
    }
    return row, "ok"


class HFTeacher:
    """Teacher HF: 4-bit bila CUDA+bitsandbytes, selain itu float32/float16."""

    def __init__(self, model_id: str, max_new_tokens=512, device=None):
        self.model_id = model_id
        self.max_new_tokens = max_new_tokens
        self.device = device
        self.model = None
        self.tokenizer = None
        self._load()

    def _load(self):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        dtype = torch.float32
        load_kwargs = {}
        if torch.cuda.is_available():
            dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
            try:
                from transformers import BitsAndBytesConfig

                load_kwargs["quantization_config"] = BitsAndBytesConfig(
                    load_in_4bit=True, bnb_4bit_quant_type="nf4",
                    bnb_4bit_compute_dtype=dtype, bnb_4bit_use_double_quant=True)
            except Exception:
                load_kwargs["torch_dtype"] = dtype
        else:
            load_kwargs["torch_dtype"] = torch.float32
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_id, trust_remote_code=True)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.tokenizer.padding_side = "left"
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_id, device_map="auto" if torch.cuda.is_available() else None,
            trust_remote_code=True, **load_kwargs)
        if not torch.cuda.is_available():
            self.model.to("cpu")
        self.model.eval()

    def generate(self, messages_list, temperature=0.7, max_new_tokens=None):
        import torch

        prompt_texts = [
            self.tokenizer.apply_chat_template(messages, tokenize=False,
                                               add_generation_prompt=True)
            for messages in messages_list
        ]
        encoded = self.tokenizer(prompt_texts, return_tensors="pt", padding=True,
                                 truncation=True, max_length=4096)
        device = next(self.model.parameters()).device
        encoded = {k: v.to(device) for k, v in encoded.items()}
        with torch.no_grad():
            output = self.model.generate(
                **encoded,
                max_new_tokens=max_new_tokens or self.max_new_tokens,
                do_sample=True,
                temperature=temperature,
                top_p=0.9,
                repetition_penalty=1.1,
                pad_token_id=self.tokenizer.pad_token_id,
            )
        prompt_len = encoded["input_ids"].shape[1]
        return [self.tokenizer.decode(row[prompt_len:], skip_special_tokens=True).strip()
                for row in output]


class OllamaTeacher:
    """Teacher via Ollama `/api/chat` (CPU/GPU lokal, tanpa PyTorch).

    Dipakai untuk membangun dataset di laptop/PC tanpa GPU: quantized GGUF 3B
    berjalan di RAM ±2 GB, bukan fp32 12 GB.
    """

    def __init__(self, model_tag: str, base_url="http://127.0.0.1:11434",
                 max_new_tokens=512, num_ctx=4096, timeout=900, json_mode=True):
        self.model_tag = model_tag
        self.base_url = base_url.rstrip("/")
        self.max_new_tokens = max_new_tokens
        self.num_ctx = num_ctx
        self.timeout = timeout
        self.json_mode = json_mode
        self._check()

    def _check(self):
        import requests
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=10)
            r.raise_for_status()
        except Exception as exc:
            raise RuntimeError(
                f"Ollama tidak dapat dihubungi di {self.base_url}: {exc}. "
                "Jalankan `ollama serve` lebih dulu.") from exc
        tags = {m.get("name") for m in r.json().get("models", [])}
        if self.model_tag not in tags:
            raise RuntimeError(
                f"Model '{self.model_tag}' belum ada di Ollama. "
                f"Jalankan: ollama pull {self.model_tag}")

    def generate(self, messages_list, temperature=0.7, max_new_tokens=None):
        import requests
        outputs = []
        for messages in messages_list:
            payload = {
                "model": self.model_tag,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_predict": int(max_new_tokens or self.max_new_tokens),
                    "num_ctx": self.num_ctx,
                },
            }
            if self.json_mode:
                payload["format"] = "json"
            r = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=self.timeout)
            r.raise_for_status()
            outputs.append(((r.json().get("message") or {}).get("content") or "").strip())
        return outputs


def load_teacher(spec: str, max_new_tokens=512):
    if spec.startswith("hf:"):
        return HFTeacher(spec[3:], max_new_tokens=max_new_tokens)
    if spec.startswith("ollama:"):
        return OllamaTeacher(spec[7:], max_new_tokens=max_new_tokens)
    raise ValueError(f"teacher tidak didukung: {spec} (pakai hf:<repo> atau ollama:<tag>)")


_NOISE_PATTERNS = (re.compile(r"10\.\d{4}/"), re.compile(r"https?://", re.I))
_BOILERPLATE = (
    "dilarang keras menerjemahkan", "tanpa izin tertulis dari penerbit",
    "hak cipta dilindungi", "all rights reserved", "daftar isi", "daftar pustaka",
)


def chunk_is_clean(text: str) -> bool:
    """False untuk chunk pendek, berisi DOI/URL, atau boilerplate penerbit."""
    if len(text) < 300:
        return False
    if any(pattern.search(text) for pattern in _NOISE_PATTERNS):
        return False
    low = text.lower()
    return not any(marker in low for marker in _BOILERPLATE)


def load_chunks():
    if not KB_PATH.exists():
        raise FileNotFoundError(f"{KB_PATH} belum ada; jalankan build_kb dulu")
    raw_rows = [json.loads(line) for line in KB_PATH.read_text(encoding="utf-8").splitlines()
                if line.strip()]
    rows = [row for row in raw_rows if chunk_is_clean(row.get("text", ""))]
    removed = len(raw_rows) - len(rows)
    if removed:
        print(f"Filter chunk: {removed} dibuang (pendek/DOI/URL/boilerplate)", flush=True)
    by_module = {}
    for module_id in QUOTAS:
        subset = [r for r in rows if r["module_id"] == module_id]
        subset.sort(key=lambda r: (r["module_id"], r["doc_id"], r["page_start"], r["chunk_id"]))
        random.Random(42 + module_id).shuffle(subset)
        by_module[module_id] = subset
    return rows, by_module


def effective_quotas(by_module, limit=None, quota_mode="balanced"):
    available = {m: len(by_module.get(m, [])) for m in QUOTAS}
    # Satu chunk menghasilkan paling banyak satu baris; kuota tidak boleh melebihi chunk.
    quotas = {m: min(QUOTAS[m], available[m]) for m in QUOTAS}
    if quota_mode == "balanced" and quotas[4] < QUOTAS[4]:
        low = min(quotas.values())
        quotas = {m: low for m in QUOTAS}
    total = sum(quotas.values())
    if limit:
        scale = min(1.0, limit / max(1, total))
        quotas = {m: max(0, int(round(q * scale))) for m, q in quotas.items()}
        scale_sum = sum(quotas.values())
        if scale_sum < limit:
            for m in QUOTAS:
                if sum(quotas.values()) >= limit:
                    break
                quotas[m] += 1
    return quotas, available


def run(teacher_spec=DEFAULT_TEACHER, fallback_spec=FALLBACK_TEACHER, limit=None,
        out=None, batch_size=4, seed=42, max_new_tokens=512, attempts=4,
        max_chunks=None, quota_mode="balanced"):
    # Kontrak jawaban (18-220 kata + evidence + objek JSON) tidak mungkin selesai di
    # bawah ~300 token. Budget lebih kecil membuat semua output terpotong menjadi
    # "json_invalid" dan generation menghabiskan jam GPU tanpa satu baris valid.
    if max_new_tokens < 320:
        raise ValueError(
            f"max_new_tokens={max_new_tokens} terlalu kecil untuk kontrak v2.1: jawaban "
            "18-220 kata + 1-3 evidence kutipan + objek JSON. Gunakan minimal 320, "
            "disarankan 512."
        )
    started = time.time()
    out_dir = Path(out) if out else OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_path = out_dir / "rows_raw.jsonl"
    all_chunks, by_module = load_chunks()
    quotas, available = effective_quotas(by_module, limit, quota_mode)
    target = sum(quotas.values())
    if target < 3000 and not limit:
        raise RuntimeError(f"Target {target} < 3000; build digagalkan (tanpa padding). "
                           f"Chunk tersedia: {available}")

    print(f"Teacher: {teacher_spec} | target: {target} | kuota: {quotas}")
    teacher = None
    teacher_used = teacher_spec
    try:
        teacher = load_teacher(teacher_spec, max_new_tokens)
    except Exception as exc:
        print(f"PERINGATAN: teacher utama gagal dimuat: {type(exc).__name__}: {exc}")
        if fallback_spec and fallback_spec != teacher_spec:
            teacher = load_teacher(fallback_spec, max_new_tokens)
            teacher_used = fallback_spec

    type_counts = {m: allocate_types(quotas[m]) for m in quotas}
    queues = {}
    for module_id, counts in type_counts.items():
        items = [t for t, n in counts.items() for _ in range(n)]
        random.Random(seed + module_id).shuffle(items)
        queues[module_id] = deque(items)

    phrase_counts = Counter()
    seen_questions = set()
    seen_answers = set()
    rows = []
    stats = {"attempted": 0, "valid": 0, "skipped": 0, "reasons": Counter(),
             "type_attempts": Counter(), "teacher_types": Counter(),
             "type_matches": 0, "type_mismatches": 0}
    dropped_no_type = 0
    dropped_chunks = 0

    for module_id in (1, 3, 4):
        quota = quotas[module_id]
        produced = 0
        chunks = by_module.get(module_id, [])
        index = 0
        retry: deque = deque()
        while produced < quota and (retry or index < len(chunks)):
            if max_chunks is not None and stats["attempted"] >= max_chunks:
                break
            batch = []
            while len(batch) < batch_size and produced < quota:
                if max_chunks is not None and stats["attempted"] + len(batch) >= max_chunks:
                    break
                if retry:
                    chunk, attempts_done = retry.popleft()
                elif index < len(chunks):
                    chunk, attempts_done = chunks[index], 0
                    index += 1
                else:
                    break
                if not queues[module_id]:
                    dropped_no_type += 1
                    break
                batch.append((chunk, attempts_done, queues[module_id].popleft()))
            if not batch:
                break
            messages_list = [
                [{"role": "system", "content": SYSTEM_PROMPT},
                 {"role": "user", "content": build_user_prompt(chunk, qtype)}]
                for chunk, _, qtype in batch
            ]
            try:
                outputs = teacher.generate(messages_list, temperature=0.7)
            except Exception as exc:
                print(f"PERINGATAN generate gagal: {exc}")
                outputs = [""] * len(batch)
            for (chunk, attempts_done, qtype), text in zip(batch, outputs):
                stats["attempted"] += 1
                stats["type_attempts"][qtype] += 1
                payload = parse_json(text) if text else None
                if payload is None:
                    retry_text = ""
                    try:
                        retry_text = teacher.generate(
                            [[{"role": "system", "content": SYSTEM_PROMPT},
                              {"role": "user", "content": build_user_prompt(chunk, qtype)}]],
                            temperature=0.3)[0]
                    except Exception:
                        pass
                    payload = parse_json(retry_text) if retry_text else None
                row, reason = (None, "json_invalid") if payload is None else validate_generated(
                    payload, chunk, qtype, phrase_counts)
                if row is None and str(reason).split(":")[0] in (
                        "jawaban_panjang", "pertanyaan_panjang"):
                    perbaikan = build_user_prompt(chunk, qtype) + (
                        "\n\nPERBAIKAN WAJIB: pertanyaan 4-30 kata dan diakhiri '?'. "
                        "Jawaban 50-160 kata (minimal 18, maksimal 220). Pertahankan evidence "
                        "persis dari KUTIPAN dan kembalikan objek JSON yang sama.")
                    try:
                        fix_text = teacher.generate(
                            [[{"role": "system", "content": SYSTEM_PROMPT},
                              {"role": "user", "content": perbaikan}]],
                            temperature=0.3)[0]
                    except Exception:
                        fix_text = ""
                    if fix_text:
                        payload_fix = parse_json(fix_text)
                        if payload_fix is not None:
                            row_fix, reason_fix = validate_generated(
                                payload_fix, chunk, qtype, phrase_counts)
                            if row_fix is not None:
                                row, reason = row_fix, "ok"
                if row is not None:
                    key = normalize_ws(row["question"].lower())
                    if key in seen_questions:
                        row, reason = None, "pertanyaan_duplikat"
                if row is not None:
                    key_a = normalize_ws(row["answer"].lower())
                    if key_a in seen_answers:
                        row, reason = None, "jawaban_duplikat"
                if row is None:
                    stats["reasons"][reason] += 1
                    queues[module_id].append(qtype)
                    stats["skipped"] += 1
                    if attempts_done + 1 < attempts:
                        retry.append((chunk, attempts_done + 1))
                    else:
                        dropped_chunks += 1
                    continue
                if produced >= quota:
                    queues[module_id].append(qtype)
                    continue
                seen_questions.add(normalize_ws(row["question"].lower()))
                seen_answers.add(normalize_ws(row["answer"].lower()))
                rows.append(row)
                produced += 1
                stats["valid"] += 1
                stats["teacher_types"][row["teacher_question_type"]] += 1
                if row["teacher_question_type"] == row["question_type"]:
                    stats["type_matches"] += 1
                else:
                    stats["type_mismatches"] += 1
                if stats["valid"] % 10 == 0:
                    print(f"progress: {stats['valid']} baris valid "
                          f"({time.time() - started:.0f}s)", flush=True)
                    _write_jsonl(rows_path, rows)
            top_reason = stats["reasons"].most_common(1)
            elapsed_s = time.time() - started
            rate = stats["valid"] / max(1, stats["attempted"])
            remaining = max(0, sum(quotas.values()) - stats["valid"])
            per_attempt = elapsed_s / max(1, stats["attempted"])
            eta_min = (remaining / max(rate, 0.05)) * per_attempt / 60
            print(f"batch: attempted={stats['attempted']} valid={stats['valid']} "
                  f"({rate:.0%}) skip={stats['skipped']} elapsed={elapsed_s:.0f}s "
                  f"eta~{eta_min:.0f}m top={top_reason[0] if top_reason else '-'}",
                  flush=True)
            if stats["attempted"] >= 40 and stats["valid"] == 0:
                raise RuntimeError(
                    "Tidak ada output teacher yang valid setelah "
                    f"{stats['attempted']} percobaan; alasan terbanyak: "
                    f"{dict(stats['reasons'].most_common(3))}. Periksa kualitas teacher "
                    "dan max_new_tokens sebelum mengulang."
                )
            if stats["attempted"] >= 100 and stats["valid"] / stats["attempted"] < 0.10:
                raise RuntimeError(
                    f"Acceptance terlalu rendah: {stats['valid']}/{stats['attempted']} (<10%). "
                    f"Alasan terbanyak: {dict(stats['reasons'].most_common(3))}. "
                    "Hentikan generation; periksa prompt/teacher sebelum mengulang."
                )
        print(f"modul {module_id}: {produced}/{quota} baris "
              f"(chunk dipakai {index}/{len(chunks)})", flush=True)

    _write_jsonl(rows_path, rows)
    report = {
        "version": "2.1",
        "generated_at": _now(),
        "teacher": teacher_used,
        "teacher_requested": teacher_spec,
        "target": target,
        "quotas": quotas,
        "quota_mode": quota_mode,
        "available_chunks": available,
        "produced": len(rows),
        "produced_by_module": dict(Counter(r["module_id"] for r in rows)),
        "produced_by_type": dict(Counter(r["question_type"] for r in rows)),
        "attempted": stats["attempted"],
        "valid": stats["valid"],
        "skipped": stats["skipped"],
        "skip_reasons": dict(stats["reasons"].most_common()),
        "type_attempts": dict(stats["type_attempts"]),
        "teacher_question_type_top": dict(stats["teacher_types"].most_common(10)),
        "teacher_type_matches": stats["type_matches"],
        "teacher_type_mismatches": stats["type_mismatches"],
        "dropped_no_type": dropped_no_type,
        "dropped_chunks_after_retries": dropped_chunks,
        "elapsed_s": round(time.time() - started, 1),
        "batch_size": batch_size,
        "attempts": attempts,
        "max_chunks": max_chunks,
        "max_new_tokens": teacher.max_new_tokens if teacher else max_new_tokens,
        "output": str(rows_path),
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    return report


def _write_jsonl(path: Path, rows):
    with Path(path).open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate dataset SFT v2.1.")
    parser.add_argument("--teacher", default=DEFAULT_TEACHER)
    parser.add_argument("--fallback-teacher", default=FALLBACK_TEACHER)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--max-new-tokens", type=int, default=512)
    parser.add_argument("--attempts", type=int, default=4,
                        help="Percobaan jenis per chunk (default 4 sesuai rencana).")
    parser.add_argument("--max-chunks", type=int, default=None,
                        help="Batas jumlah percobaan chunk (untuk smoke test).")
    parser.add_argument("--quota-mode", choices=("balanced", "max-available"),
                        default="balanced",
                        help="balanced: turunkan semua modul ke min(chunk); "
                             "max-available: tiap modul sampai batas chunk tersedia.")
    args = parser.parse_args(argv)
    report = run(args.teacher, args.fallback_teacher, args.limit, args.out,
                 args.batch_size, args.seed, args.max_new_tokens, args.attempts,
                 args.max_chunks, args.quota_mode)
    print(json.dumps({k: report[k] for k in
                      ("produced", "produced_by_module", "produced_by_type", "skipped",
                       "elapsed_s", "teacher")}, ensure_ascii=False, indent=2))
    return 0 if report["produced"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
