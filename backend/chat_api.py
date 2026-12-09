"""Nalar Warga — FastAPI /chat backend (dihasilkan dari notebook M3-T03-S01).

Endpoint:
- GET  /health  : status backend + model
- POST /chat    : kirim pesan, dapatkan jawaban dari Ollama
- POST /reset   : hapus riwayat percakapan satu sesi

Token/secret tidak disimpan di file ini.
"""

import os
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from fastapi import FastAPI
from pydantic import BaseModel, Field

OLLAMA_API_BASE = os.environ.get("OLLAMA_API_BASE", "http://127.0.0.1:11434")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "nalar-warga")
WIB = ZoneInfo("Asia/Jakarta")
MAX_HISTORY = 6

SYSTEM_PROMPT = (
    "Anda adalah Nalar Warga, tutor literasi politik berbahasa Indonesia. Jelaskan dengan sederhana, "
    "bertahap, netral, dan nonpartisan. Gunakan contoh kehidupan sehari-hari bila membantu. Pisahkan "
    "fakta, interpretasi, dan opini. Jika informasi tidak pasti atau berpotensi berubah, katakan dengan "
    "jujur. Jangan mengarang angka, isi peraturan, jabatan, atau rekam jejak."
)

app = FastAPI(title="Nalar Warga Chat Backend", version="1.0.0")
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


def _key(session_id: str | None) -> str:
    return session_id or "default"


def _build_messages(session_id: str | None, message: str) -> list[dict]:
    history = SESSIONS.get(_key(session_id), [])
    return [{"role": "system", "content": SYSTEM_PROMPT}, *history[-MAX_HISTORY:],
            {"role": "user", "content": message}]


@app.get("/health")
def health():
    try:
        r = requests.get(f"{OLLAMA_API_BASE}/api/tags", timeout=3)
        ollama = r.status_code == 200
        models = [m.get("name") for m in r.json().get("models", [])] if ollama else []
    except Exception as exc:
        ollama, models = False, []
        return {"backend": "ok", "ollama": False, "error": str(exc), "model": MODEL_NAME}
    return {"backend": "ok", "ollama": ollama, "models": models, "model": MODEL_NAME}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    timestamp = datetime.now(WIB).isoformat()
    message = (request.message or "").strip()
    if not message:
        return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                            error="Input pesan kosong.")

    messages = _build_messages(request.session_id, message)
    payload = {"model": MODEL_NAME, "messages": messages, "stream": False,
               "options": {"temperature": 0.7, "num_predict": 512}}
    try:
        r = requests.post(f"{OLLAMA_API_BASE}/api/chat", json=payload, timeout=180)
        if r.status_code != 200:
            return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                                error=f"Ollama HTTP {r.status_code}: {r.text[:200]}")
        reply = r.json().get("message", {}).get("content", "").strip()
        history = SESSIONS.get(_key(request.session_id), [])
        history += [{"role": "user", "content": message},
                    {"role": "assistant", "content": reply}]
        SESSIONS[_key(request.session_id)] = history[-MAX_HISTORY:]
        return ChatResponse(reply=reply, session_id=request.session_id, timestamp=timestamp)
    except Exception as exc:
        return ChatResponse(reply="", session_id=request.session_id, timestamp=timestamp,
                            error=f"Gagal memanggil model: {exc}")


@app.post("/reset")
def reset_endpoint(session_id: str | None = None):
    SESSIONS.pop(_key(session_id), None)
    return {"status": "reset", "session_id": session_id}
