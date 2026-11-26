# Keputusan Training Stack — Unsloth + QLoRA (M2-T02-S01)

**Subtask:** M2-T02-S01 (Anggota 2) · **Tanggal:** 2026-11-26 · **Status:** **DIKONFIRMASI**
**Dibuat oleh:** sel notebook `M2-T02-S01` (bukan ditulis manual)

## 1. Keputusan

Training stack tetap seperti `docs/TECH_STACK.md`: **Unsloth + QLoRA**
(4-bit NF4, bf16) dengan base **Qwen2.5-3B-Instruct**.
`TECH_STACK.md` **tidak diubah**. Kendala yang tercatat semuanya berkategori *lingkungan*
(dibenahi pada S02/S03), bukan konflik kompatibilitas yang menuntut alternatif.

## 2. Kebutuhan versi paket

| Paket | Kebutuhan |
|---|---|
| `python` | >=3.9,<3.15 |
| `torch` | >=2.4.0,<2.15.0 |
| `bitsandbytes` | >=0.45.5 (kecuali 0.46.0 dan 0.48.0) |
| `peft` | >=0.18.0 (kecuali 0.11.0) |
| `trl` | >=0.18.2,<=1.15.0 (kecuali 0.19.0) |
| `transformers` | >=4.52.4,<=5.17.0 (beberapa versi dikecualikan) |

Sumber (diperiksa 2026-11-26):

| URL | Tanggal | Isi |
|---|---|---|
| `https://pypi.org/pypi/unsloth/json` | 2026-11-26 | requires_python + requires_dist paket unsloth |
| `https://unsloth.ai/docs/get-started/install/pip-install.md` | 2026-11-26 | snippet instalasi: daftar build CUDA/torch yang didukung |

## 3. Lingkungan aktual

| Item | Nilai |
|---|---|
| Python | 3.14.0 |
| torch | tidak terpasang |
| torch CUDA build | None (CPU-only) |
| torch.cuda.is_available() | None |
| Jumlah device CUDA | 0 |
| GPU | NVIDIA GeForce RTX 3050 Ti Laptop GPU |
| VRAM | 4096 MiB (4.0 GiB) |
| Driver | 555.97 |
| Compute capability | 8.6 |

| Paket | Versi terpasang |
|---|---|
| `unsloth` | tidak terpasang |
| `unsloth_zoo` | tidak terpasang |
| `torch` | tidak terpasang |
| `bitsandbytes` | tidak terpasang |
| `peft` | tidak terpasang |
| `trl` | tidak terpasang |
| `transformers` | tidak terpasang |
| `xformers` | tidak terpasang |

## 4. Kendala teknis

| Kode | Kategori | Temuan | Status | Bukti | Dampak | Tindak lanjut |
|---|---|---|---|---|---|---|
| K1 | lingkungan | Python aktif 3.14.0 | **OK** | platform.python_version() | Rentang yang didukung metadata unsloth: >=3.9,<3.15 | - |
| K2 | lingkungan | torch None (cuda build: None), cuda.is_available=None, device=0 | **BELUM SIAP** | import torch + torch.cuda.is_available() | Paket torch tidak terpasang: QLoRA CUDA belum bisa dijalankan di lingkungan ini | S02: pasang torch varian CUDA yang cocok dengan kebutuhan unsloth; S03: verifikasi torch.cuda.is_available() + ukur memori |
| K3 | lingkungan | GPU NVIDIA GeForce RTX 3050 Ti Laptop GPU, VRAM 4096 MiB (4.0 GiB), driver 555.97, compute capability 8.6 | **TERBATAS** | nvidia-smi --query-gpu (sama dengan M2-T01-S01) | VRAM lokal di bawah target rencana 8 GB (`TECH_STACK.md` bagian 5); training utama di cloud sudah diputuskan pada M2-T01-S01 | S03: ukur konsumsi memori nyata; training utama tetap di cloud tier T4 |
| K4 | lingkungan | Paket stack terpasang: belum ada | **BELUM SIAP** | importlib.metadata.version per paket | Environment training belum dibentuk; ini isi tugas S02, bukan konflik stack | S02: buat/aktifkan venv + instal unsloth & dependensi, catat versi ke requirements-training.txt |

Tidak ada kendala berkategori **kompatibilitas**, jadi belum ada alternatif yang perlu diajukan
ke tim. Bila uji S02/S03 menemukan incompatibilitas nyata (misal build `bitsandbytes`/`xformers`
tidak cocok dengan driver 555.97), temuan itu wajib didokumentasikan dan
didiskusikan **sebelum** keputusan stack diubah.

## 5. Kesimpulan

1. Stack **Unsloth + QLoRA** dikonfirmasi; keputusan `TECH_STACK.md` tidak berubah.
2. Kendala K2/K3/K4 adalah kondisi lingkungan yang memang menjadi isi S02 dan S03.
3. CUDA 12.5 pada M2-T01-S01 adalah versi runtime driver, bukan toolkit; kecocokan build
   diverifikasi lewat uji, bukan disimpulkan dari nomor versi.

## 6. Batasan

- Tidak ada instalasi paket, unduhan bobot, atau training pada Subtask ini.
- Kebutuhan versi berasal dari metadata/dokumentasi resmi pada 2026-11-26; belum diverifikasi runtime.
- Angka VRAM/driver berasal dari pemeriksaan perangkat lokal, bukan pengukuran konsumsi training.
