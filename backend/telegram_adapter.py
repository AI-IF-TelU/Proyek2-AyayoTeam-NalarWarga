"""Nalar Warga — adapter Telegram (long polling) untuk demo lokal.

Meneruskan pesan ke backend FastAPI /chat. Token dibaca dari .env dan tidak dicetak.
"""

import asyncio
import logging
import os
from contextlib import suppress
from pathlib import Path

import requests
from telegram import BotCommand, Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                    level=logging.INFO)
logger = logging.getLogger(__name__)

BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000/chat")
BACKEND_BASE_URL = BACKEND_URL[:-5].rstrip("/") if BACKEND_URL.endswith("/chat") else BACKEND_URL.rstrip("/")
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
MAX_INPUT_CHARS = 2000
LOADING_TEXT = "⏳ Mencari sumber dan menyusun jawaban…"
HELP_TEXT = (
    "Bantuan Nalar Warga\n\n"
    "Perintah:\n"
    "/start — mulai percakapan\n"
    "/help atau /bantuan — tampilkan bantuan ini\n"
    "/reset — hapus konteks percakapan\n\n"
    "Kirim pertanyaan sebagai pesan teks biasa, tanpa format khusus.\n"
    f"Batas pesan: {MAX_INPUT_CHARS} karakter.\n"
    "Topik: politik, pemerintahan, pemilu, partai, dan partisipasi warga."
)
BOT_COMMANDS = [
    BotCommand("start", "Mulai percakapan"),
    BotCommand("help", "Bantuan dan daftar perintah"),
    BotCommand("reset", "Hapus konteks percakapan"),
]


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
            "Ketik /help untuk daftar perintah, atau /reset untuk memulai ulang."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update and update.effective_message:
        await update.effective_message.reply_text(HELP_TEXT)


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id) if update and update.effective_chat else "default"
    try:
        requests.post(f"{BACKEND_BASE_URL}/reset", params={"session_id": chat_id}, timeout=10)
    except Exception:
        pass
    context.user_data.clear()
    if update and update.effective_message:
        await update.effective_message.reply_text("Konteks percakapan telah di-reset.")


async def _keep_typing(context: ContextTypes.DEFAULT_TYPE, chat_id: str) -> None:
    """Pertahankan indikator typing selama request backend berjalan."""
    try:
        while True:
            with suppress(Exception):
                await context.bot.send_chat_action(chat_id=chat_id, action="typing")
            await asyncio.sleep(4)
    except asyncio.CancelledError:
        pass


async def _replace_loading(update: Update, loading, text: str) -> None:
    """Ganti pesan loading dengan hasil; kirim pesan baru bila edit gagal."""
    if loading is not None:
        try:
            await loading.edit_text(text)
            return
        except Exception as exc:
            logger.warning("Gagal mengedit pesan loading: %s", exc)
    if update and update.effective_message:
        await update.effective_message.reply_text(text)


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update or not update.effective_message or not update.effective_message.text:
        return
    text = update.effective_message.text.strip()
    if not text:
        await update.effective_message.reply_text("Pesan kosong. Silakan tulis pertanyaan.")
        return
    if len(text) > MAX_INPUT_CHARS:
        await update.effective_message.reply_text(
            f"Pesan terlalu panjang ({len(text)} karakter). "
            f"Maksimal {MAX_INPUT_CHARS} karakter per pertanyaan."
        )
        return

    chat_id = str(update.effective_chat.id)
    loading = None
    typing_task = None
    try:
        loading = await update.effective_message.reply_text(LOADING_TEXT)
        typing_task = asyncio.create_task(_keep_typing(context, chat_id))

        r = await asyncio.to_thread(
            requests.post, BACKEND_URL,
            json={"message": text, "session_id": chat_id}, timeout=180,
        )
        try:
            data = r.json()
        except ValueError:
            data = {}

        if r.status_code != 200:
            detail = str(data.get("detail") or "").strip()
            message = f"⚠️ Backend menolak permintaan (HTTP {r.status_code})."
            if detail:
                message += f"\n{detail}"
            await _replace_loading(update, loading, message)
            return

        reply = (data.get("reply") or "").strip()
        if data.get("error"):
            message = f"⚠️ {data['error']}"
        elif not reply:
            message = "⚠️ Maaf, jawaban kosong. Coba lagi."
        else:
            message = reply[:4000]
        await _replace_loading(update, loading, message)
    except requests.exceptions.Timeout:
        await _replace_loading(
            update, loading,
            "⏱️ Maaf, jawaban terlalu lama (timeout). Coba lagi.",
        )
    except requests.exceptions.ConnectionError:
        await _replace_loading(
            update, loading,
            "🔌 Maaf, backend tidak dapat dihubungi. "
            "Pastikan backend dan Ollama sedang berjalan.",
        )
    except Exception as exc:
        logger.error("Error tidak terduga: %s", exc)
        await _replace_loading(update, loading, "⚠️ Maaf, terjadi kesalahan.")
    finally:
        if typing_task is not None:
            typing_task.cancel()
            with suppress(asyncio.CancelledError):
                await typing_task


async def post_init(application: Application) -> None:
    """Daftarkan menu perintah agar bisa diketuk dari UI Telegram."""
    try:
        await application.bot.set_my_commands(BOT_COMMANDS)
        logger.info("Menu perintah Telegram terdaftar.")
    except Exception as exc:
        logger.warning("Gagal mendaftarkan menu perintah: %s", exc)


def build_application() -> Application | None:
    token = load_token()
    if not token:
        logger.error("Token bot tidak tersedia di .env")
        return None
    application = Application.builder().token(token).post_init(post_init).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler(["help", "bantuan"], help_command))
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
