# Rencana Implementasi M2-T03-S04 — Pipeline Tokenization QLoRA

## 1. Pemahaman Tujuan dan Batas Scope

**Tujuan:** Mengimplementasikan pemuatan dataset dari `data/processed/`, menerapkan chat template Qwen2.5 (`system` + `user` + `assistant`), memeriksa truncation/padding dan label masking (`train_on_responses_only` / label `-100` untuk token non-assistant), serta menguji beberapa sampel **tanpa menjalankan training penuh**.

**Batas scope (HANYA ini):**
- Memuat dataset `data/processed/{train,validation,test}.jsonl`.
- Mengonversi flat `question`/`answer` + metadata ke format messages Qwen2.5.
- Menerapkan chat template Qwen2.5-3B-Instruct.
- Tokenisasi: `input_ids`, `attention_mask`, `labels` (dengan `-100` pada token prompt/system/user, tidak pada assistant).
- Memeriksa truncation (`max_seq_length=2048` dari S03) dan padding.
- Decode beberapa sampel untuk verifikasi visual (token prompt ter-masking `-100`, token assistant terhitung loss).
- Statistik panjang token & rasio truncation.

**Tidak dalam scope (jangan dikerjakan di subtask ini):**
- Pelatihan model penuh (training) — dilarang secara eksplisit.
- Smoke test training 5–10 step (adalah M2-T04-S01).
- Merge/export adapter ke GGUF (adalah M2-T05).
- Mengubah file dataset di `data/raw/`, `data/interim/`, `data/processed/`.

## 2. Prasyarat dan Status Dependensi

| Dependensi | Status | Bukti |
|---|---|---|
| M1-T04 selesai (dataset final) | [x] Selesai | `data/processed/{train,validation,test}.jsonl` ada (16/2/2 baris) |
| M2-T02 selesai (environment + baseline) | [x] Selesai | Commit `3040531` s.d. `a706e56` |
| M2-T03-S01 selesai (audit dataset) | [x] Selesai | `outputs/laporan_kesiapan_dataset.{md,json}`, commit `51ac840` |
| M2-T03-S02 selesai (metode fine-tuning) | [x] Selesai | `outputs/rancangan_metode_fine_tuning.{md,json}`, commit `a706e56` |
| M2-T03-S03 selesai (konfigurasi training) | [x] Selesai | `outputs/konfigurasi_training.{md,json}`, commit `ac97433` (baru saja) |

**Catatan penting dari audit S01:** dataset saat ini pakai **flat schema** (`question`/`answer` + metadata), **bukan** `messages` seperti yang ditargetkan DATASET_CARD.md §3. M2-T03-S04 harus mengonversi flat schema ke format chat template Qwen2.5 saat pemuatan, bukan mengubah file asli.

**Keterbatasan lingkungan:** build torch CPU-only (`torch.cuda.is_available() = False`), VRAM lokal 4 GiB < target 8 GiB. Oleh karena itu S04 hanya melakukan tokenisasi pada CPU, **tidak** memuat model 3B dan **tidak** training. Verifikasi runtime aktual (smoke test) adalah M2-T04-S01 di cloud T4.

## 3. File / Notebook yang Akan Dibuat atau Diubah

### Notebook: `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` (Bagian 3, sebelum TODO cell idx 83)

Tambah 2 cell baru (markdown + code) di antara cell S03 (idx 82) dan TODO cell (idx 83):

**Cell Markdown (baru):** `### M2-T03-S04 — Pipeline Tokenization QLoRA (Tanpa Training Penuh)`
- Tujuan, alasan, konsep, langkah, prasyarat, expected output.
- Penjelasan chat template Qwen2.5 (`system`/`user`/`assistant`).
- Penjelasan label masking: token `system`/`user` = `-100` (tidak dihitung loss), token `assistant` = token id asli (dihitung loss).
- Penjelasan truncation (`max_seq_length=2048`) dan padding.
- Referensi ke `outputs/konfigurasi_training.json` (S03) dan `outputs/rancangan_metode_fine_tuning.json` (S02).

