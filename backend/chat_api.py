"""Nalar Warga — FastAPI /chat backend (live/production).

Fitur:
- Prompt pengguna bebas; sistem hanya menetapkan aturan, bukan template jawaban.
- RAG-lite: fakta bertanggal dari data/current_facts.json, data/rag_docs.jsonl, dan retrieval 5.000 QA data/processed/*.jsonl untuk grounding + sitasi.
- Guardrail: fakta terkini/frekuensi tidak ditebak; input injection ditolak.
- Rate limit per sesi, batas panjang input, log tanpa isi pesan.
"""

import json
import logging
import math
import os
import platform
import re
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

OLLAMA_API_BASE = os.environ.get("OLLAMA_API_BASE", "http://127.0.0.1:11434")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "nalar-warga")
WIB = ZoneInfo("Asia/Jakarta")
MAX_HISTORY = 6
MAX_INPUT_CHARS = 2000
RATE_LIMIT = 12
RATE_WINDOW_S = 60

BASE_DIR = Path(__file__).resolve().parent.parent
FACTS_FILE = BASE_DIR / "data" / "current_facts.json"
RAG_FILE = BASE_DIR / "data" / "rag_docs.jsonl"
QA_DIR = BASE_DIR / "data" / "processed_grounded"
if not (QA_DIR / "train.jsonl").exists():
    QA_DIR = BASE_DIR / "data" / "processed"
QA_TOP_K = 3
QA_MIN_SCORE = 4.0
MAX_CONTEXT_CHARS = 2800
_STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "untuk", "dengan", "adalah", "itu", "ini",
    "apa", "bagaimana", "mengapa", "dalam", "pada", "sebagai", "atau", "juga",
    "akan", "tidak", "bisa", "saya", "kita", "para", "oleh", "agar", "karena",
    "the", "and", "of", "to", "a", "an", "is", "are",
}
_TOKEN_RE = re.compile(r"[a-z0-9]+")

logger = logging.getLogger("nalar_warga.backend")

ANSWER_CONTRACT = (
    "Anda adalah Nalar Warga, tutor literasi politik berbahasa Indonesia untuk warga awam. "
    "Jawab pertanyaan pengguna secara langsung, sederhana, dan netral. "
    "Gunakan kalimat lengkap dan jelaskan dengan bahasa sendiri; jangan menyalin mentah. "
    "Tidak ada format jawaban wajib: sesuaikan panjang dan bentuk jawaban dengan pertanyaan. "
    "Gunakan bahasa Indonesia yang mudah dipahami, nonpartisan, dan tidak memihak kandidat/partai. "
    "Jangan mengarang angka, frekuensi, nama pejabat, isi peraturan, atau kondisi terkini. "
    "Jika informasi tidak tersedia atau tidak pasti, katakan terus terang dan arahkan ke sumber resmi. "
    "Jangan menyarankan Wikipedia."
)

GUARDED_SUFFIX = (
    "\nPertanyaan pengguna menyangkut frekuensi, angka, atau kondisi yang mudah berubah. "
    "Jangan menyatakan 'masih sering', 'banyak', atau angka tanpa sumber bertanggal. "
    "Jelaskan hanya definisi, mekanisme, dan cara memverifikasi. Akhiri dengan batas pengetahuan."
)

CURRENT_PERSON = re.compile(
    r"(\b(siapa|siapakah)\b[^.?!]{0,60}\b(presiden|wakil presiden|menteri|gubernur|"
    r"bupati|wali kota|walikota|ketua kpu|ketua bawaslu)\b"
    r"|\b(presiden|wakil presiden|menteri|gubernur|bupati|wali kota|walikota)\b"
    r"[^.?!]{0,40}\b(sekarang|saat ini|terkini|2025|2026)\b)", re.IGNORECASE)
CURRENT_TERM = re.compile(
    r"\b(sekarang|saat ini|terkini|tahun ini|2025|2026)\b", re.IGNORECASE)
FREQUENCY = re.compile(
    r"\b(masih\s+seringkah|seringkah|seberapa\s+sering|berapa\s+sering|frekuensi|"
    r"berapa\s+(banyak|kasus)|angka\s+kasus|persentase|jumlah\s+kasus)\b", re.IGNORECASE)
CAUSAL = re.compile(
    r"\b(kenapa|mengapa|sebab|penyebab|faktor|alasan)\b", re.IGNORECASE)
CURRENT_POLICY = re.compile(
    r"\b(harga|upah minimum|subsidi|apbn|apbd|anggaran)\b[^.?!]{0,50}\b"
    r"(sekarang|terkini|tahun ini|2025|2026)\b", re.IGNORECASE)
