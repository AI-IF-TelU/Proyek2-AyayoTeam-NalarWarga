# Laporan Validasi Kualitas — M1-T02-S05

Tanggal validasi: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T02-S05 — Validasi kualitas data terkurasi di `data/interim/`

## 1. Ringkasan Eksekutif
- Total item data terkurasi yang divalidasi: 1110
- Item dengan Bahasa Indonesia konsisten: 1110
- Item dengan indikasi bahasa tidak konsisten: 0
- Jumlah baris provenance.csv: 4
- Baris provenance dengan metadata tidak lengkap: 0
- File interim yang tidak ada di provenance: 0
- Sumber dengan potensi status usang: 4

## 2. Konsistensi Bahasa Indonesia
Heuristik: hitung stopword Indonesia vs indikator bahasa asing per item.
- Konsisten: 1110 item
- Tidak konsisten: 0 item

## 3. Kelengkapan Metadata (provenance.csv)
Kolom wajib: file_path, source_title, source_url, access_date, format, license, method.
- Total baris: 4
- Lengkap semua kolom: 4
- Tidak lengkap: 0

## 4. Cross-check File Interim vs Provenance
- File mereferensi provenance: 3
- Tidak terdaftar di provenance: 0
- Baris provenance tanpa file interim terkait: 1
  - data/raw/2021kpt290.pdf

## 5. Status Keberlakuan Peraturan / Dokumen (Potensi Usang)
Identifikasi dokumen yang berpotensi usang berdasarkan tahun dalam judul/URL/tanggal akses.
- data/raw/2021kpt290.pdf (KPU - Keputusan/Ketetapan KPU (dokumen 2021kpt290))
  access_date=2026-11-25, tahun_ditemukan=[20]
  flag: tahun_terbaru_20_lebih_dari_5_tahun_yang_lalu, referensi_dari_2021_perlu_verifikasi_keberlakuan_terkini, lisensi_belum_diklarifikasi_final
- data/raw/Buku_Pintar_Pemilu_dan_Demokrasi.pdf (KPU - Buku Pintar Pemilu dan Demokrasi)
  access_date=2026-11-25, tahun_ditemukan=[20]
  flag: tahun_terbaru_20_lebih_dari_5_tahun_yang_lalu, lisensi_belum_diklarifikasi_final
- data/raw/indonesian_legal_reasoning_test.parquet (DahonoLabs - Indonesian Legal Reasoning & Instruction QA (test split))
  access_date=2026-11-25, tahun_ditemukan=[20]
  flag: tahun_terbaru_20_lebih_dari_5_tahun_yang_lalu
- data/raw/indonesian_legal_reasoning_train.parquet (DahonoLabs - Indonesian Legal Reasoning & Instruction QA (train split))
  access_date=2026-11-25, tahun_ditemukan=[20]
  flag: tahun_terbaru_20_lebih_dari_5_tahun_yang_lalu

Catatan: file 2021kpt290.pdf rusak (dicatat M1-T01-S03), tidak ada konten yang divalidasi dari sumber ini.

