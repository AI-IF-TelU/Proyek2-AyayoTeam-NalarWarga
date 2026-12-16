"""Validator dataset SFT Nalar Warga v2.1.

Dipakai sebelum split (``validate_sft``) dan sesudah split (``validate_dataset``).
Aturan hard-fail mengikuti rencana v2.1; laporan ditulis ke
``outputs/reports/dataset_validation.json``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from backend.prompts import ANSWER_CONTRACT

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_PATH = BASE_DIR / "outputs" / "reports" / "dataset_validation.json"
MODULES = {1, 3, 4}
QUESTION_TYPES = {
    "definition", "cause_effect", "explanation", "comparison",
    "procedure", "analogy", "critical_thinking", "uncertainty",
}
TEMPLATE_PHRASES = (
    "Tolong jelaskan", "Sebagai warga awam", "Apa yang perlu saya pahami",
    "Bisa jelaskan", "Apa yang dimaksud dengan",
)
QUESTION_BANNED = ("dokumen", "kutipan", "sumber", "halaman", "chunk", ".pdf", ".txt")
REQUIRED_FIELDS = (
    "id", "module_id", "question_type", "topic", "source_title", "source_url",
    "source_file", "page_start", "page_end", "access_date", "chunk_id", "messages",
    "answer", "answer_style", "generation_method", "source_verified",
    "validation_status", "human_reviewed", "review_status", "reviewed_by",
    "reviewed_at", "review_note",
)
STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "untuk", "dengan", "adalah", "itu", "ini", "apa",
    "bagaimana", "mengapa", "dalam", "pada", "sebagai", "atau", "juga", "akan", "tidak",
    "bisa", "saya", "kita", "para", "oleh", "agar", "karena", "jika", "saat", "warga",
    "the", "and", "of", "to", "a", "an", "is", "are",
}
MONTHS = {
    "januari", "februari", "maret", "april", "mei", "juni", "juli", "agustus",
    "september", "oktober", "november", "desember",
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december",
}
# Kata umum yang sering muncul berkapital di awal kalimat; bukan nama diri.
COMMON_CAP_WORDS = {
    "warga", "badan", "pemerintah", "pemerintahan", "pemilu", "demokrasi", "politik",
    "indonesia", "negara", "rakyat", "partai", "kandidat", "pemilih", "kpu", "bawaslu",
    "dpr", "dpd", "dprd", "presiden", "menteri", "gubernur", "bupati", "wali", "kota",
    "undang", "peraturan", "pasal", "ayat", "informasi", "publik", "keterbukaan",
    "partisipasi", "pengawasan", "pengaduan", "musrenbang", "anggaran", "kebijakan",
    "layanan", "masyarakat", "kegiatan", "proses", "sistem", "lembaga", "hak", "kewajiban",
    "ini", "itu", "dalam", "dengan", "untuk", "pada", "sebagai", "jika", "karena",
    "demikian", "selain", "oleh", "namun", "tetapi", "jadi", "maka", "apabila", "ketika",
    "setelah", "sebelum", "berikut", "pertama", "kedua", "ketiga", "contoh", "misalnya",
    "hal", "cara", "langkah", "tujuan", "manfaat", "dampak", "fungsi", "tugas", "peran",
    "jenis", "bentuk", "serta", "bagi", "secara", "umum", "khusus", "seperti", "yaitu",
    "bahwa", "dapat", "harus", "wajib", "perlu", "akan", "sudah", "telah", "belum",
    "masih", "juga", "hanya", "lebih", "paling", "sangat", "cukup", "semua", "setiap",
    "beberapa", "banyak", "sedikit",
}
ARTIFACTS = ("<<<PAGE", "\ufffd", "ITI IK", "Was DAN")
_TOKEN_RE = re.compile(r"[a-z0-9]+")
_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def tokenize(text: str):
    return _TOKEN_RE.findall((text or "").lower())


def content_tokens(text: str):
    return [t for t in tokenize(text) if t not in STOPWORDS]


def overlap_ratio(answer: str, source: str) -> float:
    answer_tokens = set(content_tokens(answer))
    if not answer_tokens:
        return 0.0
    return len(answer_tokens & set(content_tokens(source))) / len(answer_tokens)


def _sentence_split(text: str):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text or "") if s.strip()]


def _capitalized_ngrams(text: str):
    """Frasa 2+ kata berkapital yang bukan di awal kalimat."""
    names = set()
    for sentence in _sentence_split(text):
        tokens = re.findall(r"[A-Za-zÀ-ÿ]+", sentence)
        for i in range(len(tokens) - 1):
            if tokens[i][:1].isupper() and tokens[i + 1][:1].isupper():
                phrase = f"{tokens[i]} {tokens[i + 1]}"
                words = [w.lower() for w in phrase.split()]
                if phrase.lower() in MONTHS:
                    continue
                if words[0] in COMMON_CAP_WORDS:
                    continue
                names.add(phrase)
    return names


def check_numbers(answer: str, source: str) -> list[str]:
    missing = []
    haystack = source.lower()
    for number in _NUMBER_RE.findall(answer):
        cleaned = number.rstrip(".")
        if cleaned and cleaned.lower() not in haystack:
            missing.append(cleaned)
    return missing


def check_names(answer: str, source: str) -> list[str]:
    missing = []
    haystack = source.lower()
    for phrase in _capitalized_ngrams(answer):
        if phrase.lower() not in haystack:
            missing.append(phrase)
    return missing


def has_artifacts(text: str) -> bool:
    if any(mark in (text or "") for mark in ARTIFACTS):
        return True
    if re.search(r"[一-鿿぀-ヿ]", text or ""):
        return True
    if re.search(r"[■□▪▫●○◆◇★☆※]{2,}", text or ""):
        return True
    return False


class EmbeddingChecker:
    """Cosine pertanyaan/jawaban; dimatikan bila model tidak dapat dimuat."""

    def __init__(self, model_name="intfloat/multilingual-e5-small"):
        self.model = None
        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(model_name)
        except Exception:
            self.model = None

    @property
    def available(self):
        return self.model is not None

    def max_cosine(self, texts, threshold):
        if not self.model or len(texts) < 2:
            return 0.0
        import numpy as np

        vectors = self.model.encode(texts, batch_size=32, normalize_embeddings=True,
                                    convert_to_numpy=True, show_progress_bar=False)
        best = 0.0
        chunk = 512
        for start in range(0, len(vectors), chunk):
            block = np.asarray(vectors[start:start + chunk], dtype="float32")
            sims = block @ np.asarray(vectors, dtype="float32").T
            for row in range(sims.shape[0]):
                sims[row, start + row] = -1.0
            if sims.size:
                best = max(best, float(sims.max()))
            if best > threshold:
                return best
        return best


def _validate_row(row: dict, embedder: EmbeddingChecker | None, checks_ctx: dict) -> list[str]:
    errors = []
    for field in REQUIRED_FIELDS:
        if field not in row:
            errors.append(f"field_hilang:{field}")
    if errors:
        return errors

    if row["module_id"] not in MODULES:
        errors.append("module_id")
    if row["question_type"] not in QUESTION_TYPES:
        errors.append("question_type")
    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", str(row["topic"])):
        errors.append("topic_slug")
    elif not 2 <= len(str(row["topic"]).split("-")) <= 5:
        errors.append("topic_panjang")

    messages = row.get("messages") or []
    if [m.get("role") for m in messages] != ["system", "user", "assistant"]:
        errors.append("messages_urutan")
    else:
        if normalize_ws(messages[0].get("content", "")) != normalize_ws(ANSWER_CONTRACT):
            errors.append("messages_system_bukan_kontrak")
        if messages[2].get("content") != row["answer"]:
            errors.append("messages_assistant_bukan_answer")
        question = messages[1].get("content", "")
    question = row.get("question", messages[1].get("content", "") if len(messages) > 1 else "")
    answer = row.get("answer", "")

    if row.get("answer_style") != "prose":
        errors.append("answer_style")
    if row.get("generation_method") != "sft-v2.1-teacher":
        errors.append("generation_method")
    if re.search(r"(?im)^\s*(inti|batas|sumber)\s*:", answer):
        errors.append("label_terlarang")

    words = question.split()
    if not 4 <= len(words) <= 30:
        errors.append("pertanyaan_panjang")
    if not question.strip().endswith("?"):
        errors.append("pertanyaan_tanya")
    if any(word in question.lower() for word in QUESTION_BANNED):
        errors.append("pertanyaan_menyebut_sumber")
    for phrase in TEMPLATE_PHRASES:
        if question.lower().startswith(phrase.lower()):
            checks_ctx["phrase_counts"][phrase] += 1
            break

    answer_words = answer.split()
    minimum = 18
    if not minimum <= len(answer_words) <= 220:
        errors.append("jawaban_panjang")
    sentences = _sentence_split(answer)
    if not 1 <= len(sentences) <= 8:
        errors.append("jumlah_kalimat")
    if any(len(s.split()) > 45 for s in sentences):
        errors.append("kalimat_terlalu_panjang")
    if has_artifacts(answer):
        errors.append("artefak_ocr")

    evidence = row.get("evidence") or []
    if not 1 <= len(evidence) <= 3:
        errors.append("evidence_jumlah")
    else:
        chunk_text = normalize_ws(row.get("chunk_text", ""))
        for item in evidence:
            cleaned = normalize_ws(item)
            if not 40 <= len(cleaned) <= 300:
                errors.append("evidence_panjang")
                break
            if cleaned not in chunk_text:
                errors.append("evidence_bukan_kutipan")
                break
        if sum(len(normalize_ws(e)) for e in evidence) < 80:
            errors.append("evidence_total_pendek")
    source_blob = " ".join([row.get("chunk_text", "")] + list(evidence))
    if overlap_ratio(answer, source_blob) < 0.30:
        errors.append("overlap_konten")
    missing_numbers = check_numbers(answer, source_blob)
    if missing_numbers:
        errors.append("angka_tidak_ada_di_sumber:" + ",".join(missing_numbers[:3]))
    missing_names = check_names(answer, source_blob)
    if missing_names:
        errors.append("nama_tidak_ada_di_sumber:" + ",".join(missing_names[:3]))

    for field in ("source_title", "source_url", "source_file", "access_date",
                  "chunk_id", "page_start", "page_end"):
        if row.get(field) in (None, ""):
            errors.append(f"metadata_kosong:{field}")

    if row.get("source_verified") is not True:
        errors.append("source_verified")
    if row.get("validation_status") != "valid":
        errors.append("validation_status")
    if row.get("review_status") not in ("auto_validated", "human_reviewed"):
        errors.append("review_status")
    if row.get("human_reviewed") is True and row.get("review_status") != "human_reviewed":
        errors.append("human_reviewed_status_tidak_konsisten")
    if row.get("human_reviewed") is True:
        if not str(row.get("reviewed_by") or "").strip():
            errors.append("human_reviewed_tanpa_reviewed_by")
        if not re.match(r"^\d{4}-\d{2}-\d{2}T", str(row.get("reviewed_at") or "")):
            errors.append("human_reviewed_tanpa_timestamp")
    else:
        if row.get("human_reviewed") is not False:
            errors.append("human_reviewed_bukan_bool")
        if str(row.get("reviewed_by") or "").strip():
            errors.append("reviewed_by_tanpa_human_reviewed")
    return errors


def validate_rows(rows, embedder: EmbeddingChecker | None = None,
                  strict_embeddings=True):
    checks_ctx = {"phrase_counts": Counter()}
    failures = []
    if not rows:
        failures.append({"index": None, "id": None, "errors": ["dataset_kosong"]})
    for index, row in enumerate(rows):
        errors = _validate_row(row, embedder, checks_ctx)
        if errors:
            failures.append({"index": index, "id": row.get("id"), "errors": errors})

    total = max(1, len(rows))
    phrase_total = sum(checks_ctx["phrase_counts"].values())
    phrase_detail = {p: checks_ctx["phrase_counts"].get(p, 0) for p in TEMPLATE_PHRASES}
    if phrase_total > 0.10 * total:
        failures.append({"index": None, "id": None,
                         "errors": [f"frasa_template_total:{phrase_total}/{total}"]})
    for phrase, count in phrase_detail.items():
        if count > 0.05 * total:
            failures.append({"index": None, "id": None,
                             "errors": [f"frasa_template_satu:{phrase}:{count}"]})

    distribution = Counter(row.get("question_type") for row in rows)
    module_types = {}
    for module_id in (1, 3, 4):
        subset = [row for row in rows if row.get("module_id") == module_id]
        if not subset:
            module_types[str(module_id)] = {}
            continue
        counts = Counter(row.get("question_type") for row in subset)
        n = len(subset)
        module_types[str(module_id)] = dict(counts)
        for qtype, count in counts.items():
            share = count / n
            if not 0.10 <= share <= 0.15:
                failures.append({"index": None, "id": None,
                                 "errors": [f"distribusi_jenis_m{module_id}_{qtype}:{share:.3f}"]})
        if counts.get("definition", 0) / n > 0.20:
            failures.append({"index": None, "id": None,
                             "errors": [f"definition_lebih_20_m{module_id}"]})

    duplicate_questions = 0
    duplicate_answers = 0
    exact_questions = Counter(normalize_ws(row.get("question", "").lower()) for row in rows)
    exact_answers = Counter(normalize_ws(row.get("answer", "").lower()) for row in rows)
    repeated_q = sum(count - 1 for count in exact_questions.values() if count > 1)
    repeated_a = sum(count - 1 for count in exact_answers.values() if count > 1)
    if repeated_q:
        failures.append({"index": None, "id": None,
                         "errors": [f"pertanyaan_duplikat_exact:{repeated_q}"]})
    if repeated_a:
        failures.append({"index": None, "id": None,
                         "errors": [f"jawaban_duplikat_exact:{repeated_a}"]})
    if embedder and embedder.available and rows:
        qmax = embedder.max_cosine([row.get("question", "") for row in rows], 0.92)
        amax = embedder.max_cosine([row.get("answer", "") for row in rows], 0.95)
        if qmax > 0.92:
            failures.append({"index": None, "id": None,
                             "errors": [f"cosine_pertanyaan:{qmax:.3f}"]})
        if amax > 0.95:
            failures.append({"index": None, "id": None,
                             "errors": [f"cosine_jawaban:{amax:.3f}"]})
        duplicate_questions = int(qmax > 0.92)
        duplicate_answers = int(amax > 0.95)
    elif strict_embeddings and rows:
        failures.append({"index": None, "id": None,
                         "errors": ["embedding_checker_unavailable"]})

    report = {
        "version": "2.1",
        "checked_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "total": len(rows),
        "passed": len(rows) - len({f["index"] for f in failures if f["index"] is not None}),
        "failure_count": len(failures),
        "failures": failures[:200],
        "modules": dict(Counter(row.get("module_id") for row in rows)),
        "question_types": dict(distribution),
        "question_types_by_module": module_types,
        "template_phrases": phrase_detail,
        "embedding_checks": {
            "available": bool(embedder and embedder.available),
            "duplicate_question_cosine": duplicate_questions,
            "duplicate_answer_cosine": duplicate_answers,
        },
        "human_reviewed": dict(Counter(bool(row.get("human_reviewed")) for row in rows)),
        "review_status": dict(Counter(row.get("review_status") for row in rows)),
    }
    return report


def load_jsonl(path: Path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate rows_raw dataset v2.1.")
    parser.add_argument("--input", required=True, help="File JSONL.")
    parser.add_argument("--strict", action="store_true",
                        help="Gagal bila embedding checker tidak tersedia.")
    parser.add_argument("--no-embeddings", action="store_true")
    args = parser.parse_args(argv)
    rows = load_jsonl(Path(args.input))
    embedder = None if args.no_embeddings else EmbeddingChecker()
    report = validate_rows(rows, embedder, strict_embeddings=args.strict)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    summary = {k: report[k] for k in ("total", "passed", "failure_count", "modules",
                                      "question_types", "embedding_checks")}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if report["failure_count"]:
        print(f"VALIDASI GAGAL: {report['failure_count']} masalah "
              f"(detail: {REPORT_PATH.relative_to(BASE_DIR)})", file=sys.stderr)
        return 1
    print("VALIDASI LULUS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
