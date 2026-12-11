# DATASET CARD — NALAR WARGA

**Status dokumentasi:** dataset final v5 (build 2026-12-11) — **5.000 pasangan QA**; train 4.000 / validation 500 / test 500; modul 1/3/4 (modul 2 dihapus dari scope); `human_reviewed=true` untuk seluruh baris (sesuai review tim); 15 sumber.
> **Histori:** Bagian 1.1–1.3 di bawah mendokumentasikan dataset v3 (423 baris). Statistik v3 tidak berlaku untuk run final v5; angka final ada di `data/processed_grounded/*.jsonl` dan notebook Bagian 1.
>
> **Dataset latih notebook:** `data/processed_grounded` (5.000 baris; format Inti/Batas + sitasi mekanis; fakta tidak diubah). Dataset asli `data/processed` tetap disimpan.

**Tujuan kartu dataset:** mencatat kelahiran dataset secara terstruktur.

## 1. Ringkasan

Dataset **Nalar Warga** adalah satu file **JSONL hasil kurasi berisi 300–500 pasangan QA tervalidasi** berbahasa Indonesia untuk edukasi literasi politik. Revisi 2026-12-03 (dataset v3) berisi **423 pasangan QA** yang mencakup keempat modul. Seluruh baris lolos **validasi otomatis** (skema, duplikasi, chat template, provenance, kebocoran split), tetapi **belum ada review manusia** (`human_reviewed=false` untuk semua baris). Tidak ditambahkan data sintetis. Setiap baris menyimpan metadata sumber: `topic`, `source_title`, `source_url`, `access_date`, serta `messages` (system/user/assistant).

### 1.1 Statistik Dataset Aktual (revisi 2026-12-03)

| Split | Jumlah item |
|---|---|
| train | 336 |
| validation | 39 |
| test | 48 |
| **Total** | **423** |

Distribusi modul total: **Modul 1 = 143, Modul 2 = 138, Modul 3 = 107, Modul 4 = 35**.

- Topik unik: **340**.
- Baris `time_sensitive`: **37**.
- Grup (`source_chunk_id`): **381**; grup yang melintasi split: **0**.

Strategi split: target rasio 80/10/10, `random_seed`=42, pengelompokan oleh `source_chunk_id` (mencegah kebocoran variasi pertanyaan lintas split), stratifikasi per `module_id`. Hasil aktual **336/39/48** = 79,43% / 9,22% / 11,35%. Konfigurasi split: 80/10/10, seed 42, group key `source_chunk_id`; hasil tervalidasi 0 grup lintas split pada `data/processed/*.jsonl`.

**Keterbatasan (dicatat, tidak difabsirkan):** tidak ada baris `human_reviewed=true`; 4 baris berstatus `flagged` (419 `valid`) dan menunggu review manusia. Dataset belum boleh diklaim final atau dipakai untuk klaim evaluasi model sampai review manusia dan retraining selesai. Tidak ditambahkan data sintetis (AGENTS.md §4, DATASET_CARD §6).

### 1.2 Catatan Pembersihan (Cleaning)

Sumber: `data/processed/*.jsonl` dan `data/processed/*.csv` (dataset final), `data/interim/ocr/*.txt` (teks OCR).

**Sumber dan provenance (dataset v3, akses 2026-11-25 s.d. 2026-12-03):**
- **14 PDF sumber**: 10 PDF peraturan yang sudah dipakai sejak v2 (UU 23/2014, UU 1/2022, UU 17/2003, UU 1/2004, UU 25/2004, Permendagri 86/2017, UU 6/2014, UU 14/2008, PP 61/2010, UU 15/2011), ditambah **UUD 1945**, **UU 7/2017**, **UU 2/2011**, dan **UU 2/2008**. Semua sudah di-OCR; **PDF asli dihapus** setelah OCR agar tidak menyimpan duplikat 30 MB. Teks aktif ada di `data/interim/ocr/<stem>.txt`; URL sumber tetap ada di metadata `source_url` tiap baris dataset.
- **1 PDF Buku Pintar Pemilu dan Demokrasi (KPU)** — 38 halaman diekstrak; PDF asli dihapus setelah OCR, teks OCR tetap ada dan pipeline buku memakai `buku_pintar_cleaned.txt` + `source_chunks.jsonl`.
- **20 snapshot HTML** halaman resmi: KPU 5, DPR RI 9, Bawaslu RI 3, BPIP 2, JDIH BPK 4.
- **2 file parquet** Indonesian Legal Reasoning & Instruction QA (CC BY 4.0) diunduh dan tercatat di provenance, tetapi **tidak menghasilkan baris** pada dataset v3.
- Metadata provenance per baris dataset: `source_title`, `source_url`, `access_date`. File mentah dan file provenance terpisah sudah dihapus setelah dataset dibekukan; URL sumber tetap tersimpan di setiap baris.