**Cell Code (baru):** `M2-T03-S04: Implementasi pemuatan dataset, chat template Qwen2.5, truncation/padding/label masking, uji sampel tanpa training penuh`
- Read-only: tidak mengubah file dataset, tidak menjalankan training, tidak mengunduh bobot model.
- Memuat `data/processed/{train,validation,test}.jsonl`.
- Membangun `messages` dari flat `question`/`answer` + system prompt (dari Lampiran A notebook / SYSTEM_PROMPT).
- Menerapkan chat template Qwen2.5 via tokenizer.
- Tokenisasi: `input_ids`, `attention_mask`, `labels` dengan `-100` pada non-assistant.
- Memeriksa truncation & padding; statistik panjang token per split.
- Decode beberapa sampel: tampilkan token yang `-100` (prompt) vs dihitung loss (assistant).
- Verifikasi: `labels[system/user] == -100`, `labels[assistant] != -100`, `len(input_ids) <= max_seq_length`, tidak ada NaN/error data collator.
- Cetak ringkasan statistik (min/max/mean panjang token, jumlah ter-truncasi).

### Artefak output: `outputs/`

| File | Folder | Keterangan |
|---|---|---|
| `outputs/laporan_tokenization_s04.md` | `outputs/` | Laporan ringkasan pipeline tokenization (Markdown) |
| `outputs/laporan_tokenization_s04.json` | `outputs/` | Statistik aktual: panjang token, rasio truncation, verifikasi label masking |

Tidak ada artefak di `data/raw/`, `data/interim/`, atau `data/processed/` (tidak mengubah file dataset).

## 4. Langkah Implementasi (Kecil, Berurutan, Dapat Diperiksa)

**Langkah 1 — Verifikasi dependensi & baca konfigurasi S03/S02**
- Cek keberadaan `data/processed/*.jsonl`, `outputs/konfigurasi_training.json`, `outputs/rancangan_metode_fine_tuning.json`.
- Baca `max_seq_length=2048`, `r=16`, `alpha=32`, `dropout=0.05` dari S03.
- Output: konfirmasi semua dependensi tersedia.

**Langkah 2 — Muat dataset & konversi flat ke messages Qwen2.5**
- Muat 3 split JSONL.
- Bangun `messages = [system, user(question), assistant(answer)]` per baris.
- System prompt dari Lampiran A notebook (`SYSTEM_PROMPT`).
- Output: jumlah baris per split, contoh 1 baris dalam format messages.

**Langkah 3 — Terapkan chat template Qwen2.5 + tokenisasi**
- Gunakan tokenizer Qwen2.5-3B-Instruct (dari S02/S04 baseline, atau load config saja tanpa model bobot jika perlu — tokenizer bisa dimuat tanpa model 3B penuh).
- Terapkan `apply_chat_template` dengan `tokenize=True`, `add_generation_prompt=False`.
- Hasilkan `input_ids`, `attention_mask`.
- Output: contoh `input_ids` + `attention_mask` untuk 1 sampel.

**Langkah 4 — Label masking: train_on_responses_only / -100**
- Salin `input_ids` ke `labels`.
- Set `labels[i] = -100` untuk semua token yang bukan bagian respons assistant (system + user + special tokens).
- Hanya token assistant yang tetap berisi token id (dihitung loss).
- Output: contoh `labels` dengan `-100` pada prompt, token id pada assistant.

**Langkah 5 — Periksa truncation & padding**
- Cek `len(input_ids) <= max_seq_length (2048)` untuk semua sampel.
- Hitung rasio sampel yang ter-truncasi (panjang asli > 2048).
- Periksa padding (jika diterapkan) tidak bermasalah.
- Output: statistik panjang token (min/max/mean per split), jumlah ter-truncasi.

**Langkah 6 — Uji beberapa sampel tanpa training penuh**
- Decode `input_ids` kembali ke teks untuk verifikasi visual.
- Tampilkan sampel: token `-100` (prompt, tidak loss) vs token assistant (dihitung loss).
- Verifikasi tidak ada error data collator, tidak ada NaN.
- Output: sampel ter-decode + verifikasi label masking.

**Langkah 7 — Simpan artefak & catat hasil aktual**
- Tulis `outputs/laporan_tokenization_s04.md` dan `.json`.
- Isi hasil aktual di notebook (tiada output palsu).
- Kosongkan output notebook sebelum commit.

## 5. Output Konkret pada Setiap Langkah