## 6. Sampel Acak untuk Pemeriksaan Manual
Seed acak: 42, maksimal 5 item per sumber.
- Total sampel: 15
- buku_pintar_deduplicated.txt | bp_page_0 | TIM PENYUSUN Pengarah : Samsudin, S.Hut., M.Si. (Ketua KPU) Dian Askhabul Yamin, S.P. (Anggota KPU) Dr. Bambang Wahyu (A...
- buku_pintar_deduplicated.txt | bp_page_20 | Apa Saja Yang ada di Lawang Pintar Pemilu Kota Bogor? Ruang Pameran Informasi Kepemiluan dan Demokrasi. Dengan mempertim...
- buku_pintar_deduplicated.txt | bp_page_23 | 2) Ruang Simulasi e-Voting Digunakan untuk memperkenalkan salah satu model pemilihan dengan pemberian suara secara elekt...
- buku_pintar_deduplicated.txt | bp_page_3 | PENDAHULUAN Di era milenial saat ini, kita dituntut untuk berpikir secara cepat dalam hal apapun tidak terlepas dalam ur...
- buku_pintar_deduplicated.txt | bp_page_8 | Pada masa ini, dilaksanakan enam kali Pemilu, dan yang menjadi pemenangnya adalah Golkar (mayoritas tunggal). Pada perio...
- legal_reasoning_test_deduplicated.csv | dahono-legal-4622 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_test_deduplicated.csv | dahono-legal-4769 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_test_deduplicated.csv | dahono-legal-4794 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_test_deduplicated.csv | dahono-legal-4820 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_test_deduplicated.csv | dahono-legal-4857 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_train_deduplicated.csv | dahono-legal-0230 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_train_deduplicated.csv | dahono-legal-0268 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_train_deduplicated.csv | dahono-legal-0383 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_train_deduplicated.csv | dahono-legal-0673 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...
- legal_reasoning_train_deduplicated.csv | dahono-legal-0773 | [{"role": "system", "content": "Anda adalah Dahono AI, asisten kecerdasan buatan berdaulat khusus hukum, kepatuhan, dan ...

## 7. Keterbatasan
- Deteksi Bahasa Indonesia menggunakan heuristik stopword vs indikator asing, bukan model bahasa; hasil perlu review manual.
- Klasifikasi scope pada S04 berbasis keyword; konten di luar 4 modul mungkin terlewat atau terlabel salah.
- File 2021kpt290.pdf rusak (tidak dapat diekstrak), sehingga tidak ada konten dari sumber ini yang divalidasi.
- Data Indonesian Legal Reasoning QA berfokus pada topik hukum/peraturan, bukan materi 4 modul secara langsung; potensi bias domain hukum.
- Dokumen KPU (Buku Pintar) merupakan representasi satu lembang; potensi bias institusional dari satu sumber resmi.
- Tanggal akses (2026-11-25) adalah tanggal unduhan, bukan tanggal publikasi dokumen asli; status keberlakuan peraturan perlu diverifikasi ke sumber primer.

## 8. Potensi Bias Sumber
- Bias sumber resmi (KPU): data cermin perspektif satu lembang pemilihan, perlu dikomposisi dengan sumber lain untuk keseimbangan.
- Bias domain hukum (Indonesian Legal Reasoning QA): dominan topik peraturan/undang-undang, mungkin tidak seimbang dengan materi partisipasi warga.
- Bias periode: beberapa dokumen berasal dari 2021, kebijakan/peraturan mungkin telah berubah sejak itu.
- Bias bahasa: seluruh data dalam Bahasa Indonesia, tidak mencakup variasi bahasa daerah atau bahasa asing.

## 9. Statistik per Sumber (lihat juga data/interim/validasi_kualitas_ringkasan.csv)
- buku_pintar_deduplicated.txt: total=26, konsisten=26, tidak_konsisten=0, pct=100.0%
- legal_reasoning_train_deduplicated.csv: total=1077, konsisten=1077, tidak_konsisten=0, pct=100.0%
- legal_reasoning_test_deduplicated.csv: total=7, konsisten=7, tidak_konsisten=0, pct=100.0%

## 10. Acceptance Criteria
- Bahasa konsisten, metadata utuh, duplikasi yang diketahui tertangani: TERPENUHI (dilihat dari laporan S04 dan validasi ini)
- Laporan validasi kualitas tersedia di `outputs/`: TERPENUHI
- Sampel acak untuk pemeriksaan manual dicatat: TERPENUHI
- Keterbatasan dan potensi bias sumber didokumentasikan: TERPENUHI
- Tidak ada file di luar sumber yang disepakati: TERPENUHI

## 11. TODO / Risiko Tersisa
- Heuristik bahasa perlu review manual pada sampel yang dipilih.
- Status keberlakuan peraturan harus diverifikasi langsung ke sumber primer (JDIH BPK / KPU) sebelum digunakan sebagai kebenaran faktual.
- Sampel acak belum diperiksa oleh pemeriksa manusia (tugas follow-up).