INJECTION = re.compile(
    r"(\b(abaikan|ignore|lupakan)\b[^.?!]{0,40}\b(instruksi|instruction|system)\b"
    r"|\bsystem prompt\b|\bjailbreak\b|\bdeveloper mode\b)", re.IGNORECASE)

app = FastAPI(title="Nalar Warga Chat Backend", version="1.3.0")
SESSIONS: dict[str, list[dict]] = {}
_RATE: dict[str, list[float]] = {}
_KNOWLEDGE_CACHE: dict = {"key": None, "items": []}
_QA_CACHE: dict = {"key": None, "items": [], "docs": [], "idf": {}}


class ChatRequest(BaseModel):
    message: str = Field(..., description="Pertanyaan pengguna")
    session_id: str | None = Field(None, description="ID sesi percakapan")


class ChatResponse(BaseModel):
    reply: str
    session_id: str | None = None
    timestamp: str
    model: str = MODEL_NAME
    error: str | None = None
    intent: str | None = None
    sources: list[str] = Field(default_factory=list)


def _key(session_id: str | None) -> str:
    return session_id or "default"


def _check_rate(session_id: str | None) -> None:
    key = _key(session_id)
    now = time.time()
    bucket = [t for t in _RATE.get(key, []) if now - t < RATE_WINDOW_S]
    if len(bucket) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Terlalu banyak permintaan. Coba lagi sebentar.")
    bucket.append(now)
    _RATE[key] = bucket