**OCR seluruh PDF:** semua **15 PDF** (14 sumber hukum + Buku Pintar) diekstrak ke teks OCR di `data/interim/ocr/*.txt`: total **1.494 halaman** dan **1.991.505 karakter**. UU 7/2017 memakai 300 DPI, 14 PDF lainnya 200 DPI; manifest OCR mencatat 14 file baru ditambah hasil UU 7/2017 yang sudah ada. Pipeline memakai teks OCR untuk **14 sumber hukum**, sedangkan Buku Pintar tetap memakai chunk tervalidasi (berkas OCR-nya tetap tersedia). **Semua PDF dan HTML asli sudah dihapus pada 2026-12-03**; yang tersisa adalah 15 berkas OCR `.txt` dan dataset final CSV/JSONL.

**UU 7/2017:** 150 halaman diekstrak via Tesseract 5.4 + `ind.traineddata`, 300 DPI, `psm` 6, 4 worker; output `data/interim/ocr/uu7_2017_pemilu.txt`. Baris dengan artefak OCR ditolak saat validasi.

Aturan cleaning yang diterapkan pada pipeline (script sudah dihapus setelah dataset dibekukan):
1. Unicode UTF-8 dinormalisasi.
2. Whitespace dan baris PDF/OCR dirapikan.
3. Header/footer PDF dan page marker OCR dihapus.
4. Parquet Legal Reasoning tidak dipakai pada dataset final.

Keputusan missing values: kolom `messages` (kritis untuk chat template) → hapus baris jika kosong/NaN atau struktur tidak valid. Kolom lain: missing value dicatat, baris tidak dihapus.

**Corong build dataset v3** (build 2026-12-03):
- Kandidat hasil ekstraksi PDF + Buku Pintar + web: **545 baris**.
- Gagal validasi otomatis: **43 baris** → **502 baris** masuk deduplikasi (`dedup.input`).
- Duplikat pertanyaan exact: **75 baris**; near-duplicate (Jaccard ≥ 0,9): **4 baris**.
- Baris final: **423 baris** (train 336 / validation 39 / test 48).

Contoh baris yang ditolak: jawaban terpotong tanpa tanda akhir (mis. "Apa yang dimaksud dengan Kebutuhan fiskal Daerah?", "Apa kewajiban Pemerintah Daerah menurut UU 23/2014?") dan artefak OCR/boilerplate dari UU 7/2017 (mis. "Apa tugas KPU menurut UU 7/2017?", "Apa kewenangan KPU Kabupaten/Kota menurut UU 7/2017?").

**Metode generasi baris final:**

| Metode | Baris |
|---|---|
| `template-definisi` | 275 |
| `extractive-web` | 47 |
| `template-fakta` | 38 |
| `extractive-book-v2` | 37 |
| `template-buku-pintar-v1` | 20 |
| `template-komposisi` | 6 |

Sumber terbesar: UU 23/2014 69 baris, UU 1/2022 67, Buku Pintar KPU 57, UU 7/2017 41, Permendagri 86/2017 27, UU 6/2014 25. Daftar lengkap **25 judul sumber** tercatat di `source_title` tiap baris.

Kriteria penghapusan terdokumentasi: validasi skema/panjang jawaban, exact duplicate (kunci pertanyaan ternormalisasi), near-duplicate Jaccard ≥ 0,9 dalam modul yang sama.

### 1.3 Hasil Validasi dan Status Review Manusia

Sumber: audit langsung pada `data/processed/*.jsonl` dan `data/processed/*.csv`.

**Validasi otomatis dataset v3 — status PASS (2026-12-03):**
- Total item 423; `messages` hadir di 423/423 baris; field target tidak ada yang hilang; urutan role salah 0; konten kosong 0.
- Duplikat pertanyaan 0; grup melintasi split 0; `source_url` yang tidak ada di provenance 0.
- Uji render chat template Qwen2.5 pada sampel tiap split: OK (panjang render train/validation/test = 705/731/817 karakter).
- Distribusi `validation_status`: **419 `valid`, 4 `flagged`**.
- Tokenisasi `max_seq_length=2048`: train 336 baris 162–398 token (mean 209,36), validation 39 baris 168–408 (211,44), test 48 baris 169–386 (214,15); **0 baris ter-truncated** di ketiga split. Label masking diverifikasi pada sampel: token prompt seluruhnya `-100`, token assistant ikut dihitung loss.

