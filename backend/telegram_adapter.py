"""Nalar Warga — adapter Telegram (long polling) untuk demo lokal.

Meneruskan pesan ke backend FastAPI /chat. Token dibaca dari .env dan tidak dicetak.
"""

import logging
import os
from pathlib import Path

import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                    level=logging.INFO)
logger = logging.getLogger(__name__)

BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000/chat")
BACKEND_BASE_URL = BACKEND_URL[:-5].rstrip("/") if BACKEND_URL.endswith("/chat") else BACKEND_URL.rstrip("/")
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def load_token() -> str | None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if token:
        return token
    if not ENV_FILE.exists():
        return None
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            return line.split("=", 1)[1].strip()
    return None


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "Halo! Saya Nalar Warga, tutor literasi politik. Tanya bebas dengan bahasa Anda sendiri; "
            "tidak perlu format khusus. Topik: politik, pemerintahan, pemilu, partai, atau partisipasi warga. "
            "/reset untuk memulai ulang."
        )


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id) if update and update.effective_chat else "default"
    try:
        requests.post(f"{BACKEND_BASE_URL}/reset", params={"session_id": chat_id}, timeout=10)
    except Exception:
        pass
    context.user_data.clear()
    if update and update.effective_message:
        await update.effective_message.reply_text("Konteks percakapan telah di-reset.")


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update or not update.effective_message or not update.effective_message.text:
        return
    text = update.effective_message.text.strip()
    if not text:
        await update.effective_message.reply_text("Pesan kosong. Silakan tulis pertanyaan.")
        return
    chat_id = str(update.effective_chat.id)
    try:
        r = requests.post(BACKEND_URL, json={"message": text, "session_id": chat_id}, timeout=180)
        data = r.json() if r.status_code == 200 else {}
        reply = data.get("reply") or "Maaf, backend belum dapat menjawab."
        if data.get("error"):
            reply += "\n\nCatatan: " + data["error"]
        sources = [str(s) for s in (data.get("sources") or []) if s]
        if sources:
            reply += "\n\nSumber: " + ", ".join(sources[:3])
        await update.effective_message.reply_text(reply[:4000])
    except requests.exceptions.Timeout:
        await update.effective_message.reply_text("Maaf, respons terlalu lama (timeout).")
    except requests.exceptions.ConnectionError:
        await update.effective_message.reply_text("Maaf, backend tidak dapat dihubungi.")
    except Exception as exc:
        logger.error("Error tidak terduga: %s", exc)
        await update.effective_message.reply_text("Maaf, terjadi kesalahan.")


def build_application() -> Application | None:
    token = load_token()
    if not token:
        logger.error("Token bot tidak tersedia di .env")
        return None
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("reset", reset_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    return application


def main() -> None:
    application = build_application()
    if application is None:
        return
    logger.info("Bot Telegram dimulai (long polling)...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
