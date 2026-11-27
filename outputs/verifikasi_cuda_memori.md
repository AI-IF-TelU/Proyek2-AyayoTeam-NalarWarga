# Verifikasi Driver/CUDA dan Konsumsi Memori GPU — M2-T02-S03

**Subtask:** M2-T02-S03 (Anggota 2) · **Tanggal:** 2026-11-27 · **Bagian notebook:** Persiapan Environment dan Pemeriksaan Hardware

## 1. Hasil Verifikasi Driver & CUDA

| Item | Nilai |
|---|---|
| GPU | NVIDIA GeForce RTX 3050 Ti Laptop GPU |
| Driver NVIDIA | 555.97 |
| CUDA (runtime driver) | 12.5 (dilaporkan nvidia-smi) |
| Compute capability | 8.6 |
| VRAM total | 4096 MiB (4.0 GiB) |
| VRAM terpakai (baseline) | 0 MiB |
| VRAM tersisa (baseline) | 3962 MiB |
| nvidia-smi error | - |

## 2. Hasil Verifikasi PyTorch / CUDA

| Item | Nilai |
|---|---|
| Python | 3.14.0 (tags/v3.14.0:ebf955d, Oct  7 2025, 10:15:03) [MSC v.1944 64 bit (AMD64)] |
| torch terpasang | True |
| torch versi | 2.14.1+cpu |
| torch CUDA build | None (CPU-only) |
| torch.cuda.is_available() | False |
| Jumlah device CUDA | 0 |
| torch error | - |

## 3. Hasil Uji Ringan Konsumsi Memori GPU

| Item | Nilai |
|---|---|
| Uji berhasil | False |
| Alasan | torch.cuda.is_available() = False (build CPU-only) |
| Detail | build torch = 2.14.1+cpu |

## 4. Interpretasi

- **Driver CUDA terdeteksi:** NVIDIA driver 555.97 dengan CUDA runtime 12.5, GPU RTX 3050 Ti Laptop (compute capability 8.6). Perangkat mendukung CUDA.
- **Build torch CPU-only:** torch 2.14.1+cpu adalah build `+cpu`, `torch.version.cuda = None`, sehingga `torch.cuda.is_available() = False`. Ini adalah kondisi lingkungan, bukan bukti GPU tidak berfungsi.
- **Uji memori GPU tidak dapat dijalankan:** karena build torch CPU-only, alokasi tensor pada `device='cuda'` gagal. Perlu pemasangan varian torch CUDA yang kompatibel (driver 12.5 + Unsloth) sebelum QLoRA dapat dijalankan secara lokal.
- **VRAM:** 4096 MiB (4.0 GiB), di bawah target rencana 8 GB (`docs/TECH_STACK.md` bagian 5). Training utama tetap ke cloud tier T4 (keputusan M2-T01-S01).

## 5. Artefak

- `outputs/verifikasi_cuda_memori.json` — hasil mesin lengkap.
- `outputs/verifikasi_cuda_memori.md` — laporan manusia (berkas ini).

## 6. Batasan

- Build torch CPU-only belum memungkinkan uji konsumsi memori GPU nyata melalui PyTorch.
- Tidak ada bobot model yang diunduh, tidak ada training (terjadi S04/S05).
- Angka VRAM berasal dari pemeriksaan baseline nvidia-smi, bukan pengukuran selama training.
