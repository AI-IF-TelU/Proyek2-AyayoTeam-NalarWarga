# Catatan Cleaning — M1-T02-S03
Tanggal: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T02-S03 — Normalisasi dan pembersihan teks

## Aturan Cleaning (tersimpan di `cleaning_rules.py`)
1. `normalize_utf8`: encode/decode UTF-8 dengan error replacement.
2. `fix_broken_whitespace`: gabung kata terpecah per karakter (heuristik ≥3 huruf berurutan), normalisasi spasi/newline.
3. `remove_pdf_boilerplate`: hapus header/footer KPU (jdih.kpu.go.id, lawang pinter, KPU Kota Bogor, nomor halaman).
4. `clean_legal_reasoning_from_parquet`: baca parquet langsung, normalisasi UTF-8 (kecuali messages), validasi `messages` (numpy array of dicts), serialisasi ke JSON untuk CSV.

## Keputusan Missing Values
- Kolom `messages` (kritis untuk chat template): **hapus baris** jika kosong/NaN atau struktur tidak valid.
- Alasan: `messages` wajib valid format `system/user/assistant` untuk fine-tuning; tidak bisa di-default-kan.
- Kolom lain: missing value dicatat tapi baris tidak dihapus.

## Catatan Teknis
- File Legal Reasoning dibaca dari **Parquet asli** (bukan CSV) karena kolom `messages` berisi numpy array of dicts yang tidak bisa dibaca kembali dari CSV dengan andal.
- Hasil cleaning disimpan sebagai CSV dengan kolom `messages` serialisasi JSON.

## Hasil per File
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

