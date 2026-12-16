# Menjalankan Nalar Warga + Telegram Bot

Bot proyek: `@NalarWarga_bot` (dibuat via @BotFather).

## 1. Prasyarat
- Model terdaftar di Ollama dengan nama `nalar-warga` (Bagian 3 notebook, sel 3.1).
- Backend FastAPI berjalan di `http://127.0.0.1:8000`.
- Bot dibuat melalui **@BotFather** (`/newbot`).

## 2. Variabel environment (`.env` di root repo)
```
TELEGRAM_BOT_TOKEN=<token dari BotFather>
OLLAMA_MODEL=nalar-warga
OLLAMA_API_BASE=http://127.0.0.1:11434
BACKEND_URL=http://127.0.0.1:8000/chat
```
`.env` sudah masuk `.gitignore`. Jangan menempel token ke notebook, log, atau commit.

## 3. Urutan menjalankan
```bash
# terminal 1 — Ollama
ollama serve

# terminal 2 — backend
python -m uvicorn backend.chat_api:app --host 127.0.0.1 --port 8000

# terminal 3 — bot
python backend/telegram_adapter.py
```

## 4. Perintah dan batasan
- `/start` — sambutan; `/help` atau `/bantuan` — daftar perintah; `/reset` — hapus konteks percakapan.
- Pesan lebih dari 2.000 karakter ditolak adapter; kirim pertanyaan sebagai teks biasa tanpa format khusus.
- Bot hanya aktif saat host, backend, dan Ollama berjalan.
- Demo lokal memakai long polling; webhook hanya bila dipublikasikan dengan HTTPS.
- Riwayat percakapan disimpan di memori proses (maksimal 6 pesan per sesi) dan hilang saat restart.
- Rate limit Telegram tetap berlaku; jangan mengirim pesan massal.
- Token tidak boleh muncul di screenshot, log, atau Git. Sanitasi sebelum presentasi.

## 5. Handoff ke Anggota 4
- Gunakan kanal Telegram sebagai lapisan antarmuka; bukti teknis dataset, fine-tuning, dan evaluasi
  tetap berada di Bagian 1–4 notebook.
- Uji pertanyaan dari tiap modul + `/start` + `/help` + `/reset` sebelum presentasi; simpan tangkapan layar yang sudah disanitasi.
