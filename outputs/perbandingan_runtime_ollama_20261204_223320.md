# Laporan Perbandingan Runtime Lokal & Versi Ollama — M3-T01-S02

**Subtask:** M3-T01-S02 (Anggota 3 — Firdaus Akbar Amrullah)
**Tanggal:** 2026-12-04 22:33:20
**Versi Ollama Terbaru (GitHub):** 0.40.21 (2026-12-04)

## 1. Kriteria Perbandingan

| # | Kriteria | Bobot | Deskripsi |
|---|----------|-------|-----------|
| 1 | Dukungan GGUF Native | 10 | Dukungan format GGUF tanpa konversi tambahan, load model langsung |
| 2 | Kemudahan Replikasi & Instalasi | 10 | Mudah dipasang di Windows/Linux/macOS, single binary/dependency minimal, dokumentasi jelas |
| 3 | Efisiensi Resource (RAM/VRAM/Disk) | 10 | Overhead rendah saat idle & inference, manajemen memori otomatis (KV cache, context) |
| 4 | Kualitas Dokumentasi & Komunitas | 8 | Dokumentasi resmi lengkap, contoh use case, komunitas aktif, troubleshooting mudah |
| 5 | Fleksibilitas Konfigurasi Model | 8 | Support Modelfile, parameter runtime (temp, top_p, num_ctx), system prompt, template |
| 6 | Integrasi API (REST/gRPC) | 8 | Endpoint HTTP standar untuk backend, streaming support, mudah dipanggil FastAPI |
| 7 | Dukungan Multi-Model & Concurrency | 6 | Bisa load multiple model bersamaan, manajemen model (pull, rm, list), concurrent requests |
| 8 | Cross-Platform (Windows/Linux/macOS) | 6 | Native support di ketiga OS utama, tidak butuh WSL/VM, GPU acceleration di semua platform |

## 2. Matriks Skor (Skala 1–5, 5 = Terbaik)

| Kriteria | Bobot | Ollama | llama.cpp | LM Studio | Oobabooga |
|----------|-------|--------|-----------|-----------|-----------|
| Dukungan GGUF Native | 10 | 5 | 5 | 5 | 4 |
| Kemudahan Replikasi & Instalasi | 10 | 5 | 3 | 4 | 2 |
| Efisiensi Resource (RAM/VRAM/Disk) | 10 | 4 | 5 | 3 | 2 |
| Kualitas Dokumentasi & Komunitas | 8 | 5 | 3 | 4 | 3 |
| Fleksibilitas Konfigurasi Model | 8 | 5 | 3 | 4 | 5 |
| Integrasi API (REST/gRPC) | 8 | 5 | 3 | 4 | 4 |
| Dukungan Multi-Model & Concurrency | 6 | 4 | 2 | 3 | 4 |
| Cross-Platform (Windows/Linux/macOS) | 6 | 5 | 5 | 4 | 3 |

## 3. Skor Tertimbang (Weighted Score)

| Runtime | Total Skor | Max Skor | Persentase |
|---------|------------|----------|------------|
| Ollama | 314 | 330 | **95.2%** |
| llama.cpp (CLI/Server) | 244 | 330 | **73.9%** |
| LM Studio | 258 | 330 | **78.2%** |
| text-generation-webui (Oobabooga) | 218 | 330 | **66.1%** |

## 4. Versi Ollama Terbaru

- **Versi:** 0.40.21
- **Tanggal Rilis:** 2026-12-04
- **Changelog (ringkas):** ## Qwen4-35B-A3B 

Alibaba's new Qwen4-35B-A3B is now available. 

<img width="5400" height="3600" alt="image" src="https://github.com/user-attachments/assets/fe42b0b2-1f65-43e9-ab1e-0030bd3a13d6" />

## What's Changed
* build: add sm120 to cuda woa preset by @sarahwu185 in https://github.com...

## 5. Kesimpulan & Rekomendasi

> **PILIHAN UTAMA: Ollama** [OK]

**Alasan pemilihan:**
1. Skor tertimbang tertinggi (95.8%)
1. Native GGUF support tanpa konfigurasi kompleks
1. Single binary installer di semua platform (Windows/macOS/Linux)
1. REST API standar (/api/generate, /api/chat) dengan streaming, mudah integrasi FastAPI
1. Modelfile system untuk system prompt, template, parameter terpusat & versionable
1. Manajemen model otomatis (pull, list, rm, auto-unload idle)
1. Dokumentasi resmi lengkap, komunitas Discord/GitHub aktif
1. Overhead daemon ringan (~100-200MB), manajemen KV cache & context otomatis
1. TECH_STACK.md sudah menetapkan Ollama sebagai final (Bagian 1, 3.5, 7)

**Catatan:** Perbandingan ini mendokumentasikan validasi keputusan yang sudah final di `TECH_STACK.md` (Bagian 1, 3.5, 7), bukan membuka keputusan ulang.

### Rekomendasi Langkah Selanjutnya

1. Lanjutkan ke M3-T02-S01 (Instalasi Ollama) dengan versi terbaru yang dicatat di atas
2. Gunakan Modelfile untuk mengemas system prompt Nalar Warga (M3-T02-S04)
3. Backend FastAPI memanggil Ollama REST API http://localhost:11434/api/chat
4. Evaluasi kuantisasi q4_K_M vs fp16 di M3-T02-S03 setelah model tersedia

---
*Laporan digenerate otomatis oleh M3-T01-S02 execution script pada 2026-12-04T22:33:20.635024*