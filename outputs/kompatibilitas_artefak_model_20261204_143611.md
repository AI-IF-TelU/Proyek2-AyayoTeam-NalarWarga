# Laporan Kompatibilitas Artefak Model — M3-T01-S01

**Subtask:** M3-T01-S01 (Anggota 3 — Firdaus Akbar Amrullah)
**Tanggal:** 2026-12-04 14:36:11
**Base Model:** Qwen/Qwen2.5-3B-Instruct
**Target Kuantisasi:** q4_K_M

## 1. Artefak Model Lokal

| Jenis | Ditemukan | Detail |
|-------|-----------|--------|
| — | ❌ | Tidak ada artefak model ditemukan di repo |

## 2. Format yang Didukung Ollama

| Format | Didukung | Catatan |
|--------|----------|---------|
| GGUF | ✅ | Format native Ollama via llama.cpp |
| Hugging Face (safetensors/pytorch_model.bin) | ❌ | Perlu konversi ke GGUF dulu |
| LoRA/PEFT adapter | ❌ | Perlu merge ke base model lalu konversi GGUF |
| ONNX | ❌ | Tidak didukung Ollama |

## 3. Estimasi Kebutuhan Memori

- Base parameter: 3.09B
- Quantization target: q4_K_M (~4.5 bits/param)
- Estimasi ukuran GGUF: **1.74 GB**
- VRAM/RAM minimum: **3.2 GB** (model + context + KV cache + overhead)

## 4. Tokenizer

- Tokenizer: BPE (Byte Pair Encoding)
- Vocab size: ~151,643 tokens
- Kompatibilitas: Didukung native llama.cpp/GGUF

## 5. Checklist Prasyarat Deployment

| Item | Status | Catatan |
|------|--------|---------|
| Artefak GGUF q4_K_M tersedia | ❌ BELUM | Training v3 + export GGUF belum dijalankan (M2-T04/M2-T05) |
| Base model Qwen2.5-3B-Instruct identified | ✅ YA | Ditetapkan di TECH_STACK.md |
| Tokenizer kompatibel llama.cpp | ✅ YA | BPE, vocab ~151k, native support |
| Ollama terpasang di mesin deployment | ❌ BELUM | Akan dilakukan M3-T02-S01 |
| Modelfile dengan system prompt Nalar Warga | ❌ BELUM | Akan dibuat M3-T02-S04 |
| System prompt final disetujui tim | ✅ YA | Lampiran A notebook + AI_RULES.md |
| Kuantisasi target q4_K_M dikonfirmasi | ✅ YA | TECH_STACK.md bagian 7 |

## 6. Status Artefak dari Anggota 2 (M2-T05)

### adapter_pilot_20_baris
- **Status:** ADA (lama)
- **detail:** Dilatih pada pilot 20 baris (train=16/val=2), bukan dataset v3
- **lokasi:** Tidak ditemukan di repo (sudah dihapus saat cleanup)

### adapter_v3_423_baris
- **Status:** BELUM ADA
- **detail:** Training pada dataset v3 (train=336/val=39/test=48) belum dijalankan
- **alasan:** torch CPU-only di mesin Anggota 2; training diarahkan ke cloud (Colab/Kaggle)

### merged_model_v3
- **Status:** BELUM ADA
- **detail:** Merge adapter v3 ke base model belum dilakukan

### gguf_q4km_v3
- **Status:** BELUM ADA
- **detail:** Export GGUF q4_K_M dari merged model v3 belum dilakukan
- **target:** M2-T05-S02

## 7. Kesimpulan & Rekomendasi

> **STATUS: ARTEFAK GGUF FINAL (q4_K_M) BELUM TERSEDIA**

**Gap utama:**
1. Fine-tuning pada dataset v3 (423 baris) belum dieksekusi (M2-T04-S02)
2. Merge adapter + export GGUF q4_K_M belum dilakukan (M2-T05-S02)
3. Verifikasi model fine-tuned v3 belum dilakukan (M2-T05-S01)

**Rekomendasi:**
1. Koordinasi dengan Anggota 2 untuk timeline training v3 di cloud (Colab/Kaggle T4)
2. Tunggu artefak GGUF q4_K_M final sebelum melanjutkan M3-T02 (persiapan Ollama)
3. Sementara itu, bisa mempersiapkan: instalasi Ollama, Modelfile template, backend FastAPI skeleton

**Estimasi ketersediaan artefak:** bergantung jadwal training cloud Anggota 2.