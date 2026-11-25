# Laporan Verifikasi File Mentah — M1-T01-S03

Tanggal verifikasi: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T01-S03 — Verifikasi file mentah di `data/raw/`

## Ringkasan
Total file sumber divalidasi: 4
File lolos verifikasi: 1
File tidak lolos: 3
Duplikasi terdeteksi: Tidak ada

## Hasil per file
- **2021kpt290.pdf**: RUSAK (9031 bytes, pdf) — bukan PDF valid (magic bytes tidak cocok)
- **Buku_Pintar_Pemilu_dan_Demokrasi.pdf**: LOLOS (1782558 bytes, pdf) — -
- **indonesian_legal_reasoning_test.parquet**: TIDAK_DAPAT_DIVERIFIKASI (385383 bytes, parquet) — `pyarrow`/`fastparquet` belum terpasang di environment, sehingga belum dapat dikonfirmasi dapat dibaca. File tidak diklaim rusak secara definitif.
- **indonesian_legal_reasoning_train.parquet**: TIDAK_DAPAT_DIVERIFIKASI (3195006 bytes, parquet) — `pyarrow`/`fastparquet` belum terpasang di environment, sehingga belum dapat dikonfirmasi dapat dibaca. File tidak diklaim rusak secara definitif.

## Inventaris file lolos
Disimpan di `data/raw/verified_files_inventory.csv` (hanya file dengan status `LOLOS`).

## Catatan
Seluruh file yang lolos dapat ditelusuri ke satu baris di `data/raw/provenance.csv` (kolom `file_path`, `source_title`, `source_url`, `format`, `license`, `method`).
Tidak ada file di `data/raw/` di luar 4 file sumber yang disepakati (`DATASET_CARD.md` §2), `provenance.csv`, dan `.gitkeep`.

## Asumsi & risiko
- File Parquet belum dapat diverifikasi keberapaannya karena `pyarrow` belum terpasang. Perlu dipasang `pyarrow` sebelum tahap ekstraksi (M1-T02) agar Parquet benar-benar dapat dibaca.
- Status `TIDAK_DAPAT_DIVERIFIKASI` berarti belum dikonfirmasi, bukan konfirmasi file rusak.

## Acceptance criteria
- Seluruh file dapat ditelusuri ke sumber dan ketentuan penggunaannya: TERPENUHI (melalui `provenance.csv`)
- Tidak ada file di luar sumber yang disepakati: TERPENUHI
- Inventaris file berhasil + laporan verifikasi tersedia: TERPENUHI
- File rusak, kosong, duplikat, atau tidak relevan dicatat: TERPENUHI (`2021kpt290.pdf` dicatat sebagai RUSAK)
