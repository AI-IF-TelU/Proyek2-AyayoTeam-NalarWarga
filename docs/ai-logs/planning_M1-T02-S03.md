# Rencana Implementasi: M1-T02-S03 — Normalisasi dan Pembersihan Teks

**Subtask:** M1-T02-S03  
**Anggota:** Rafa Suryaputra (Anggota 1)  
**Bagian Notebook:** Bagian 1 — Persiapan Dataset  
**Tanggal Perencanaan:** 2026-11-25

---

## 1. Pemahaman Tujuan dan Batas Scope

### Tujuan Subtask (sesuai `docs/TEAM_TASKS.md` baris 89)
> Normalisasi: UTF-8, rapikan whitespace, perbaiki format teks rusak. Tangani nilai kosong berdasar aturan terdokumentasi (hapus vs default — pilih satu, catat alasan). Hapus boilerplate/noise hanya jika jelas (header/footer PDF, navigasi HTML). Simpan aturan cleaning sebagai kode agar replikabel.

### Batas Scope
- **Input:** File di `data/interim/` hasil ekstraksi M1-T02-S02:
  - `Buku_Pintar_Pemilu_dan_Demokrasi_extracted.txt` (teks PDF 38 halaman, ~38 KB) — whitespace rusak, header/footer KPU, nomor halaman
  - `indonesian_legal_reasoning_train_extracted.csv` (4500 baris, 11 kolom) — sudah terstruktur, memiliki kolom `messages` format chat
  - `indonesian_legal_reasoning_test_extracted.csv` (500 baris, 11 kolom) — sama
- **Output:** Data bersih di `data/interim/` (atau `data/processed/` jika sudah siap transformasi) + kode cleaning yang replikabel
- **Tidak termasuk:** Deduplikasi (S04), Validasi kualitas lanjutan (S05), Transformasi ke QA (M1-T03)

### Masalah yang Ditemukan dari Data Saat Ini
1. **PDF (`Buku_Pintar_...`):** Teks terpecah per kata/karakter (mis. "Pemilu" → "Pe mi lu", "demokrasi" → "de mo kra si"), header/footer berulang ("jdih.kpu.go.id", "lawang pinter", nomor halaman), whitespace berlebih, newline tidak konsisten.
2. **CSV Legal Reasoning:** Sudah relatif bersih, format `messages` sudah chat-ready, tapi perlu cek nilai kosong, encoding, dan konsistensi bahasa.

---

## 2. Prasyarat dan Status Dependensi

| Dependensi | Status | Bukti |
|------------|--------|-------|
| M1-T01 selesai (data/raw/ + provenance.csv) | ✅ Selesai | Notebook menunjukkan S01–S04 complete; `data/raw/provenance.csv` berisi 4 baris data |
| M1-T02-S01 inspeksi struktur | ✅ Selesai | `outputs/laporan_inspeksi_awal.md` + `data/interim/inventaris_struktur_raw.csv` |
| M1-T02-S02 ekstraksi teks | ✅ Selesai | 3 file output di `data/interim/` + `outputs/laporan_ekstraksi.md` |
| Library `pandas`, `PyMuPDF`, `pyarrow` terpasang | ✅ Selesai | Digunakan di S01–S02 |

**Kesimpulan:** Semua prasyarat terpenuhi. Bisa lanjut ke eksekusi.

---

## 3. File/Notebook yang Akan Dibuat/Diubah

### A. Notebook Utama: `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`
**Bagian yang dimodifikasi:** Section **M1-T02-S03 — Normalisasi + cleaning** (setelah cell M1-T02-S02 hasil aktual)

**Komponen yang ditambahkan:**
1. **Markdown penjelasan** (tujuan, alasan, konsep, langkah, prasyarat, expected output)
2. **Code Cell implementasi** cleaning pipeline
3. **Markdown hasil aktual** (ringkasan, interpretasi, validasi, TODO/risiko)

### B. Artefak Output (sesuai kolom Output Subtask di `TEAM_TASKS.md`)
| File | Lokasi | Deskripsi |
|------|--------|-----------|
| `cleaning_rules.py` | `data/interim/` | Modul Python berisi seluruh aturan cleaning (fungsi-fungsi replikabel) |
| `buku_pintar_cleaned.txt` | `data/interim/` | Teks PDF hasil cleaning (UTF-8, whitespace rapi, tanpa header/footer/noise) |
| `legal_reasoning_train_cleaned.csv` | `data/interim/` | CSV train hasil cleaning (handle missing values, validasi encoding) |
| `legal_reasoning_test_cleaned.csv` | `data/interim/` | CSV test hasil cleaning |
| `catatan_cleaning.md` | `data/interim/` | Catatan detail per file: apa yang dibersihkan, berapa baris terhapus/diubah |
| `laporan_cleaning.md` | `outputs/` | Laporan formal dengan acceptance criteria |

