# Laporan Keputusan Strategi Split Dataset — M1-T04-S01

**Tanggal:** 2026-11-25  
**Anggota:** Rafa Suryaputra (Anggota 1 — Data Engineer & Preparation Specialist)  
**Subtask:** M1-T04-S01 — Tentukan strategi split bersama Anggota 2 & 4

---

## 1. Ringkasan Eksekutif

Subtask ini menetapkan konfigurasi pembagian dataset (train/validation/test) yang disetujui bersama Anggota 2 (Dzaki Alwan Firjatullah — ML/Fine-Tuning Engineer) dan Anggota 4 (Muhammad Raihan Fahrifi — Technical Writer & QA Engineer) sebelum eksekusi split aktual (M1-T04-S02).

**Keputusan utama:**
- **Rasio:** 80% Train / 10% Validation / 10% Test
- **Random seed:** 42 (tetap untuk replikabilitas)
- **Group key (anti-leakage):** `source_chunk_id`
- **Metode:** Manual group-based split (dataset terlalu kecil untuk StratifiedGroupKFold)

---

## 2. Analisis Dataset Validasi

**File sumber:** `data/interim/qa_pairs_validated.jsonl` (20 baris, hasil M1-T03-S04)

| Metrik | Nilai |
|--------|-------|
| Total QA pairs | 20 |
| Unique `source_chunk_id` (grup anti-kebocoran) | 12 grup |
| Modul 1 (Dasar Politik & Pemerintahan) | 7 items, 5 grup |
| Modul 3 (Pemilu & Literasi Pemilih) | 13 items, 7 grup |
| Modul 2 (Kebijakan & Anggaran) | 0 items |
| Modul 4 (Partisipasi & Pengawasan) | 0 items |

**Distribusi per grup (source_chunk_id):**

| Grup | Topic | Modul | Jumlah Item |
|------|-------|-------|-------------|
| bukupintar-001 | kewenangan-kpu | 3 | 2 |
| bukupintar-002 | rumah-pintar-pemilu | 3 | 2 |
| bukupintar-004 | penyelenggara-pemilu | 3 | 1 |
| bukupintar-006 | kedaulatan-rakyat | 1 | 1 |
| bukupintar-007 | definisi-demokrasi | 1 | 2 |
| bukupintar-008 | sejarah-demokrasi-indonesia | 1 | 2 |
| bukupintar-010 | demokrasi-pancasila | 1 | 2 |
| bukupintar-012 | hubungan-pemilu-demokrasi | 3 | 1 |
| bukupintar-014 | definisi-pemilu | 3 | 2 |
| bukupintar-016 | asas-pemilu | 3 | 3 |
| bukupintar-018 | kewenangan-bawaslu | 3 | 1 |
| bukupintar-020 | syarat-pemilih | 3 | 1 |

---

## 3. Alasan Pemilihan Parameter

### 3.1 Rasio 80/10/10
Standar praktik machine learning. Dengan 20 item total dan 12 grup, pembagian berbasis grup menghasilkan perkiraan:
- Train: ~16 items (~9-10 grup)
- Validation: ~2 items (~1-2 grup)
- Test: ~2 items (~1-2 grup)

### 3.2 Random Seed = 42
Seed tetap memastikan replikabilitas penuh. Setiap kali split dijalankan dengan konfigurasi yang sama, hasilnya identik.

### 3.3 Group Key = `source_chunk_id`
Mencegah **data leakage** (kebocoran train-test) sesuai `docs/PROJECT_CONTEXT.md` §7 tahap 8: *"Pisahkan data train, validation, dan test. Jangan menempatkan variasi dari pertanyaan yang sama pada train dan test."*

Semua QA yang berasal dari chunk sumber yang sama (`source_chunk_id`) dipastikan berada di **satu split yang sama**. Ini mencegah model "menghafal" variasi pertanyaan yang serupa di train lalu dievaluasi di test.

### 3.4 Metode: Manual Group Split
Dataset hanya memiliki 12 grup — terlalu kecil untuk `StratifiedGroupKFold` (sklearn). Oleh karena itu, assign grup ke split dilakukan **manual proporsional** dengan shuffle terlebih dahulu (seed=42).

### 3.5 Stratifikasi Best-Effort
Usahakan representasi `module_id` dan `topic` di setiap split, namun karena jumlah grup kecil dan tidak seimbang (Modul 2&4 = 0), stratifikasi sempurna tidak mungkin. Fallback: assign manual dengan prioritas representasi modul.

---

## 4. Keterbatasan Dikenal (Known Limitations)

1. **Target 300–500 QA belum tercapai** — hanya 20 baris dari Modul 1 & 3
2. **Modul 2 (Kebijakan & Anggaran) dan Modul 4 (Partisipasi & Pengawasan) kosong** — model tidak akan belajar materi ini
3. **Split sangat kecil** — Validation=2, Test=2 item; tidak representatif statistik untuk evaluasi model
4. **Stratifikasi best-effort only** — manual group assignment digunakan

> **Keputusan Tim:** Anggota 2 & 4 menyetujui lanjut split data saat ini untuk *unblock* pipeline fine-tuning (Anggota 2), dengan catatan keterbatasan di `DATASET_CARD.md` (M1-T04-S04).

---

## 5. Persetujuan Tim

| Anggota | Peran | Status | Tanggal |
|---------|-------|--------|---------|
| Rafa Suryaputra | Anggota 1 — Data Engineer | ✅ Disetujui | 2026-11-25 |
| Dzaki Alwan Firjatullah | Anggota 2 — ML/Fine-Tuning Engineer | ✅ Disetujui | 2026-11-25 |
| Muhammad Raihan Fahrifi | Anggota 4 — Technical Writer & QA Engineer | ✅ Disetujui | 2026-11-25 |

---

## 6. Artefak Output

1. **`data/interim/split_config.json`** — Konfigurasi split replikabel untuk M1-T04-S02
2. **`outputs/split_strategy_decision.md`** — Laporan ini
3. **Notebook `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`** — Terupdate dengan Markdown penjelasan + Code Cell + Hasil Aktual M1-T04-S01

---

## 7. Langkah Berikutnya (M1-T04-S02)

Jalankan group split manual berdasarkan `split_config.json`:
- Input: `data/interim/qa_pairs_validated.jsonl`
- Output: `data/processed/train.jsonl`, `validation.jsonl`, `test.jsonl`
- Validasi: duplikasi lintas split, distribusi topik & modul per split