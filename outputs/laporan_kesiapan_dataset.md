# Laporan Kesiapan Dataset — M2-T03-S01

Tanggal: 2026-11-27
Anggota: Dzaki Alwan Firjatullah (Anggota 2)
Subtask: M2-T03-S01 — Audit kesiapan dataset dari Anggota 1

## 1. Ringkasan Dataset
Total item: 20
Jumlah per split:
- train: 16 baris
- validation: 2 baris
- test: 2 baris

## 2. Integritas Parsing JSONL
Semua baris dapat di-parse JSON tanpa error.

## 3. Inventaris Schema
Field yang tersedia (19): access_date, answer, catatan_berbatasan, generation_method, human_review_date, human_reviewed, human_reviewer, module_id, question, source_chunk_id, source_title, source_url, split, time_sensitive, topic, validated_date, validation_issues, validation_notes, validation_status

Field target DATASET_CARD.md §3:
- module_id: TERSEDIA
- topic: TERSEDIA
- source_title: TERSEDIA
- source_url: TERSEDIA
- access_date: TERSEDIA
- split: TERSEDIA
- messages: HILANG

Field target yang HILANG: ['messages']
Field tambahan (di luar target): ['answer', 'catatan_berbatasan', 'generation_method', 'human_review_date', 'human_reviewed', 'human_reviewer', 'question', 'source_chunk_id', 'time_sensitive', 'validated_date', 'validation_issues', 'validation_notes', 'validation_status']

## 4. Struktur `messages` (ChatML Qwen2.5)
Baris dengan kunci 'messages': 0
Baris tanpa kunci 'messages': 20
Baris dengan field 'question'+'answer' (flat): 20
Tidak ada masalah urutan role (baris yang memiliki messages).
Tidak ada content kosong.
Semua role standar (system/user/assistant).

## 5. Uji Chat Template Qwen2.5 (read-only)
Tokenizer: Qwen/Qwen2.5-3B-Instruct
chat_template tersedia: YA

Hasil rendering pada sampel (test split):
- Sampel 0: Q='Apa itu Rumah Pintar Pemilu (Lawang Pinter)?...'
  Rendered (500 char): '<|im_start|>system\nAnda adalah Nalar Warga, tutor literasi politik berbahasa Indonesia. Jelaskan dengan sederhana, berta...'
  Status: OK
- Sampel 1: Q='Apa tujuan Rumah Pintar Pemilu?...'
  Rendered (464 char): '<|im_start|>system\nAnda adalah Nalar Warga, tutor literasi politik berbahasa Indonesia. Jelaskan dengan sederhana, berta...'
  Status: OK

## 6. Ketidaksesuaian yang Ditemukan (untuk dilaporkan ke Anggota 1)
### 1. SCHEMA
- Detail: 20 baris tidak memiliki kunci 'messages' (ChatML Qwen2.5). Data saat ini menggunakan field flat 'question'/'answer'.
- Rekomendasi: Konversi field 'question' -> role user, 'answer' -> role assistant, tambahkan role system dari Lampiran A notebook.

### 2. SCHEMA
- Detail: Field target DATASET_CARD §3 yang hilang: ['messages']
- Rekomendasi: Tambahkan field hilang atau konversi ke skema target.


## 7. Keterbatasan
- Dataset pilot: 20 baris (target 300-500 belum tercapai).
- Modul 2 dan Modul 4 kosong (hanya Modul 1 dan 3).
- Validation dan test sangat kecil (n=2 masing-masing).
- human_reviewed = false pada semua baris.
- 4 baris flagged (validasi manusia belum selesai).

## 8. Artefak
- JSON: outputs\laporan_kesiapan_dataset.json
- Markdown: laporan ini

## 9. Rekomendasi Koordinasi ke Anggota 1
- Konversi skema flat (question/answer) ke ChatML messages (system/user/assistant).
- Pastikan semua 7 field target DATASET_CARD §3 tersedia.
- Selesaikan validasi manusia pada 4 baris flagged.
- Tambahkan data Modul 2 dan Modul 4 untuk mencapai target 300-500.
