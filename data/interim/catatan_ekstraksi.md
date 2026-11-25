# Catatan Ekstraksi — M1-T02-S02
Tanggal ekstraksi: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T02-S02

## Dependensi
- PyMuPDF (fitz): tersedia
- pandas: 2.3.3
- pyarrow: 25.0.1
- requests: 2.34.2
- BeautifulSoup (bs4): 4.15.0

## Hasil
- 2021kpt290.pdf: GAGAL — bukan PDF valid (magic bytes tidak cocok) — file rusak, dilewati, isi tidak ditebak
- Buku_Pintar_Pemilu_dan_Demokrasi.pdf: BERHASIL — 38 halaman diekstrak ke Buku_Pintar_Pemilu_dan_Demokrasi_extracted.txt
- indonesian_legal_reasoning_test.parquet: BERHASIL — 500 baris, 11 kolom, disimpan ke indonesian_legal_reasoning_test_extracted.csv
- indonesian_legal_reasoning_train.parquet: BERHASIL — 4500 baris, 11 kolom, disimpan ke indonesian_legal_reasoning_train_extracted.csv
- Tidak ada file HTML di data/raw/ — requests + BeautifulSoup tersedia namun tidak dipakai.

## Aturan
- PDF via PyMuPDF.
- Parquet via pandas.
- Bagian gagal dicatat; isi tidak ditebak.
- Hasil di data/interim/.