---

## 4. Langkah Implementasi Kecil, Berurutan, Dapat Diperiksa

### Step 1: Persiapan & Analisis Data Mentah (Interim)
- Baca 3 file interim, catat: encoding, jumlah baris/karakter, sampel nilai kosong, pola noise.
- Identifikasi pola spesifik noise PDF: header "jdih.kpu.go.id", "lawang pinter", footer nomor halaman, teks terpecah per karakter.

### Step 2: Buat Modul `cleaning_rules.py` (Kode Replikabel)
Fungsi-fungsi inti:
```python
def normalize_utf8(text: str) -> str
def fix_broken_whitespace(text: str) -> str          # gabung kata terpecah PDF
def remove_pdf_boilerplate(text: str) -> str         # header/footer KPU, nomor halaman
def clean_csv_dataframe(df: pd.DataFrame) -> pd.DataFrame  # handle missing, validasi kolom
def apply_cleaning_pipeline(text: str, source_type: str) -> str  # orchestrator
```

### Step 3: Cleaning PDF (`Buku_Pintar_...`)
- Terapkan `normalize_utf8` → `fix_broken_whitespace` → `remove_pdf_boilerplate`
- Simpan ke `buku_pintar_cleaned.txt`
- Catat statistik: karakter sebelum/sesudah, baris dihapus, pola yang dikenali.

### Step 4: Cleaning CSV Legal Reasoning (train + test)
- Load CSV, cek `df.isna().sum()` per kolom
- **Keputusan missing values:** Hapus baris yang memiliki `messages` kosong/korup (karena `messages` adalah kolom kritis untuk fine-tuning). Alasan: `messages` tidak bisa di-default-kan karena format chat template wajib valid; baris tanpa `messages` tidak berguna untuk training.
- Validasi kolom `messages`: parse JSON/ast, pastikan struktur `system/user/assistant` valid.
- Simpan ke `_cleaned.csv`.

### Step 5: Dokumentasi & Validasi
- Tulis `catatan_cleaning.md` di `data/interim/`
- Tulis `laporan_cleaning.md` di `outputs/` dengan acceptance criteria
- Update notebook dengan Markdown + Code Cell + Hasil Aktual

---

## 5. Output Konkret per Langkah

| Langkah | Output Artefak | Lokasi |
|---------|----------------|--------|
| 1 | Analisis awal (dicetak di notebook) | Notebook cell output |
| 2 | `cleaning_rules.py` | `data/interim/cleaning_rules.py` |
| 3 | `buku_pintar_cleaned.txt` | `data/interim/buku_pintar_cleaned.txt` |
| 4 | `legal_reasoning_train_cleaned.csv`, `legal_reasoning_test_cleaned.csv` | `data/interim/` |
| 5 | `catatan_cleaning.md`, `laporan_cleaning.md` | `data/interim/`, `outputs/` |
| 6 | Notebook updated | `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` |

---

## 6. Risiko, Asumsi, dan Hal Perlu Dikonfirmasi

### Risiko
1. **PDF whitespace fixing tidak sempurna:** Teks PDF hasil PyMuPDF sering pecah per karakter. Heuristik `fix_broken_whitespace` bisa salah gabung kata (false positive/negative). *Mitigasi:* Batasi pada pola yang jelas (huruf tunggal dipisah spasi), simpan versi sebelum/sesudah untuk review manual.
2. **Legal Reasoning `messages` parsing:** Kolom `messages` berisi string representation of list of dicts. Parsing dengan `ast.literal_eval` bisa gagal jika ada escape karakter aneh. *Mitigasi:* Try/except, catat baris gagal, jangan hapus diam-diam.
3. **Over-cleaning:** Menghapus terlalu banyak bisa hilangkan konten relevan. *Mitigasi:* Hanya hapus boilerplate yang *jelas* (header/footer KPU, nomor halaman, navigasi HTML — tidak ada di data ini).

### Asumsi
- Encoding semua file sudah UTF-8 (PyMuPDF dan pandas default UTF-8).
- File `2021kpt290.pdf` rusak dilewati (tidak diekstrak, tidak dibersihkan) — sesuai catatan S02.
- Legal Reasoning dataset topiknya "Doktrin Hukum" — sebagian besar di luar 4 modul politik, tapi bisa ada potongan relevan (mis. kewenangan lembaga, hierarki peraturan). Filter relevansi dilakukan di S04, bukan di S03.