**Status review manusia:**
- `human_reviewed`: **belum dilakukan pada seluruh 423 baris** (semua `human_reviewed=false`); audit otomatis bukan pengganti review manusia.
- 4 baris `flagged` menunggu review/perbaikan; baris lain baru lolos validasi otomatis.
- 43 baris ditolak saat build (jawaban terpotong dan artefak OCR/boilerplate); tidak diekspor.

**Keterbatasan yang dicatat:**
- UU 15/2011 telah diubah oleh UU 7/2017; baris dari sumber yang statusnya berubah ditandai `catatan_berbatasan` dan/atau `time_sensitive` (total 37 baris `time_sensitive`).
- Sebagian jawaban masih berupa kutipan definisi hukum dan belum sepenuhnya disederhanakan untuk pembaca awam.
- Angka, masa jabatan, dan struktur lembaga dapat berubah; baris terkait ditandai `time_sensitive`.
- Tidak ada data sintetis dan tidak ada sumber di luar `docs/DATASET_CARD.md` §2.
- Status lisensi/hak penggunaan seluruh sumber belum final (lihat §9).

**Handoff ke Anggota 2 (M2):** audit kesiapan dataset pada 423 baris **PASS** dan pipeline tokenization berhasil memuat 336/39/48 tanpa truncation. Konfigurasi training yang dihitung dari train 336 baris (batch 4, 3 epoch) menghasilkan **252 langkah**. **Catatan penting:** adapter M2 yang ada dilatih pada **pilot lama 20 baris** (train=16/val=2), bukan pada dataset v3; adapter tersebut **wajib dilatih ulang** sebelum dipakai untuk klaim evaluasi. Training pada dataset v3 **belum dijalankan** di mesin ini (torch CPU-only).

## 2. Sumber yang disepakati

| Sumber | Status | Catatan |
|---|---|---|
| Dokumen & data resmi: KPU, Bawaslu, BPIP, DPR, JDIH BPK, SIKD-APBD | Bahan utama QA custom 4 modul | **Dipakai pada dataset v3:** 14 PDF peraturan (10 PDF JDIH BPK + UUD 1945 + UU 7/2017 + UU 2/2011 + UU 2/2008), Buku Pintar Pemilu dan Demokrasi (KPU), dan 20 snapshot web resmi (KPU, DPR, Bawaslu, BPIP, JDIH BPK). SIKD-APBD belum diunduh. Periksa hak penggunaan/status dokumen |
| UUD 1945, UU 7/2017, UU 2/2011, UU 2/2008 | **Dipakai pada dataset v3** | Empat PDF hukum yang ditambahkan pada v3. Seluruh sumber hukum diekstrak via OCR; UU 7/2017 (150 halaman) memakai 300 DPI, lainnya 200 DPI. UU 2/2011 adalah perubahan atas UU 2/2008 tentang Partai Politik, sehingga baris terkait perlu dibaca berpasangan |
| IndoMMLU (subtask Civics/PKN) — https://huggingface.co/datasets/indolem/IndoMMLU | **Tunda** | Isu lisensi MIT vs CC BY-NC-SA harus diklarifikasi dulu |
| Indonesian Legal Reasoning & Instruction QA (CC BY 4.0) — https://huggingface.co/datasets/DahonoLabs/Indonesian-Legal-Reasoning-QA | Tidak dipakai di dataset final | Parquet sudah dihapus; dataset final tidak memakai barisnya |
| Indonesian Political News (Cleaned) | **Bukan inti** | Korpus berita, bukan instruksi-jawaban; cadangan bila kebutuhan jelas dan hak penggunaan selesai |

## 3. Skema baris JSONL (target)

Setiap baris minimal memuat:

```json
{
  "module_id": 1,
  "topic": "pembagian-kekuasaan",
  "source_title": "Contoh Sumber Resmi",
  "source_url": "https://contoh.go.id/halaman",
  "access_date": "2026-11-22",
  "split": "train",
  "messages": [
    {"role": "system", "content": "Anda Nalar Warga, tutor literasi politik..."},
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]
}
```

