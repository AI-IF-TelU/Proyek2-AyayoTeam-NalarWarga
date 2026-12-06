"""Nalar Warga Telegram Bot Adapter (long polling untuk demo lokal).

Meneruskan pesan Telegram ke backend FastAPI /chat dan mengembalikan jawaban.
Menangani perintah /start, /reset, input kosong, error koneksi, timeout, dan rate limit.

Catatan: Token bot tidak dicetak ke notebook/log. Token diambil dari .env.
"""

import logging
import os
import time
from pathlib import Path

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
except ImportError:
    Application = None
    CommandHandler = None
    MessageHandler = None
    ContextTypes = None
    filters = None
    Update = None

try:
    import requests
except ImportError:
    requests = None

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

BACKEND_URL = "http://localhost:8000/chat"

ENV_FILE = Path(".env")


def load_token() -> str | None:
    """Membaca token bot dari .env (tidak mencetak nilai token)."""
    if not ENV_FILE.exists():
        return None
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            return line.split("=", 1)[1].strip()
    return None


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler perintah /start: sambutan awal."""
    if not update or not update.effective_message:
        return
    await update.effective_message.reply_text(
        "Halo! Saya Nalar Warga, tutor literasi politik. "
        "Silakan ajukan pertanyaan tentang politik, pemerintahan, kebijakan publik, pemilu, "
        "atau partisipasi warga. Ketik /reset untuk mengulangi percakapan."
    )


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler perintah /reset: menghapus konteks percakapan."""
    if not update or not update.effective_message:
        return
    context.user_data.clear()
    await update.effective_message.reply_text(
        "Konteks percakapan telah di-reset. Silakan ajukan pertanyaan baru."
    )


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler pesan teks: meneruskan ke backend /chat dan mengembalikan jawaban."""
    if not update or not update.effective_message or not update.effective_message.text:
        return

    user_text = update.effective_message.text.strip()

    # Validasi input kosong
    if not user_text:
        await update.effective_message.reply_text(
            "Pesan Anda kosong. Silakan tulis pertanyaan tentang literasi politik."
        )
        return

    # Kirim ke backend /chat
    if requests is None:
        await update.effective_message.reply_text(
            "Modul requests tidak terinstal. Tidak dapat menghubungi backend."
        )
        return

    try:
        r = requests.post(
            BACKEND_URL,
            json={"message": user_text},
            timeout=30,
        )
        if r.status_code == 200:
            data = r.json()
            reply = data.get("reply", "Maaf, saya tidak dapat menjawab saat ini.")
            error = data.get("error")
            if error:
                reply += "\n\nCatatan: " + error
            await update.effective_message.reply_text(reply)
        else:
            await update.effective_message.reply_text(
                "Maaf, backend sedang tidak dapat diakses. Silakan coba lagi nanti."
            )
    except requests.exceptions.Timeout:
        await update.effective_message.reply_text(
            "Maaf, respons terlalu lama (timeout). Silakan coba lagi nanti."
        )
    except requests.exceptions.ConnectionError:
        await update.effective_message.reply_text(
            "Maaf, tidak dapat terhubung ke backend. Pastikan server berjalan."
        )
    except Exception as e:
        logger.error("Error tidak terduga: %s", e)
        await update.effective_message.reply_text(
            "Maaf, terjadi kesalahan. Silakan coba lagi nanti."
        )


def build_application() -> Application | None:
    """Membangun aplikasi Telegram bot dengan token dari .env."""
    if Application is None:
        logger.error("python-telegram-bot tidak terinstal")
        return None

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
    """Titik masuk utama untuk menjalankan bot dengan long polling."""
    application = build_application()
    if application is None:
        logger.error("Tidak dapat membangun aplikasi bot. Periksa token dan dependensi.")
        return
    logger.info("Bot Telegram dimulai dengan long polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
