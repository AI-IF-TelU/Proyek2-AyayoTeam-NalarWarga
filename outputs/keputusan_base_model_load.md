# Pemuatan Base Model Qwen2.5-3B-Instruct (4-bit NF4) — M2-T02-S04

**Subtask:** M2-T02-S04 (Anggota 2) · **Tanggal:** 2026-11-27 · **Bagian notebook:** Persiapan Environment dan Pemeriksaan Hardware

## 1. Model yang Dimuat

| Item | Nilai |
|---|---|
| Model ID | Qwen/Qwen2.5-3B-Instruct |
| Revisi / commit hash | - |
| Quantization | - |
| Model termuat | False |
| Error pemuatan | torch.cuda.is_available() = False (build torch CPU-only: 2.14.1+cpu). Unsloth FastLanguageModel load_in_4bit memerlukan CUDA; model tidak dapat dimuat di GPU pada lingkungan ini. |

## 2. Kondisi Environment

| Item | Nilai |
|---|---|
| Python | 3.14.0 (tags/v3.14.0:ebf955d, Oct  7 2025, 10:15:03) [MSC v.1944 64 bit (AMD64)] |
| torch versi | 2.14.1+cpu |
| torch CUDA build | None (CPU-only) |
| torch.cuda.is_available() | False |
| Jumlah device CUDA | 0 |
| torch error | - |

## 3. Konsumsi VRAM

| Item | Nilai |
|---|---|
| VRAM sebelum load | 0 MiB terpakai / 4096 MiB total |
| VRAM setelah load | - MiB terpakai / - MiB total |
| Selisih | - MiB |

## 4. Uji Inferensi (Satu Prompt Edukasi Politik)

| Item | Nilai |
|---|---|
| Prompt | - |
| Respons | - |
| Error inferensi | - |

## 5. Interpretasi

- **Model tidak dapat dimuat.** Build torch yang terpasang adalah `2.14.1+cpu` (CPU-only), sehingga `torch.cuda.is_available() = False`. Unsloth `FastLanguageModel.from_pretrained` dengan `load_in_4bit=True` memerlukan CUDA dan tidak dapat dijalankan pada lingkungan ini.
- **VRAM:** 4096 MiB (4.0 GiB), di bawah target rencana 8 GB. Bahkan bila CUDA tersedia, memuat model 3B dalam 4-bit NF4 mendekati batas VRAM lokal.
- **Tindak lanjut:** Pasang varian torch CUDA yang kompatibel dengan driver 12.5 dan Unsloth, lalu ulangi pemuatan model. Ini adalah risiko tersisa dari M2-T02-S03.

## 6. Artefak

- `outputs/keputusan_base_model_load.json` — hasil mesin lengkap.
- `outputs/keputusan_base_model_load.md` — laporan manusia (berkas ini).

## 7. Batasan

- Tidak ada bobot model yang berhasil dimuat (build CPU-only).
- Tidak ada fine-tuning, tidak ada training (terjadi M2-T03–M2-T04).
- Tidak ada pengubahan pada `docs/TECH_STACK.md`.
- Angka VRAM berasal dari pemeriksaan baseline nvidia-smi, bukan pengukuran selama training.
