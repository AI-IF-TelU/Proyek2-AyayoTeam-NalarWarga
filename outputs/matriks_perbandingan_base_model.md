# Matriks Perbandingan Base Model — Nalar Warga (M2-T01-S03)

**Subtask:** M2-T01-S03 (Anggota 2) · **Tanggal pemeriksaan:** 2026-11-26 · **Bobot: TIDAK diunduh.**
**Kriteria:** `outputs/kriteria_evaluasi_base_model.json` (S02) — anggaran bobot 3.0 GiB, ~4.5 bit/weight, gate: lisensi, LoRA/QLoRA, GGUF, memori.

## 1. Matriks gate

| Model | Params | Bobot 4-bit (est) | Memori | Lisensi | LoRA/QLoRA | GGUF/Ollama | Status gate |
|---|---|---|---|---|---|---|---|
| Qwen2.5-3B-Instruct | 3.09B | 1.62 GiB | PASS | qwen-research (Qwen Research License Agreement) | PASS | PASS | **GAGAL** |
| Llama-3.2-3B-Instruct | 3.21B | 1.68 GiB | PASS | llama3.2 (Llama 3.2 Community License) | PASS | PASS | **LOLOS** |
| gemma-2-2b-it | 2.61B | 1.37 GiB | PASS | gemma (Gemma Terms of Use) | PASS | PASS | **LOLOS** |
| SEA-LION-v1-7B-IT (representative SEALLM/SEA-LION) | 7.0B | 3.67 GiB | GAGAL | mit | TBD | TBD | **GAGAL** |

Skor kriteria non-gate (Bahasa Indonesia, kemampuan instruksi) **belum diisi** — menunggu uji empiris M2-T02-S05. Klaim resmi tiap kartu model dicatat di JSON; tidak dijadikan bukti lolos.

## 2. Temuan penting: gate lisensi Qwen2.5

`Qwen2.5-3B-Instruct` berlisensi **qwen-research**: penggunaan **non-komersial saja**; komersial perlu lisensi terpisah dari Alibaba Cloud; redistribusi boleh dengan notice "Built with Qwen". Sesuai ambang S02 ("penggunaan non-riset/komersial"), model ini **GAGAL gate lisensi**.

Konsekuensi untuk M2-T01-S04 (keputusan tim, bukan keputusan notebook ini):
- **(a)** Tim merevisi ambang lisensi karena Nalar Warga adalah proyek edukasi/non-komersial — qwen-research tetap boleh dipakai untuk fine-tuning + redistribusi akademik dengan notice.
- **(b)** Tim berpindah ke alternatif yang lolos semua gate: `Llama-3.2-3B-Instruct` (llama3.2) atau `gemma-2-2b-it` (gemma Terms of Use) — keduanya mengizinkan komersial dengan syarat, dan keduanya lolos gate memori + LoRA + GGUF.
- Perubahan keputusan `TECH_STACK.md` hanya boleh dilakukan di S04 dengan persetujuan tim.

## 3. Catatan per model

- **Qwen2.5-3B-Instruct** — LICENSE dibaca penuh: penggunaan NON-KOMERSIAL saja; penggunaan komersial perlu lisensi terpisah; redistribusi boleh dengan notice 'Built with Qwen'. Tidak memenuhi ambang S02 verbatim ('penggunaan non-riset/komersial'). Bahasa: kartu model: 29+ bahasa, termasuk Indonesia.
- **Llama-3.2-3B-Instruct** — Nama lisensi dari metadata kartu HF; teks penuh gated (401 tanpa login). Boleh komersial dengan syarat (kebijakan penggunaan, atribusi, penamaan turunan memuat 'Llama'). Butuh login + persetujuan Meta untuk akses bobot. Bahasa: kartu model: 8 bahasa resmi (En, De, Fr, It, Pt, Hi, Es, Th) - Indonesia TIDAK tercantum.
- **gemma-2-2b-it** — Nama lisensi dari metadata kartu HF; teks penuh gated (401 tanpa login). Boleh komersial dengan Gemma Prohibited Use Policy. Butuh login + persetujuan Google untuk akses bobot. Bahasa: kartu model berbahasa Inggris; pretraining luas tapi instruct fokus Inggris - klaim Bahasa Indonesia tidak eksplisit.
- **SEA-LION-v1-7B-IT (representative SEALLM/SEA-LION)** — MIT (komersial boleh). Varian -Research lama non-komersial; yang dinilai varian komersial. Tidak dioptimalkan untuk keamanan (safety) menurut kartu. Bahasa: kartu model: 11 bahasa SEA termasuk id (Indonesia); fine-tuned dengan ribuan pasangan instruksi Indonesia.

## 4. Sumber + tanggal pemeriksaan

| Sumber | Tanggal periksa | Isi |
|---|---|---|
| https://huggingface.co/Qwen/Qwen2.5-3B-Instruct | 2026-11-26 | kartu model + LICENSE |
| https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct | 2026-11-26 | kartu model (LICENSE gated 401) |
| https://huggingface.co/google/gemma-2-2b-it | 2026-11-26 | kartu model (LICENSE gated 401) |
| https://huggingface.co/aisingapore/SEA-LION-v1-7B-IT | 2026-11-26 | kartu model penuh |

Keterbatasan akses: file LICENSE mentah `meta-llama/*` dan `google/*` gated (HTTP 401 tanpa login) — nama lisensi diambil dari metadata kartu model, teks lengkap perlu dibaca ulang setelah login bila tim memilih opsi (b).

## 5. Batasan

- Estimasi bobot 4-bit memakai ~4.5 bit/weight (konsisten S02), bukan hasil pengukuran `torch`.
- Klaim multibahasa di kartu model BUKAN bukti kualitas Bahasa Indonesia — uji empiris tetap wajib (M2-T02-S05).
- `skor_total` semua model = null; matriks ini tidak menetapkan pemenang.
