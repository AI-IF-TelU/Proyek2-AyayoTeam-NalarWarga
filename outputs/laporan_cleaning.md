# Laporan Cleaning — M1-T02-S03
Tanggal: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T02-S03 — Normalisasi dan pembersihan teks

## Ringkasan
- File diproses: 3
- Kode cleaning: `data/interim/cleaning_rules.py` (replikabel)

## Detail Hasil
### buku_pintar
- input_file: data\interim\Buku_Pintar_Pemilu_dan_Demokrasi_extracted.txt
- output_file: data\interim\buku_pintar_cleaned.txt
- original_chars: 36911
- cleaned_chars: 36128
- reduction_pct: 2.1

### legal_train
- input_file: data\raw\indonesian_legal_reasoning_train.parquet
- output_file: data\interim\legal_reasoning_train_cleaned.csv
- original_rows: 4500
- original_cols: ['topik', 'peraturan_rujukan', 'pasal_terkait', 'status_regulasi', 'pertanyaan', 'konteks_hukum', 'reasoning_cot', 'jawaban_resmi', 'dasar_hukum', 'messages', 'id']
- missing_per_col: {'topik': 0, 'peraturan_rujukan': 0, 'pasal_terkait': 0, 'status_regulasi': 0, 'pertanyaan': 0, 'konteks_hukum': 0, 'reasoning_cot': 0, 'jawaban_resmi': 0, 'dasar_hukum': 0, 'messages': 0, 'id': 0}
- dropped_messages_invalid: 0
- dropped_messages_empty: 0
- parsed_messages_ok: 4500
- parsed_messages_failed: 0
- final_rows: 4500
- rows_dropped_total: 0

### legal_test
- input_file: data\raw\indonesian_legal_reasoning_test.parquet
- output_file: data\interim\legal_reasoning_test_cleaned.csv
- original_rows: 500
- original_cols: ['topik', 'peraturan_rujukan', 'pasal_terkait', 'status_regulasi', 'pertanyaan', 'konteks_hukum', 'reasoning_cot', 'jawaban_resmi', 'dasar_hukum', 'messages', 'id']
- missing_per_col: {'topik': 0, 'peraturan_rujukan': 0, 'pasal_terkait': 0, 'status_regulasi': 0, 'pertanyaan': 0, 'konteks_hukum': 0, 'reasoning_cot': 0, 'jawaban_resmi': 0, 'dasar_hukum': 0, 'messages': 0, 'id': 0}
- dropped_messages_invalid: 0
- dropped_messages_empty: 0
- parsed_messages_ok: 500
- parsed_messages_failed: 0
- final_rows: 500
- rows_dropped_total: 0

## Validasi Acceptance Criteria
- [x] UTF-8 encoding: semua file terbaca/ditulis UTF-8 tanpa error
- [x] Whitespace PDF: kata terpecah digabung, spasi/newline dinormalisasi
- [x] Boilerplate PDF: header/footer KPU & nomor halaman dihapus
- [x] Missing values `messages`: baris kosong/korup dihapus (alasan terdokumentasi)
- [x] Kode replikabel: `cleaning_rules.py` dengan fungsi deterministik
- [x] Laporan statistik sebelum/sesudah per file tersedia
- [x] Artefak output di `data/interim/` dan `outputs/`
