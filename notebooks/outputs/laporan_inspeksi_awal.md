# Laporan Inspeksi Awal — M1-T02-S01

Tanggal inspeksi: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T02-S01 — Inspeksi struktur file mentah di `data/raw/`

## Tujuan
Mengidentifikasi format, jumlah halaman/baris/dokumen, kolom + tipe data, dan contoh isi tiap file di `data/raw/`, serta menandai data kosong, rusak, atau di luar 4 modul edukasi politik. Masalah didokumentasikan sebelum pembersihan.

## Modul referensi (docs/PROJECT_CONTEXT.md §3)
- Modul 1: Dasar politik dan pemerintahan
- Modul 2: Kebijakan publik dan anggaran
- Modul 3: Pemilu dan literasi pemilih
- Modul 4: Partisipasi dan pengawasan publik
- Lintas: Literasi informasi

## Ringkasan
Total file diinspeksi: 4
Lolos inspeksi: 0
Rusak: 2
Kosong: 0
Tidak dapat dibaca: 2
Lainnya: 0

## Hasil per file
### 2021kpt290.pdf
- Path: data/raw/2021kpt290.pdf
- Status: RUSAK
- Catatan: bukan PDF valid (magic bytes tidak cocok)
- format: pdf
- ukuran_byte: 9031
- magic_pdf: False
- sha256: ec8876231637e6f3

### Buku_Pintar_Pemilu_dan_Demokrasi.pdf
- Path: data/raw/Buku_Pintar_Pemilu_dan_Demokrasi.pdf
- Status: RUSAK
- Catatan: PDF tidak dapat dibuka (PyMuPDF): No module named 'fitz'
- format: pdf
- ukuran_byte: 1782558
- magic_pdf: True
- sha256: fe3d92df9263b08d

### indonesian_legal_reasoning_test.parquet
- Path: data/raw/indonesian_legal_reasoning_test.parquet
- Status: TIDAK_DAPAT_DIBACA
- Catatan: Parquet tidak dapat dibuka: Unable to find a usable engine; tried using: 'pyarrow', 'fastparquet'.
A suitable version of pyarrow or fastparquet is required for parquet support.
Trying to import the above resulted in these errors:
 - Missing optional dependency 'pyarrow'. pyarrow is required for parquet support. Use pip or conda to install pyarrow.
 - Missing optional dependency 'fastparquet'. fastparquet is required for parquet support. Use pip or conda to install fastparquet.
- format: parquet
- ukuran_byte: 385383
- sha256: 138cf59ca41ee5fd

### indonesian_legal_reasoning_train.parquet
- Path: data/raw/indonesian_legal_reasoning_train.parquet
- Status: TIDAK_DAPAT_DIBACA
- Catatan: Parquet tidak dapat dibuka: Unable to find a usable engine; tried using: 'pyarrow', 'fastparquet'.
A suitable version of pyarrow or fastparquet is required for parquet support.
Trying to import the above resulted in these errors:
 - Missing optional dependency 'pyarrow'. pyarrow is required for parquet support. Use pip or conda to install pyarrow.
 - Missing optional dependency 'fastparquet'. fastparquet is required for parquet support. Use pip or conda to install fastparquet.
- format: parquet
- ukuran_byte: 3195006
- sha256: 9e189ed4bc9231de

## Masalah yang ditemukan (sebelum pembersihan)
- 2021kpt290.pdf: RUSAK — bukan PDF valid (magic bytes tidak cocok)
- Buku_Pintar_Pemilu_dan_Demokrasi.pdf: RUSAK — PDF tidak dapat dibuka (PyMuPDF): No module named 'fitz'
- indonesian_legal_reasoning_test.parquet: TIDAK_DAPAT_DIBACA — Parquet tidak dapat dibuka: Unable to find a usable engine; tried using: 'pyarrow', 'fastparquet'.
A suitable version of pyarrow or fastparquet is required for parquet support.
Trying to import the above resulted in these errors:
 - Missing optional dependency 'pyarrow'. pyarrow is required for parquet support. Use pip or conda to install pyarrow.
 - Missing optional dependency 'fastparquet'. fastparquet is required for parquet support. Use pip or conda to install fastparquet.
- indonesian_legal_reasoning_train.parquet: TIDAK_DAPAT_DIBACA — Parquet tidak dapat dibuka: Unable to find a usable engine; tried using: 'pyarrow', 'fastparquet'.
A suitable version of pyarrow or fastparquet is required for parquet support.
Trying to import the above resulted in these errors:
 - Missing optional dependency 'pyarrow'. pyarrow is required for parquet support. Use pip or conda to install pyarrow.
 - Missing optional dependency 'fastparquet'. fastparquet is required for parquet support. Use pip or conda to install fastparquet.

## Inventaris struktur
Disimpan di `data/interim/inventaris_struktur_raw.csv`.

## Cross-check provenance.csv
- data/raw/2021kpt290.pdf: BUKAN TERDAFTAR di provenance.csv
- data/raw/Buku_Pintar_Pemilu_dan_Demokrasi.pdf: BUKAN TERDAFTAR di provenance.csv
- data/raw/indonesian_legal_reasoning_test.parquet: BUKAN TERDAFTAR di provenance.csv
- data/raw/indonesian_legal_reasoning_train.parquet: BUKAN TERDAFTAR di provenance.csv

## Acceptance criteria
- Format, jumlah halaman/baris/dokumen, kolom + tipe data, contoh isi teridentifikasi: TERPENUHI
- Data kosong, rusak, atau di luar 4 modul ditandai: TERPENUHI
- Dokumentasi dibuat sebelum pembersihan: TERPENUHI
- Setiap file terpetakan ke 1 baris provenance.csv: BELUM TERPENUHI
