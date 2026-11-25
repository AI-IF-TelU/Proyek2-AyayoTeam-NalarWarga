# Laporan Validasi Metadata — M1-T03-S03

Tanggal validasi: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T03-S03 — Tambah metadata, tandai data berbatasan, validasi konsistensi field

## Ringkasan
Total baris QA: 20
Baris dengan error validasi: 0
Baris time-sensitive (berbatasan waktu): 9

## Distribusi module_id
  module_id=1: 7 baris
  module_id=3: 13 baris

## Distribusi topic
  asas-pemilu: 3
  kewenangan-kpu: 2
  rumah-pintar-pemilu: 2
  definisi-demokrasi: 2
  sejarah-demokrasi-indonesia: 2
  demokrasi-pancasila: 2
  definisi-pemilu: 2
  penyelenggara-pemilu: 1
  kedaulatan-rakyat: 1
  hubungan-pemilu-demokrasi: 1
  kewenangan-bawaslu: 1
  syarat-pemilih: 1

## Error Validasi per Baris
  Tidak ada error validasi.

## Detail Baris Time-Sensitive
  - [3/kewenangan-kpu] Apa tugas KPU?... — Berpotensi berubah: orang, tahun, masa keanggotaan, anggota. Verifikasi ulang sebelum digunakan.
  - [3/kewenangan-kpu] Apa perbedaan KPU Pusat, Provinsi, dan Kabupaten/Kota?... — Berpotensi berubah: anggota. Verifikasi ulang sebelum digunakan.
  - [3/penyelenggara-pemilu] Siapa penyelenggara Pemilu di Indonesia?... — Berpotensi berubah: satuan. Verifikasi ulang sebelum digunakan.
  - [1/demokrasi-pancasila] Apa itu Demokrasi Pancasila?... — Berpotensi berubah: satuan. Verifikasi ulang sebelum digunakan.
  - [1/demokrasi-pancasila] Apa azas utama Demokrasi Pancasila?... — Berpotensi berubah: orang. Verifikasi ulang sebelum digunakan.
  - [3/definisi-pemilu] Apa definisi Pemilu menurut UU 7/2017?... — Berpotensi berubah: uu , anggota. Verifikasi ulang sebelum digunakan.
  - [3/asas-pemilu] Apa asas Luber dan Jurdil dalam Pemilu?... — Berpotensi berubah: uu . Verifikasi ulang sebelum digunakan.
  - [3/kewenangan-bawaslu] Apa tugas BAWASLU?... — Berpotensi berubah: orang. Verifikasi ulang sebelum digunakan.
  - [3/syarat-pemilih] Siapa yang berhak menjadi pemilih?... — Berpotensi berubah: tahun, anggota. Verifikasi ulang sebelum digunakan.

## Provenance Traceability
Semua source_url terdaftar di provenance.csv: YA

## Acceptance Criteria
- Setiap baris memiliki module_id (1–4 atau cross): TERPENUHI
- Setiap baris memiliki topic slug valid: TERPENUHI
- Setiap baris memiliki access_date format YYYY-MM-DD: TERPENUHI
- Setiap baris memiliki source_title dan source_url: TERPENUHI
- Setiap source_url terpetakan ke provenance.csv: TERPENUHI
- Data berbatasan waktu ditandai (time_sensitive + catatan): TERPENUHI
- File tersimpan di data/interim/qa_pairs_enriched.jsonl: TERPENUHI
- Laporan tersimpan di outputs/laporan_validasi_metadata.md: TERPENUHI
