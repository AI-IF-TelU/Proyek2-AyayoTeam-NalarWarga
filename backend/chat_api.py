"""Nalar Warga — FastAPI /chat backend (dihasilkan dari notebook M3-T03-S01).

Endpoint:
- GET  /health  : status backend + model
- POST /chat    : kirim pesan, dapatkan jawaban dari Ollama
- POST /reset   : hapus riwayat percakapan satu sesi

Perilaku:
- Jawaban umum memakai kontrak: inti -> analogi -> proses -> contoh -> batas.
- Pertanyaan tentang pejabat/fakta terkini tidak ditebak; diarahkan ke sumber resmi.
- Pertanyaan frekuensi/angka diberi peringatan data + penjelasan konsep.
- Jika data/current_facts.json tersedia, fakta bertanggal dipakai lebih dulu.

Token/secret tidak disimpan di file ini.
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from fastapi import FastAPI
from pydantic import BaseModel, Field

OLLAMA_API_BASE = os.environ.get("OLLAMA_API_BASE", "http://127.0.0.1:11434")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "nalar-warga")
WIB = ZoneInfo("Asia/Jakarta")
MAX_HISTORY = 6
USE_DYNAMIC_FEWSHOT = True
FACTS_FILE = Path(__file__).resolve().parent.parent / "data" / "current_facts.json"

ANSWER_CONTRACT = (
    "Anda adalah Nalar Warga, tutor literasi politik berbahasa Indonesia untuk warga awam. "
    "Jawab dengan struktur berikut, tanpa heading yang kaku:\n"
    "1. Inti: 1-2 kalimat langsung.\n"
    "2. Analogi: satu analogi kehidupan sehari-hari, beri label 'Analogi:'.\n"
    "3. Proses: jelaskan langkah atau cara kerjanya secara bertahap.\n"
    "4. Contoh: beri satu contoh konkret.\n"
    "5. Batas: sebutkan hal yang tidak pasti, dapat berubah, atau butuh sumber resmi.\n"
    "Gunakan bahasa sederhana, netral, nonpartisan. Jangan mengarang angka, frekuensi, "
    "nama pejabat, isi peraturan, atau kondisi terkini. Jika data tidak ada, katakan terus terang. "
    "Jangan menyarankan Wikipedia; sebut sumber resmi. Jangan memakai frasa 'tidak bisa disangkal' "
    "untuk klaim yang tidak punya data."
)

GUARDED_SUFFIX = (
    "\nPertanyaan pengguna menyangkut frekuensi, angka, atau kondisi yang mudah berubah. "
    "Jangan menyatakan 'masih sering', 'banyak', atau angka tanpa sumber bertanggal. "
    "Jelaskan hanya definisi, mekanisme, dan cara memverifikasi. Akhiri dengan batas pengetahuan."
)

FEWSHOT_FILE = Path(__file__).resolve().parent.parent / "data" / "fewshot_bank.json"
FALLBACK_FEWSHOT = [
    {"role": "user", "content": "Apa itu DPR?"},
    {"role": "assistant", "content": (
        "Inti: DPR adalah lembaga perwakilan rakyat yang membahas undang-undang dan anggaran.\n"
        "Analogi: Seperti pengurus RT yang mewakili warga, tetapi lingkupnya nasional.\n"
        "Proses: Warga memilih anggota, lalu mereka membahas dan mengawasi kebijakan.\n"
        "Contoh: Saat APBN dibahas, DPR ikut menentukan prioritas belanja negara.\n"
        "Batas: Rincian kewenangan dapat berubah; periksa UU dan situs resmi DPR."
    )},
]

def _load_fewshot_bank() -> list[dict]:
    if not FEWSHOT_FILE.exists():
        return []
    try:
        data = json.loads(FEWSHOT_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []

def select_fewshot(intent: str, message: str, k: int = 2) -> list[dict]:
    """Pilih contoh dinamis dari bank berdasarkan intent + irisan kata kunci."""
    bank = _load_fewshot_bank()
    if not bank:
        return list(FALLBACK_FEWSHOT)
    words = set(re.findall(r"[a-z0-9]+", message.lower()))
    scored = []
    for idx, item in enumerate(bank):
        score = 3 if item.get("intent") == intent else 0
        keywords = {k.lower() for k in item.get("keywords", [])}
        score += len(words & keywords)
        if item.get("intent") == "general":
            score += 1
        scored.append((score, idx, item))
    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen = [item for score, _, item in scored[:k] if score > 0] or bank[:k]
    messages = []
    for item in chosen:
        messages.append({"role": "user", "content": item["user"]})
        messages.append({"role": "assistant", "content": item["assistant"]})
    return messages

CURRENT_PERSON = re.compile(
    r"(\b(siapa|siapakah)\b[^.?!]{0,60}\b(presiden|wakil presiden|menteri|gubernur|"
    r"bupati|wali kota|walikota|ketua kpu|ketua bawaslu)\b"
    r"|\b(presiden|wakil presiden|menteri|gubernur|bupati|wali kota|walikota)\b"
    r"[^.?!]{0,40}\b(sekarang|saat ini|terkini|2025|2026)\b)", re.IGNORECASE)
CURRENT_TERM = re.compile(
    r"\b(sekarang|saat ini|terkini|tahun ini|2025|2026)\b", re.IGNORECASE)
FREQUENCY = re.compile(
    r"\b(masih\s+(sering|terjadi|banyak)|seringkah|seberapa\s+sering|frekuensi|"
    r"berapa\s+(banyak|kasus)|angka\s+kasus|persentase)\b", re.IGNORECASE)
CURRENT_POLICY = re.compile(
    r"\b(harga|upah minimum|subsidi|apbn|apbd|anggaran)\b[^.?!]{0,50}\b"
    r"(sekarang|terkini|tahun ini|2025|2026)\b", re.IGNORECASE)

app = FastAPI(title="Nalar Warga Chat Backend", version="1.1.0")
SESSIONS: dict[str, list[dict]] = {}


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


def _key(session_id: str | None) -> str:
    return session_id or "default"


def _load_facts() -> list[dict]:
    if not FACTS_FILE.exists():
        return []
    try:
        data = json.loads(FACTS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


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
    if FREQUENCY.search(text):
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


def _build_messages(session_id: str | None, message: str, extra_system: str = "") -> list[dict]:
    history = SESSIONS.get(_key(session_id), [])
    system = ANSWER_CONTRACT + extra_system
    examples = select_fewshot(classify_intent(message), message, k=2) if USE_DYNAMIC_FEWSHOT else []
    return ([{"role": "system", "content": system}, *examples,
             *history[-MAX_HISTORY:], {"role": "user", "content": message}])


def call_ollama(messages: list[dict], temperature: float = 0.5) -> dict:
    payload = {"model": MODEL_NAME, "messages": messages, "stream": False,
               "options": {"temperature": temperature, "num_predict": 512}}
    try:
        r = requests.post(f"{OLLAMA_API_BASE}/api/chat", json=payload, timeout=180)
        if r.status_code != 200:
            return {"reply": "", "error": f"Ollama HTTP {r.status_code}: {r.text[:200]}"}
        return {"reply": r.json().get("message", {}).get("content", "").strip(), "error": None}
    except Exception as exc:
        return {"reply": "", "error": f"Gagal memanggil model: {exc}"}


@app.get("/health")
def health():
    try:
        r = requests.get(f"{OLLAMA_API_BASE}/api/tags", timeout=3)
        ollama = r.status_code == 200
        models = [m.get("name") for m in r.json().get("models", [])] if ollama else []
    except Exception as exc:
        return {"backend": "ok", "ollama": False, "error": str(exc), "model": MODEL_NAME}
    return {"backend": "ok", "ollama": ollama, "models": models, "model": MODEL_NAME}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    timestamp = datetime.now(WIB).isoformat()
    message = (request.message or "").strip()
    if not message:
        return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                            error="Input pesan kosong.")

    intent = classify_intent(message)

    if intent == "current_person" and not _match_fact(message):
        reply = _caveat()
        return ChatResponse(reply=reply, session_id=request.session_id,
                            timestamp=timestamp, intent=intent)

    fact = _match_fact(message)
    if fact:
        reply = (
            f"{fact.get('answer', '').strip()}\n\n"
            f"Batas: informasi ini berlaku per {fact.get('as_of', 'tanggal tidak dicatat')} "
            f"dan dapat berubah. Sumber: {fact.get('source', 'tidak dicatat')}."
        )
        mode = "guarded"
    else:
        extra = GUARDED_SUFFIX if intent in ("frequency", "current_policy", "current_general") else ""
        temperature = 0.2 if extra else 0.5
        result = call_ollama(_build_messages(request.session_id, message, extra), temperature)
        if result["error"]:
            return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                                error=result["error"], intent=intent)
        reply = result["reply"]
        if intent in ("frequency", "current_policy", "current_general"):
            reply = f"{_caveat()}\n\n{reply}"
        mode = "guarded" if extra else "general"

    history = SESSIONS.get(_key(request.session_id), [])
    history += [{"role": "user", "content": message},
                {"role": "assistant", "content": reply}]
    SESSIONS[_key(request.session_id)] = history[-MAX_HISTORY:]
    return ChatResponse(reply=reply, session_id=request.session_id,
                        timestamp=timestamp, intent=intent)


@app.post("/reset")
def reset_endpoint(session_id: str | None = None):
    SESSIONS.pop(_key(session_id), None)
    return {"status": "reset", "session_id": session_id}