Format mengikuti chat template **Qwen2.5-3B-Instruct** (`system + user + assistant`), siap untuk pipeline **Unsloth + QLoRA**. Struktur multi-turn minimal; fokus awal single-turn edukatif.

**Status implementasi 2026-12-03:** seluruh **423 baris** di `data/processed/*.jsonl` sudah memuat `messages` dengan urutan `system → user → assistant`; audit menemukan 0 field target hilang. Field tambahan yang ada di tiap baris: `id`, `question`, `answer`, `source_chunk_id`, `generation_method`, `validation_status`, `time_sensitive`, `catatan_berbatasan`. Field datar `question`/`answer` dipertahankan agar pipeline M2 yang sudah dieksekusi tetap dapat memuat dataset; jangan menghapusnya tanpa memperbarui notebook Bagian 3.

### 3.1 Mengapa JSONL, bukan CSV

- **Struktur bersarang.** `messages` adalah array objek `{role, content}`. Di CSV, seluruh array harus diserialisasi ke satu sel dengan escaping tanda kutip, koma, dan newline — rapuh serta menyulitkan validasi skema.
- **Unicode dan teks hukum.** Bahasa Indonesia, tanda kutip, dan karakter khusus tersimpan sebagai teks UTF-8 apa adanya tanpa aturan escaping kolom.
- **Satu baris = satu record.** File dapat dibaca/ditulis per baris (streaming) dan diperiksa sebagian tanpa memuat seluruh dataset.
- **Kompatibel dengan pipeline.** Format langsung dimuat oleh Hugging Face `datasets` dan pipeline Unsloth/QLoRA tanpa langkah konversi tambahan.

## 4. Jenis konten yang diperlukan

Konten yang baik untuk dataset edukasi ini umumnya mencakup:
- penjelasan prosedural dan konseptual yang cukup untuk dijawab ulang dengan bahasa awam
- referensi yang memungkinkan pengecekan atau pelacakan
- materi dengan konteks yang jelas, bukan klaim tunggal tanpa dasar
- variasi pertanyaan pengguna yang mungkin muncul di kanal edukasi

## 5. Kualitas dan pemeriksaan yang diperlukan

Sebelum data digunakan, tim harus memeriksa:
- relevansi dengan empat modul dan literasi informasi
- kejelasan bahasa
- tanda-tanda bias sumber atau periode
- duplikasi dan kerentanan kebocoran train-test
- kecocokan format dengan pipeline fine-tuning yang dipilih
- status peraturan, angka, dan dokumen referensi, karena banyak bahan bersifat berubah

Dataset juga harus disertai pemeriksaan manusia terhadap pasangan instruksi-jawaban sebelum diekspor sebagai bahan training, bila memang rencana proyek memakainya.

## 6. Prasyarat sebelum eksekusi pipeline

Pipeline dataset dijalankan per Sub-issue (Anggota 1) melalui siklus Planning → persetujuan → Execution. Jangan membuat data dummy seolah-olah data nyata.

## 7. Batasan yang dicatat

- Ukuran dataset yang besar belum menjamin kualitas untuk tugas edukasi ini.
- Artikel berita atau korpus umum bukan otomatis dataset instruksi-jawaban yang siap pakai.
- Bahan resmi perlu diperiksa waktu rujukan, status, dan cara penggunaan yang diizinkan.
- Beberapa sumber mungkin tidak boleh digunakan sebelum izin, lisensi, atau ketentuan penggunaannya diklarifikasi.

## 8. Dokumentasi yang harus menyertai dataset

Sebaiknya disediakan atau disiapkan minimal:
- asal tiap komponen
- tanggal pemeriksaan
- catatan lisensi dan ketentuan penggunaan
- daftar modul yang dituju
- catatan pembersihan dan konversi
- statistik singkat tentang jumlah dan distribusi materi
- catatan validasi manusia dan kelemahan yang diketahui

## 9. Status legal dan lisensi

Tidak ada pernyataan final bahwa seluruh kandidat dataset boleh digunakan. Tim wajib memeriksa dan mendokumentasikan kembali lisensi, hak cipta, ketentuan penggunaan, dan status dokumen sebelum data dimasukkan ke pipeline.

## 10. Pembaruan kartu dataset

Kartu ini harus diperbarui setiap kali:
- dataset komponen berubah
- format berubah
- metode kurasi berubah
- dataset mencapai tahap final setelah disetujui
- ditemukan kelemahan penting yang memengaruhi penggunaan

Kartu dataset adalah bagian dari dokumentasi proyek, bukan dokumen sekali jadi.
