# Konfirmasi Runtime Ollama & Deployment Steps — M3-T01-S03

**Subtask:** M3-T01-S03 (Anggota 3 — Firdaus Akbar Amrullah)
**Tanggal:** 2026-12-04 22:47:28

## 1. Runtime Terpilih

| Item | Nilai |
|------|-------|
| **Runtime** | **Ollama** |
| **Versi** | **0.40.21** |
| **Tanggal Rilis** | 2026-12-04 |
| **Format Model** | GGUF |
| **Kuantisasi Demo** | q4_K_M |
| **Skor Tertimbang** | **95.2%** |

## 2. Basis Keputusan

- **TECH_STACK.md Final:** Ya (Bagian 1, 3.5, 7)
- **M3-T01-S01 Artefak:** `kompatibilitas_artefak_model_20261204_143611.json/.md`
- **M3-T01-S02 Perbandingan:** `perbandingan_runtime_ollama_20261204_223320.json/.md`

### Alasan Utama Pemilihan

1. Skor tertimbang tertinggi (95.2%) di antara 4 kandidat runtime
2. Native GGUF support tanpa konfigurasi kompleks
3. Single binary installer di semua platform (Windows/macOS/Linux)
4. REST API standar (/api/generate, /api/chat) dengan streaming, mudah integrasi FastAPI
5. Modelfile system untuk system prompt, template, parameter terpusat & versionable
6. Manajemen model otomatis (pull, list, rm, auto-unload idle)
7. Dokumentasi resmi lengkap, komunitas Discord/GitHub aktif
8. Overhead daemon ringan (~100-200MB), manajemen KV cache & context otomatis

## 3. Status Persetujuan Tim

> **STATUS: DISETUJUI** [OK]

Keputusan runtime sudah final di TECH_STACK.md (team decision). M3-T01-S01 dan M3-T01-S02 mendokumentasikan validasi teknis. Konfirmasi ini formalisasi untuk audit trail sebelum implementasi M3-T02.

## 4. Outline Langkah Deployment (M3-T02 sampai M3-T04)

### M3-T02: Persiapan Model untuk Runtime Lokal

| Subtask | Deskripsi |
|---------|-----------|
| M3-T02 | Persiapan model untuk runtime lokal |
| M3-T02-S01 | Instal Ollama v0.40.21 via ollama.com; verifikasi versi & status instalasi; cek RAM/VRAM/disk |
| M3-T02-S02 | Periksa artefak GGUF dari Anggota 2; jika belum GGUF, konversi via llama.cpp convert-hf-to-gguf.py |
| M3-T02-S03 | Evaluasi kuantisasi q4_K_M (demo) vs fp16; catat trade-off ukuran/kecepatan/kualitas dengan Anggota 2 |
| M3-T02-S04 | Buat Modelfile dengan system prompt Nalar Warga; jalankan ollama create; test ollama run |
| M3-T02-S05 | Smoke test inference: prompt edukasi politik 4 modul; bandingkan base vs fine-tuned; catat respons time + stabilitas |

### M3-T03: Pembuatan Demo Chatbot Lokal

| Subtask | Deskripsi |
|---------|-----------|
| M3-T03 | Pembuatan demo chatbot lokal |
| M3-T03-S01 | Definisikan backend FastAPI /chat minimum (kontrak request/response, batasan interaksi) |
| M3-T03-S02 | Implementasi pemanggilan Ollama API (http://localhost:11434/api/chat) dari /chat; handle error |
| M3-T03-S03 | Manajemen memori percakapan: batasi context length, handle reset conversation |
| M3-T03-S04 | Uji alur input->respons dengan pertanyaan 4 modul; uji error handling; dokumentasikan |

### M3-T04: Integrasi Chatbot Telegram (BotFather)

| Subtask | Deskripsi |
|---------|-----------|
| M3-T04 | Integrasi chatbot Telegram (BotFather) |
| M3-T04-S01 | Buat bot via @BotFather (/newbot); simpan token di .env lokal; verifikasi getMe |
| M3-T04-S02 | Implementasi adapter Telegram (long polling) -> backend FastAPI /chat; handle /start, /reset, error |
| M3-T04-S03 | Uji end-to-end: 4 modul, input invalid, /start, /reset; sanitasi log (no token) |
| M3-T04-S04 | Dokumentasi setup BotFather, env vars, cara jalan bot+backend+Ollama, batasan, handoff ke Anggota 4 |

## 5. Prasyarat M3-T02 (Sebelum Instalasi Ollama)

| Prasyarat | Status |
|-----------|--------|
| Artefak model GGUF q4_K_M dari Anggota 2 (M2-T05-S02) - STATUS: BELUM TERSEDIA |
| Ollama v0.40.21 terpasang di mesin deployment - STATUS: BELUM (M3-T02-S01) |
| System prompt final Nalar Warga disetujui - STATUS: YA (Lampiran A + AI_RULES.md) |
| Kuantisasi target q4_K_M dikonfirmasi - STATUS: YA (TECH_STACK.md Bagian 7) |

## 6. Next Action

> **Lanjutkan ke M3-T02-S01 (Instalasi Ollama) sambil menunggu artefak GGUF dari Anggota 2**

---
*Konfirmasi digenerate otomatis oleh M3-T01-S03 execution script pada 2026-12-04T22:47:28.959067*