### Perlu Konfirmasi (sebelum eksekusi)
> **Tidak ada yang perlu dikonfirmasi ke manusia** — keputusan "hapus baris missing `messages`" sudah ditetapkan di atas dengan alasan terdokumentasi. Semua aturan cleaning sudah eksplisit di langkah 2.

---

## 7. Cara Pengujian/Validasi

### Validasi Otomatis (di Code Cell)
1. **Encoding:** `open(..., encoding='utf-8')` tidak error.
2. **Whitespace:** Tidak ada pola `r'\b\w\s\w\b'` (hurung spasi huruf) di `buku_pintar_cleaned.txt`.
3. **Boilerplate:** String "jdih.kpu.go.id", "lawang pinter" tidak ada di output bersih.
4. **CSV Missing:** `df_cleaned['messages'].isna().sum() == 0`.
5. **CSV Structure:** Setiap `messages` parseable ke list of dict dengan key `role` ∈ {system, user, assistant}.
6. **Row Count:** `len(df_cleaned) <= len(df_original)` (hanya hapus, tidak tambah).

### Validasi Manual (review output)
- Baca sampel 5 halaman `buku_pintar_cleaned.txt` — cek kebacaan, kelengkapan konten.
- Baca sampel 5 baris `legal_reasoning_train_cleaned.csv` kolom `messages` — cek format chat valid.

### Verifikasi Artefak Tersimpan di Folder Benar
```bash
# Check existence
ls -la data/interim/*cleaned*
ls -la data/interim/cleaning_rules.py
ls -la outputs/laporan_cleaning.md
```

---

## 8. Acceptance Criteria (Sama dengan GitHub Sub-issue)

> **Dari `docs/TEAM_TASKS.md` baris 89–96:**
> - **Output:** Data bersih + kode cleaning.
> - **Acceptance criteria:** Data lolos kriteria kualitas: bahasa konsisten, metadata utuh, duplikasi yang diketahui tertangani.
> - **Dependensi:** M1-T01 selesai.

**Kriteria Detail untuk S03:**
1. ✅ Semua file output ter-encoding UTF-8, terbuka tanpa error.
2. ✅ Whitespace PDF dirapihkan (tidak ada kata terpecah per karakter yang sistematis).
3. ✅ Boilerplate PDF (header/footer KPU, nomor halaman) dihapus.
4. ✅ Nilai kosong pada kolom kritis (`messages`) ditangani dengan aturan terdokumentasi (hapus baris, catat alasan).
5. ✅ Kode cleaning tersimpan di `cleaning_rules.py` dan dapat di-re-run secara independen.
6. ✅ Laporan `laporan_cleaning.md` mencatat statistik sebelum/sesudah per file.
7. ✅ Notebook Bagian 1 updated dengan Markdown + Code Cell + Hasil Aktual.

---

## 9. Dampak terhadap Notebook Utama dan Pekerjaan Anggota Lain

### Notebook Utama
- Menambah ~2 Markdown cells + 1 Code Cell (implementasi) + 1 Markdown cell (hasil aktual) di **Bagian 1 — Persiapan Dataset**.
- Tidak mengubah bagian Anggota 2, 3, 4.

### Anggota Lain
- **Anggota 2 (ML Engineer):** Dataset bersih di `data/interim/` menjadi input untuk M1-T03 (transformasi QA) yang nanti di-handoff ke Anggota 2 untuk fine-tuning. Kualitas cleaning memengaruhi kualitas QA pairs.
- **Anggota 4 (QA):** Laporan cleaning jadi referensi validasi dataset nanti.

### Integrasi Branch
- Commit message: `M1-T02-S03: Normalisasi & cleaning teks (UTF-8, whitespace, boilerplate, missing values)`
- Sebelum commit: `jupyter nbconvert --clear-output --inplace notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`
- Push ke branch bersama (`master`/`main`) setelah review minimal 1 anggota lain.

---

## 10. Catatan Penting

- **Jangan** menjalankan deduplikasi (S04) atau validasi kualitas lanjutan (S05) di subtask ini.
- **Jangan** mengubah file di `data/raw/` — hanya baca dari `data/interim/` dan tulis ke `data/interim/` (cleaned).
- **Jangan** membuat data sintetis/QA pairs di tahap ini.
- Semua aturan cleaning **harus** bersifat deterministik dan replikabel via `cleaning_rules.py`.

---

**Status Rencana:** Siap untuk review dan persetujuan manusia. Setelah disetujui, akan dieksekusi via Execution Prompt.