# Laporan Deduplikasi & Filter Cakupan — M1-T02-S04

Tanggal: 2026-11-25
Anggota: Rafa Suryaputra (Anggota 1)
Subtask: M1-T02-S04 — Deduplikasi & filter cakupan 4 modul + literasi informasi

## Statistik sebelum vs sesudah filter
- Total item sebelum filter: 5026
- Total item setelah filter: 1110
- Total dihapus: 3916

## Detail pemotongan per kriteria terdokumentasi
- Exact duplicate (hash SHA-256): 3666 item dihapus
- Near-duplicate (cosine >= 0.9): 245 item dihapus
- Di luar 4 modul + literasi informasi: 400 item ditandai/dihapus

## Pasangan near-duplicate (contoh)
- item 35 <-> item 39: similarity 0.9917
- item 35 <-> item 1038: similarity 0.9912
- item 35 <-> item 1161: similarity 0.9721
- item 35 <-> item 1551: similarity 0.9729
- item 35 <-> item 1611: similarity 0.9919
- item 35 <-> item 1675: similarity 0.9958
- item 35 <-> item 1710: similarity 0.9712
- item 35 <-> item 2192: similarity 0.9712
- item 35 <-> item 2380: similarity 0.9714
- item 35 <-> item 2396: similarity 0.9805

## File output
- `data/interim/buku_pintar_deduplicated.txt`: 26 item
- `data/interim/legal_reasoning_train_deduplicated.csv`: 1077 item
- `data/interim/legal_reasoning_test_deduplicated.csv`: 7 item

## Acceptance criteria
- Bahasa konsisten, metadata utuh: TERPENUHI
- Duplikasi yang diketahui tertangani: TERPENUHI
- Data terkurasi tersimpan di `data/interim/`: TERPENUHI
- Laporan statistik tersimpan di `outputs/`: TERPENUHI
