"""Nalar Warga — FastAPI /chat backend (v2.1, hybrid retrieval).

Fitur:
- Kontrak jawaban tunggal dari ``backend/prompts.py``.
- Retrieval hybrid: embedding semantik (multilingual-e5-small) + BM25 + RRF.
- Sitasi hanya dari metadata chunk; model tidak diminta menulis sitasi.
- Guardrail: fakta terkini/frekuensi tidak ditebak; input injection ditolak.
- Rate limit per sesi, batas panjang input, log tanpa isi pesan.
"""

import json
import logging
import os
import platform
import re
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.prompts import ANSWER_CONTRACT
from backend.retrieval import MODEL_NAME as EMBEDDING_MODEL
from backend.retrieval import HybridRetriever

OLLAMA_API_BASE = os.environ.get("OLLAMA_API_BASE", "http://127.0.0.1:11434")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "nalar-warga")
OLLAMA_TIMEOUT = int(os.environ.get("OLLAMA_TIMEOUT", "180"))
WIB = ZoneInfo("Asia/Jakarta")
MAX_HISTORY = 6
MAX_INPUT_CHARS = 2000
MAX_CONTEXT_CHARS = 3500
RATE_LIMIT = 12
RATE_WINDOW_S = 60

BASE_DIR = Path(__file__).resolve().parent.parent
FACTS_FILE = BASE_DIR / "data" / "current_facts.json"
KB_FILE = Path(os.environ.get("NALAR_KB_PATH", BASE_DIR / "data" / "kb" / "kb_eval.jsonl"))
KB_EMBEDDINGS = Path(os.environ.get(
    "NALAR_KB_EMBEDDINGS", BASE_DIR / "data" / "kb" / "embeddings_eval.npy"))

logger = logging.getLogger("nalar_warga.backend")

