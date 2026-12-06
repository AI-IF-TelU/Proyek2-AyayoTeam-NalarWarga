"""Nalar Warga Chat Backend — FastAPI /chat endpoint.

Spesifikasi demo minimum untuk M3-T03-S01. Endpoint /chat terima pesan
teks dan mengembalikan jawaban dari model lokal via Ollama API.

Catatan: Token/secret tidak ditulis di sini. Integrasi Ollama (port 11434)
belum dapat dijalankan karena dependensi M3-T02 (artefak .gguf + Ollama
running) belum terpenuhi.
"""

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

try:
    from fastapi import FastAPI
    from pydantic import BaseModel, Field
except ImportError:  # FastAPI belum terpasang di environment ini
    FastAPI = None
    BaseModel = object
    Field = lambda *args, **kwargs: None

try:
    import requests
except ImportError:
    requests = None

OLLAMA_API_BASE = "http://localhost:11434"
MODEL_NAME = "nalar-warga"

WIB = ZoneInfo("Asia/Jakarta")


class ChatRequest(BaseModel if BaseModel is not object else dict):
    """Request ke endpoint /chat."""
    message: str = Field(..., description="Pertanyaan pengguna berbahasa Indonesia")
    session_id: str | None = Field(None, description="ID sesi percakapan opsional")


class ChatResponse(BaseModel if BaseModel is not object else dict):
    """Respons dari endpoint /chat."""
    reply: str
    session_id: str | None = None
    timestamp: str
    model: str = MODEL_NAME
    error: str | None = None


app = FastAPI(title="Nalar Warga Chat Backend", version="0.1.0")

SYSTEM_PROMPT = (
    "Anda adalah Nalar Warga, tutor literasi politik berbahasa Indonesia. Jelaskan dengan sederhana, "
    "bertahap, netral, dan nonpartisan. Gunakan contoh kehidupan sehari-hari bila membantu. Pisahkan fakta, "
    "interpretasi, dan opini. Jika informasi tidak pasti atau berpotensi berubah, katakan dengan jujur. "
    "Jangan mengarang angka, isi peraturan, jabatan, atau rekam jejak."
)


def call_ollama_generate(prompt: str, system_prompt: str) -> dict:
    """Panggil Ollama API /api/generate, catat waktu respons."""
    if requests is None:
        return {"reply": None, "error": "modul requests tidak terpasang", "response_time_s": None}
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False,
        "options": {"temperature": 0.7, "num_predict": 512},
    }
    try:
        start = time.time()
        r = requests.post(f"{OLLAMA_API_BASE}/api/generate", json=payload, timeout=120)
        elapsed = time.time() - start
        if r.status_code == 200:
            data = r.json()
            return {"reply": data.get("response", ""), "error": None, "response_time_s": round(elapsed, 3)}
        return {"reply": None, "error": f"HTTP {r.status_code}: {r.text[:200]}", "response_time_s": round(elapsed, 3)}
    except Exception as e:
        return {"reply": None, "error": str(e), "response_time_s": None}


import time  # noqa: E402  (dipakai oleh call_ollama_generate)


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """Endpoint /chat: terima pesan, balas jawaban dari model via Ollama."""
    timestamp = datetime.now(WIB).isoformat()

    # Validasi input kosong
    if not request.message or not request.message.strip():
        return ChatResponse(
            reply="",
            session_id=request.session_id,
            timestamp=timestamp,
            model=MODEL_NAME,
            error="Input pesan kosong. Silakan tulis pertanyaan tentang literasi politik.",
        )

    # Panggil model via Ollama
    result = call_ollama_generate(request.message.strip(), SYSTEM_PROMPT)

    if result["error"] is not None:
        return ChatResponse(
            reply="",
            session_id=request.session_id,
            timestamp=timestamp,
            model=MODEL_NAME,
            error=f"Gagal memanggil model: {result['error']}",
        )

    return ChatResponse(
        reply=result["reply"],
        session_id=request.session_id,
        timestamp=timestamp,
        model=MODEL_NAME,
        error=None,
    )