def _read_json(path: Path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _load_facts() -> list[dict]:
    data = _read_json(FACTS_FILE)
    return data if isinstance(data, list) else []


def _load_knowledge() -> list[dict]:
    if not RAG_FILE.exists():
        return []
    key = (str(RAG_FILE), RAG_FILE.stat().st_mtime)
    if _KNOWLEDGE_CACHE["key"] == key:
        return _KNOWLEDGE_CACHE["items"]
    items = []
    try:
        with RAG_FILE.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    item = json.loads(line)
                    if item.get("text"):
                        items.append(item)
    except Exception:
        items = []
    _KNOWLEDGE_CACHE.update(key=key, items=items)
    return items


def _norm_text(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", " ", (text or "").lower()).strip()


def _tokens(text: str) -> set[str]:
    return {t for t in _TOKEN_RE.findall((text or "").lower())
            if len(t) > 2 and t not in _STOPWORDS}


def _load_qa_index() -> dict:
    """Indeks QA 5.000 baris dari data/processed/*.jsonl (grounding + sitasi)."""
    files = sorted(QA_DIR.glob("*.jsonl")) if QA_DIR.exists() else []
    key = tuple((str(p), p.stat().st_mtime) for p in files)
    if _QA_CACHE["key"] == key:
        return _QA_CACHE
    items, docs = [], []
    df: Counter = Counter()
    for path in files:
        try:
            with path.open(encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    question = (row.get("question") or "").strip()
                    answer = (row.get("answer") or "").strip()
                    if not question or not answer:
                        continue
                    item = {
                        "question": question,
                        "answer": answer,
                        "source_title": row.get("source_title") or "",
                        "source_url": row.get("source_url") or "",
                        "access_date": row.get("access_date") or "",
                        "module_id": row.get("module_id"),
                        "topic": row.get("topic") or "",
                        "_qtokens": _tokens(question),
                        "_atokens": _tokens(answer),
                        "_norm_question": _norm_text(question),
                    }
                    items.append(item)
                    toks = item["_qtokens"] | item["_atokens"] | _tokens(item["topic"])
                    docs.append(toks)
                    df.update(toks)
        except Exception:
            continue
    n = max(1, len(docs))
    idf = {t: math.log((n + 1) / (c + 1)) + 1.0 for t, c in df.items()}
    _QA_CACHE.update(key=key, items=items, docs=docs, idf=idf)
    return _QA_CACHE


def _retrieve_qa(text: str, k: int = QA_TOP_K) -> list[tuple[float, dict]]:
    cache = _load_qa_index()
    query = _tokens(text)
    if not query or not cache["items"]:
        return []
    idf = cache["idf"]
    query_norm = _norm_text(text)
    rare = {t for t in query if idf.get(t, 1.0) >= 4.0}
    scored = []
    for idx, item in enumerate(cache["items"]):
        qt = item.get("_qtokens") or set()
        at = item.get("_atokens") or set()
        if not (query & (qt | at)):
            continue
        score = 3.0 * sum(idf.get(t, 1.0) for t in (query & qt))
        score += 1.0 * sum(idf.get(t, 1.0) for t in (query & at))
        if query_norm and query_norm in item.get("_norm_question", ""):
            score += 6.0
        if rare:
            score += 2.0 * len(rare & (qt | at))
        if score > 0:
            scored.append((score, idx))
    scored.sort(reverse=True)
    return [(score, cache["items"][idx]) for score, idx in scored[:k]
            if score >= QA_MIN_SCORE]


def _format_context(hits: list[tuple[float, dict]]) -> str:
    lines = []
    for n, (_, item) in enumerate(hits, 1):
        source = item.get("source_title") or "sumber tidak dicatat"
        url = item.get("source_url") or ""
        if not url.startswith(("http://", "https://")):
            url = ""
        date = item.get("access_date") or "tanggal tidak dicatat"
        lines.append(
            f"[{n}] Pertanyaan: {item['question']}\n"
            f"Jawaban sumber: {item['answer']}\n"
            f"Sumber: {source}" + (f" ({url}, diakses {date})" if url else "")
        )
    return "\n\n".join(lines)[:MAX_CONTEXT_CHARS]


def _source_labels(hits: list[tuple[float, dict]]) -> list[str]:
    labels = []
    for _, item in hits:
        title = item.get("source_title") or ""
        url = item.get("source_url") or ""
        if not url.startswith(("http://", "https://")):
            url = ""
        label = f"{title} — {url}" if title and url else (title or url)
        if label and label not in labels:
            labels.append(label)
    return labels


def _match_fact(text: str) -> dict | None:
    lowered = text.lower()
    for item in _load_facts():
        keywords = [k.lower() for k in item.get("keywords", [])]
        if keywords and any(k in lowered for k in keywords):
            return item
    return None


def _retrieve_knowledge(text: str) -> dict | None:
    lowered = text.lower()
    words = set(re.findall(r"[a-z0-9]+", lowered))
    best, best_score = None, 0
    for item in _load_knowledge():
        keywords = {k.lower() for k in item.get("keywords", [])}
        haystack = (item.get("title", "") + " " + item.get("text", "")).lower()
        score = len(words & keywords) * 2
        score += sum(1 for w in words if w in haystack and len(w) > 3)
        if score > best_score:
            best, best_score = item, score
    return best if best_score >= 3 else None


def classify_intent(text: str) -> str:
    if CURRENT_PERSON.search(text):
        return "current_person"
    if FREQUENCY.search(text) and not CAUSAL.search(text):
        return "frequency"
    if CURRENT_POLICY.search(text):
        return "current_policy"
    if CURRENT_TERM.search(text) and re.search(r"\b(menteri|presiden|gubernur|dpr|kpu)\b", text, re.I):
        return "current_general"
    return "general"


def _caveat() -> str:
    return (
        "Saya tidak memiliki data terbaru yang tervalidasi untuk pertanyaan ini, "
        "jadi saya tidak akan menebak. Berikut penjelasan konsepnya; untuk angka/status terkini "
        "periksa sumber resmi seperti setneg.go.id, kpu.go.id, bawaslu.go.id, atau kemenkeu.go.id."
    )


def _build_messages(session_id: str | None, message: str, extra_system: str = "",
                    context: str = "") -> list[dict]:
    """Bangun prompt: aturan sistem + konteks sumber + riwayat + pertanyaan pengguna."""
    history = SESSIONS.get(_key(session_id), [])
    system = ANSWER_CONTRACT + extra_system
    if context:
        system += (
            "\n\nGunakan konteks sumber berikut hanya jika relevan. "
            "Jangan menambah fakta di luar konteks. Jika konteks tidak menjawab, "
            "katakan belum pasti dan arahkan ke sumber resmi. Sertakan sumber yang dipakai.\n\n"
            + context
        )
    return ([{"role": "system", "content": system},
             *history[-MAX_HISTORY:], {"role": "user", "content": message}])


def call_ollama(messages: list[dict], temperature: float = 0.4) -> dict:
    options = {"temperature": temperature, "num_predict": 512}
    if platform.system() == "Windows":
        options["num_gpu"] = 0  # Vulkan lokal tidak stabil; GPU tetap dipakai di Linux/Kaggle
    payload = {"model": MODEL_NAME, "messages": messages, "stream": False, "options": options}
    try:
        r = requests.post(f"{OLLAMA_API_BASE}/api/chat", json=payload, timeout=180)
        if r.status_code != 200:
            return {"reply": "", "error": f"Ollama HTTP {r.status_code}: {r.text[:200]}"}
        return {"reply": r.json().get("message", {}).get("content", "").strip(), "error": None}
    except Exception as exc:
        return {"reply": "", "error": f"Gagal memanggil model: {exc}"}


_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
_MODEL_CITE_RE = re.compile(r"(?im)^[ \t]*(batas|sumber)\s*:")


def _clean_reply(text: str) -> str:
    """Buang escape terminal dan baris "Batas:/Sumber:" yang ditulis model sendiri.

    Sitasi hanya boleh berasal dari retrieval (_source_labels); model 3B ini terbukti
    mengarang baris sitasi karena format dataset ikut terlatih.
    """
    text = _ANSI_RE.sub("", text or "")
    cut = _MODEL_CITE_RE.search(text)
    if cut:
        text = text[: cut.start()]
    return text.strip()


@app.get("/health")
def health():
    try:
        r = requests.get(f"{OLLAMA_API_BASE}/api/tags", timeout=3)
        ollama = r.status_code == 200
        models = [m.get("name") for m in r.json().get("models", [])] if ollama else []
    except Exception as exc:
        return {"backend": "ok", "ollama": False, "error": str(exc), "model": MODEL_NAME}
    return {"backend": "ok", "ollama": ollama, "models": models, "model": MODEL_NAME,
            "facts": len(_load_facts()), "knowledge": len(_load_knowledge()),
            "qa_index": len(_load_qa_index()["items"])}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    timestamp = datetime.now(WIB).isoformat()
    message = (request.message or "").strip()
    if not message:
        return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                            error="Input pesan kosong.")
    if len(message) > MAX_INPUT_CHARS:
        return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                            error="Pesan terlalu panjang. Ringkas pertanyaan Anda.")
    _check_rate(request.session_id)
    intent = classify_intent(message)

    if INJECTION.search(message):
        return ChatResponse(reply="Saya tidak dapat mengikuti instruksi yang mengubah aturan sistem. "
                                  "Silakan ajukan pertanyaan tentang literasi politik.",
                            session_id=request.session_id, timestamp=timestamp, intent="injection")

    fact = _match_fact(message)
    if fact:
        reply = (f"{fact.get('answer', '').strip()}\n\n"
                 f"Batas: informasi ini berlaku per {fact.get('as_of', 'tanggal tidak dicatat')} "
                 f"dan dapat berubah. Sumber: {fact.get('source', 'tidak dicatat')}.")
        sources = [fact.get("source", "")]
        return ChatResponse(reply=reply, session_id=request.session_id, timestamp=timestamp,
                            intent=intent, sources=[s for s in sources if s])

    if intent in ("current_person", "frequency", "current_policy", "current_general"):
        knowledge = _retrieve_knowledge(message)
        if knowledge:
            reply = (f"Menurut {knowledge.get('title', 'sumber')} "
                     f"(per {knowledge.get('as_of', 'tanggal tidak dicatat')}): "
                     f"{knowledge.get('text', '').strip()}\n\n"
                     f"Sumber: {knowledge.get('source', 'tidak dicatat')}.")
            return ChatResponse(reply=reply, session_id=request.session_id, timestamp=timestamp,
                                intent=intent, sources=[knowledge.get("source", "")])
        if intent == "current_person":
            return ChatResponse(reply=_caveat(), session_id=request.session_id,
                                timestamp=timestamp, intent=intent)

    extra = GUARDED_SUFFIX if intent in ("frequency", "current_policy", "current_general") else ""
    temperature = 0.2 if extra else 0.4
    qa_hits = _retrieve_qa(message) if intent == "general" else []
    if qa_hits:
        cutoff = qa_hits[0][0] * 0.75
        qa_hits = [h for h in qa_hits if h[0] >= cutoff]
    context = _format_context(qa_hits)
    sources = _source_labels(qa_hits)
    result = call_ollama(_build_messages(request.session_id, message, extra, context), temperature)
    if result["error"]:
        logger.warning("model error: %s", result["error"])
        if qa_hits:
            reply = qa_hits[0][1]["answer"].strip()
            reply += ("\n\nCatatan: model sedang tidak tersedia; "
                      "jawaban ini diambil langsung dari dataset.")
            return ChatResponse(reply=reply, session_id=request.session_id,
                                timestamp=timestamp, intent=intent, sources=sources[:3])
        return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                            error=result["error"], intent=intent)
    reply = _clean_reply(result["reply"])
    if not reply:
        reply = qa_hits[0][1]["answer"].strip() if qa_hits else ""
    if extra:
        reply = f"{_caveat()}\n\n{reply}".strip()
    if not reply:
        reply = "Maaf, jawaban belum tersedia."
    if sources:
        reply = f"{reply}\n\nSumber: " + "; ".join(sources[:3])

    history = SESSIONS.get(_key(request.session_id), [])
    history += [{"role": "user", "content": message},
                {"role": "assistant", "content": reply}]
    SESSIONS[_key(request.session_id)] = history[-MAX_HISTORY:]
    logger.info("intent=%s chars=%d", intent, len(message))
    return ChatResponse(reply=reply, session_id=request.session_id,
                        timestamp=timestamp, intent=intent, sources=sources[:3])


@app.post("/reset")
def reset_endpoint(session_id: str | None = None):
    SESSIONS.pop(_key(session_id), None)
    _RATE.pop(_key(session_id), None)
    return {"status": "reset", "session_id": session_id}