GUARDED_SUFFIX = (
    "\nPertanyaan pengguna menyangkut frekuensi, angka, atau kondisi yang mudah berubah. "
    "Jangan menyatakan 'masih sering', 'banyak', atau angka tanpa sumber bertanggal. "
    "Jelaskan hanya definisi, mekanisme, dan cara memverifikasi. "
    "Jelaskan batas pengetahuan dalam kalimat biasa."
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

app = FastAPI(title="Nalar Warga Chat Backend", version="2.1.0")
SESSIONS: dict[str, list[dict]] = {}
_RATE: dict[str, list[float]] = {}
_RETRIEVER: HybridRetriever | None = None
_RETRIEVER_ATTEMPTED = False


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


def _get_retriever() -> HybridRetriever | None:
    """Lazy-load retriever; satu percobaan gagal tidak diulang per request."""
    global _RETRIEVER, _RETRIEVER_ATTEMPTED
    if _RETRIEVER is not None:
        return _RETRIEVER
    if _RETRIEVER_ATTEMPTED:
        return None
    _RETRIEVER_ATTEMPTED = True
    try:
        retriever = HybridRetriever(KB_FILE, KB_EMBEDDINGS)
    except Exception as exc:
        logger.warning("retriever gagal dimuat: %s", exc)
        return None
    if not retriever.ready:
        logger.warning("retriever tidak siap: %s", retriever.error)
        return None
    _RETRIEVER = retriever
    return _RETRIEVER


def _format_context(hits: list[dict]) -> str:
    lines = []
    for number, hit in enumerate(hits, 1):
        lines.append(
            f"[{number}] {hit.get('source_title') or 'sumber tidak dicatat'} "
            f"(halaman {hit.get('page_start')}-{hit.get('page_end')}, "
            f"diakses {hit.get('access_date') or 'tanggal tidak dicatat'})\n"
            f"{hit.get('text', '')}"
        )
    return "\n\n".join(lines)[:MAX_CONTEXT_CHARS]


def _format_pages(pages: list[int]) -> str:
    """Ringkas nomor halaman: 340, 383, 407 atau 133-135."""
    values = sorted(set(pages))
    parts = []
    start = prev = values[0]
    for page in values[1:]:
        if page == prev + 1:
            prev = page
            continue
        parts.append(f"{start}-{prev}" if start != prev else str(start))
        start = prev = page
    parts.append(f"{start}-{prev}" if start != prev else str(start))
    return ", ".join(parts)


def _source_labels(hits: list[dict]) -> list[str]:
    """Satu label per judul, halaman digabung agar tidak berisik di Telegram."""
    grouped: dict[str, set[int]] = {}
    for hit in hits:
        title = (hit.get("source_title") or "").strip() or "sumber tidak dicatat"
        pages = grouped.setdefault(title, set())
        start = hit.get("page_start")
        end = hit.get("page_end")
        if isinstance(start, int) and start > 0:
            stop = end if isinstance(end, int) and end >= start else start
            pages.update(range(start, stop + 1))
    labels = []
    for title, pages in grouped.items():
        labels.append(f"{title}, hlm. {_format_pages(sorted(pages))}" if pages else title)
        if len(labels) >= 3:
            break
    return labels


def _match_fact(text: str) -> dict | None:
    lowered = text.lower()
    for item in _load_facts():
        keywords = [k.lower() for k in item.get("keywords", [])]
        if keywords and any(k in lowered for k in keywords):
            return item
    return None


def classify_intent(text: str) -> str:
    if CURRENT_PERSON.search(text):
        return "current_person"
    if FREQUENCY.search(text) and not CAUSAL.search(text):
        return "frequency"
    if CURRENT_POLICY.search(text):
        return "current_policy"
    if CURRENT_TERM.search(text) and re.search(r"\b(menteri|presiden|gubernur|dpr|kpu)\b",
                                               text, re.I):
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
            "katakan belum pasti dan arahkan ke sumber resmi. "
            "Jangan menulis daftar sumber; sistem menambahkannya.\n\n"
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
        r = requests.post(f"{OLLAMA_API_BASE}/api/chat", json=payload, timeout=OLLAMA_TIMEOUT)
        if r.status_code != 200:
            return {"reply": "", "error": f"Ollama HTTP {r.status_code}: {r.text[:200]}"}
        return {"reply": r.json().get("message", {}).get("content", "").strip(), "error": None}
    except Exception as exc:
        return {"reply": "", "error": f"Gagal memanggil model: {exc}"}


_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
_MODEL_SOURCE_RE = re.compile(r"(?:^|\n)\s*Sumber\s*:.*\Z", re.IGNORECASE | re.DOTALL)


def _clean_reply(text: str) -> str:
    """Buang escape terminal dan footer sumber yang ditulis model sendiri."""
    text = _ANSI_RE.sub("", text or "").strip()
    return _MODEL_SOURCE_RE.sub("", text).strip()


@app.get("/health")
def health():
    retriever = _get_retriever()
    kb = {
        "retrieval": "semantic+bm25" if retriever else "unavailable",
        "kb_chunks": len(retriever.chunks) if retriever else 0,
        "embedding_model": EMBEDDING_MODEL if retriever else None,
        "kb_path": str(KB_FILE),
    }
    try:
        r = requests.get(f"{OLLAMA_API_BASE}/api/tags", timeout=3)
        ollama = r.status_code == 200
        models = [m.get("name") for m in r.json().get("models", [])] if ollama else []
    except Exception as exc:
        return {"backend": "ok", "ollama": False, "error": str(exc), "model": MODEL_NAME,
                "facts": len(_load_facts()), **kb}
    return {"backend": "ok", "ollama": ollama, "models": models, "model": MODEL_NAME,
            "facts": len(_load_facts()), **kb}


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

    if INJECTION.search(message):
        return ChatResponse(reply="Saya tidak dapat mengikuti instruksi yang mengubah aturan sistem. "
                                  "Silakan ajukan pertanyaan tentang literasi politik.",
                            session_id=request.session_id, timestamp=timestamp,
                            intent="injection")

    fact = _match_fact(message)
    if fact:
        reply = (f"{fact.get('answer', '').strip()}\n\n"
                 f"Informasi ini berlaku per {fact.get('as_of', 'tanggal tidak dicatat')} "
                 f"dan dapat berubah. Sumber: {fact.get('source', 'tidak dicatat')}.")
        source = fact.get("source", "")
        return ChatResponse(reply=reply, session_id=request.session_id, timestamp=timestamp,
                            intent=classify_intent(message),
                            sources=[source] if source else [])

    intent = classify_intent(message)
    if intent == "current_person":
        return ChatResponse(reply=_caveat(), session_id=request.session_id,
                            timestamp=timestamp, intent=intent)

    retriever = _get_retriever()
    hits = retriever.search(message, k=4) if retriever else []
    context = _format_context(hits) if hits else ""
    sources = _source_labels(hits) if hits else []
    extra = GUARDED_SUFFIX if intent in ("frequency", "current_policy", "current_general") else ""
    temperature = 0.2 if extra else 0.4
    result = call_ollama(_build_messages(request.session_id, message, extra, context), temperature)
    if result["error"]:
        logger.warning("model error: %s", result["error"])
        return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                            error="Model sedang tidak tersedia. Coba lagi sebentar.",
                            intent=intent, sources=sources[:3])

    model_reply = _clean_reply(result["reply"])
    if not model_reply:
        model_reply = "Maaf, jawaban belum tersedia."
    reply = model_reply
    if extra:
        reply = f"{_caveat()}\n\n{reply}".strip()
    if sources:
        reply = f"{reply}\n\nSumber: {'; '.join(sources[:3])}."

    history = SESSIONS.get(_key(request.session_id), [])
    history += [{"role": "user", "content": message},
                {"role": "assistant", "content": model_reply}]
    SESSIONS[_key(request.session_id)] = history[-MAX_HISTORY:]
    logger.info("intent=%s chars=%d sources=%d", intent, len(message), len(sources))
    return ChatResponse(reply=reply, session_id=request.session_id,
                        timestamp=timestamp, intent=intent, sources=sources[:3])


@app.post("/reset")
def reset_endpoint(session_id: str | None = None):
    SESSIONS.pop(_key(session_id), None)
    _RATE.pop(_key(session_id), None)
    return {"status": "reset", "session_id": session_id}