| Langkah | Output konkret |
|---|---|
| 1 | Konfirmasi dependensi tersedia (file JSONL + konfigurasi S02/S03 ada) |
| 2 | Jumlah baris train/val/test, contoh 1 baris format messages |
| 3 | Contoh `input_ids` + `attention_mask` 1 sampel |
| 4 | Contoh `labels` dengan `-100` pada prompt, token id pada assistant |
| 5 | Statistik panjang token per split, rasio truncation |
| 6 | Sampel ter-decode, verifikasi label masking, tidak ada error/NaN |
| 7 | `outputs/laporan_tokenization_s04.{md,json}` tersimpan |

**Artefak final:** `outputs/laporan_tokenization_s04.md` + `outputs/laporan_tokenization_s04.json` di folder `outputs/`.

## 6. Risiko, Asumsi, dan Perlu Dikonfirmasi

| Item | Detail |
|---|---|
| Flat schema vs messages | Dataset `data/processed/` pakai flat `question`/`answer`, **bukan** `messages`. S04 harus mengonversi pada saat pemuatan (tidak mengubah file asli). Perlu konfirmasi apakah konversi ini diizinkan atau harus menunggu Anggota 1 memperbaiki skema ke `messages`. |
| System prompt | Digunakan dari Lampiran A notebook (`SYSTEM_PROMPT`). Perlu dikonfirmasi versi system prompt yang final. |
| Torch CPU-only | Tidak bisa memuat model 3B atau training. Tokenisasi pada CPU saja. Verifikasi aktual (smoke test training) adalah M2-T04-S01 di cloud T4. |
| `pad_token` vs `eos_token` | Qwen2.5 mungkin tidak punya `pad_token` terpisah; perlu cek apakah `pad_token = eos_token` untuk menghindari pemotongan generasi jawaban. |
| Truncasi | Sampel dengan panjang > 2048 akan terpotong. Perlu catat jumlahnya sebagai keterbatasan. |
| Dataset kecil | Train=16, val=2, test=2. Statistik tidak representatif; catat sebagai keterbatasan (sudah dicatat DATASET_CARD §1.1). |
| human_reviewed=false | Semua 20 baris belum direview manusia (DATASET_CARD §1.3). Catat sebagai risiko kualitas training. |

## 7. Cara Pengujian / Validasi

1. **Label masking:** untuk setiap sampel, verifikasi `labels[position] == -100` pada semua token system/user/special, dan `labels[position] != -100` pada token assistant.
2. **Panjang sequence:** verifikasi `len(input_ids) <= max_seq_length (2048)` untuk semua sampel.
3. **Data collator:** jalankan data collator pada batch kecil, pastikan tidak ada error dan tidak ada NaN di `labels`.
4. **Decode:** decode `input_ids` kembali ke teks, pastikanstruktur `system` + `user` + `assistant` terpertahankan.
5. **Artefak tersimpan:** verifikasi `outputs/laporan_tokenization_s04.{md,json}` ada dan berisi statistik aktual.

## 8. Acceptance Criteria (dari GitHub Sub-issue M2-T03-S04 / TEAM_TASKS.md)

- Dataset dapat dimuat dari `data/processed/` tanpa error.
- Chat template Qwen2.5 diterapkan (`system` + `user` + `assistant`).
- Label masking benar: token prompt/system = `-100`, token assistant dihitung loss.
- Truncation dan padding diperiksa terhadap `max_seq_length=2048`.
- Beberapa sampel diuji tanpa training penuh, hasil ter-dokumentasi.
- Pipeline tokenization tervalidasi (artek `outputs/laporan_tokenization_s04.{md,json}` tersimpan).
- Konfigurasi training (S03) sudah direview dan disetujui (prasyarat S04).

## 9. Dampak terhadap Notebook Utama dan Pekerjaan Anggota Lain

- **Notebook:** 2 cell baru ditambahkan di Bagian 3 (sebelum TODO cell idx 83). Tidak menimpa cell anggota lain.
- **Anggota 1:** flat schema vs `messages` perlu dijawab — apakah dataset akan dikonversi ke `messages` di pipeline Anggota 1, atau S04 menangani konversi saat pemuatan.
- **Anggota 3:** belum terpengaruh (M3 bergantung pada M2-T05, setelah S04).
- **Anggota 4:** belum terpengaruh (evaluasi bergantung pada model hasil training, setelah M2-T05).
- Tidak ada file di luar scope yang diubah.

---

**Status:** Rencana siap untuk direview dan disetujui manusia. **Tidak ada file diubah pada tahap ini.** Tunggu persetujuan sebelum eksekusi.
