# Rencana Implementasi — Subtask M1-T04-S01
## Strategi Split Dataset (Rasio, Seed, Pengelompokan Anti-Kebocoran)

---

### 1. Pemahaman Tujuan dan Batas Scope Subtask

**Kode Subtask:** M1-T04-S01  
**Parent Task:** M1-T04 — Split, dokumentasi, dan handoff dataset  
**Anggota:** Rafa Suryaputra (Anggota 1 — Data Engineer & Preparation Specialist)  
**Bagian Notebook:** Bagian 1 — Persiapan Dataset (lanjutan)  

**Tujuan Subtask (sesuai `docs/TEAM_TASKS.md` baris 118):**
- Menetapkan strategi split **bersama Anggota 2 & 4**:
  - Rasio split (misal 80/10/10)
  - `random_seed` tetap untuk replikabilitas
  - Aturan pengelompokan (group split) agar parafrase/variasi dari pertanyaan yang sama **tidak tersebar lintas split** (mencegah kebocoran train-test sesuai `docs/PROJECT_CONTEXT.md` §7 tahap 8)
- Mendokumentasikan konfigurasi split yang disetujui **sebelum** menjalankan pembagian file final

**Batas Scope:**
- Hanya perencanaan dan persetujuan strategi split
- **Tidak** menjalankan split aktual (itu M1-T04-S02)
- **Tidak** membuat file di `data/processed/`
- **Tidak** memperbarui `DATASET_CARD.md` atau notebook bagian akhir (itu M1-T04-S04)

---

### 2. Prasyarat dan Status Dependensi

| Prasyarat | Status | Bukti |
|-----------|--------|-------|
| M1-T03 selesai (dataset QA tervalidasi) | ✅ TERPENUHI | `data/interim/qa_pairs_validated.jsonl` (20 baris) ada |
| `data/raw/provenance.csv` tersedia | ✅ TERPENUHI | Ada di `data/raw/` |
| Skema training disetujui Anggota 2 | ✅ TERPENUHI | M1-T03-S01 dicatat disetujui 2026-11-25 |
| Validasi isi QA (M1-T03-S04) selesai | ✅ TERPENUHI | Laporan `outputs/laporan_validasi_isi.md` ada |

**Catatan Kritis (Gap Acceptance Criteria M1-T03):**
- Target 300–500 QA **belum tercapai** (hanya 20 baris)
- Hanya Modul 1 (7) dan Modul 3 (13) — **Modul 2 & 4: 0 baris**
- `docs/TEAM_TASKS.md` M1-T04 kolom Dependensi: "M1-T03 selesai + aturan split disetujui"
- **Keputusan diperlukan:** Apakah lanjut split dengan 20 baris, atau menunggu penambahan data Modul 2 & 4?

---

### 3. File/Notebook yang Akan Dibuat atau Diubah

| File | Jenis Perubahan | Deskripsi |
|------|----------------|-----------|
| `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` | **Tambah Markdown + Code Cell** di akhir Bagian 1 (setelah M1-T03-S04) | Dokumentasi keputusan split: rasio, seed, strategi group split, alasan, persetujuan Anggota 2 & 4 |
| `data/interim/split_config.json` | **File baru** (artifact konfigurasi) | Menyimpan parameter split yang disetujui agar replikabel di S02 |
| `outputs/split_strategy_decision.md` | **File baru** (laporan keputusan) | Catatan formal keputusan split + persetujuan tim |

**Lokasi di Notebook:** Setelah sel M1-T03-S04 (baris ~1976-2009), sebelum komentar "M1-T04 — Split, dokumentasi, dan handoff dataset".

---

### 4. Langkah Implementasi Kecil, Berurutan, Dapat Diperiksa

| # | Langkah | Output Terperiksa |
|---|---------|-------------------|
| 1 | **Analisis dataset validasi**: Baca `qa_pairs_validated.jsonl`, hitung distribusi per `module_id`, `topic`, `source_chunk_id`. Identifikasi grup pertanyaan yang berpotensi bocor (same `topic`/`source_chunk_id`/`question` serupa). | Tabel distribusi + daftar grup risiko kebocoran |
| 2 | **Rancang strategi group split**: Tentukan kunci pengelompokan (`group_key`). Pilihan: `source_chunk_id` (chunk sumber buku), atau kombinasi `topic` + `source_title`. Alasan: variasi dari chunk/topik sama harus रहना di split yang sama. | Definisi `group_key` + justifikasi |
| 3 | **Tetapkan rasio & seed**: Usul standar 80/10/10 dengan `random_seed=42` (atau seed lain yang disepakati). Catat alasan rasio (dataset kecil → validasi/test perlu representatif). | Rasio + seed + alasan |
| 4 | **Koordinasi dengan Anggota 2 & 4**: Presentasikan rencana (langkah 1-3) ke Anggota 2 (ML Engineer) dan Anggota 4 (QA). Dapatkan persetujuan tertulis (catat di notebook/laporan). | Persetujuan tertulis dicatat |
| 5 | **Simpan konfigurasi**: Tulis `data/interim/split_config.json` berisi semua parameter yang disetujui. | File config tersimpan |
| 6 | **Update notebook**: Tambah Markdown penjelasan + Code Cell simpan config + hasil aktual persetujuan. | Notebook terupdate |

---

### 5. Output Konkret per Langkah + Folder Tujuan

| Langkah | Artefak Output | Folder Tujuan |
|---------|----------------|---------------|
| 1 | Tabel distribusi + analisis grup bocor | (di notebook & `outputs/split_strategy_decision.md`) |
| 2 | Definisi `group_key` + justifikasi | (di notebook & laporan) |
| 3 | Rasio, seed, alasan | (di notebook & laporan) |
| 4 | Catatan persetujuan Anggota 2 & 4 | `outputs/split_strategy_decision.md` |
| 5 | `split_config.json` | `data/interim/` |
| 6 | Markdown + Code Cell notebook | `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` |

**Isi `split_config.json` (contoh):**
```json
{
  "split_ratios": {"train": 0.8, "validation": 0.1, "test": 0.1},
  "random_seed": 42,
  "group_key": "source_chunk_id",
  "stratify_by": ["module_id", "topic"],
  "n_splits": 1,
  "shuffle": true,
  "decided_at": "2026-11-25",
  "approved_by": ["Anggota 1 (Rafa)", "Anggota 2 (Dzaki)", "Anggota 4 (Raihan)"],
  "notes": "Group split mencegah kebocoran: variasi dari chunk/topik sama tetap di satu split. Dataset hanya 20 baris (Modul 1&3), Modul 2&4 kosong."
}
```

---

### 6. Risiko, Asumsi, dan Hal yang Perlu Dikonfirmasi

| Risiko / Asumsi | Deskripsi | Mitigasi / Konfirmasi |
|-----------------|-----------|----------------------|
| **Dataset terlalu kecil (20 baris)** | 80/10/10 → train=16, val=2, test=2. Terlalu kecil untuk validasi/test yang bermakna. | Konfirmasi dengan Anggota 2 & 4: apakah lanjut split sekarang, atau tunggu penambahan Modul 2&4? |
| **Modul 2 & 4 kosong** | Tidak ada representasi 2 dari 4 modul di split → model tidak belajar modul tersebut. | Catat sebagai *known limitation* di `DATASET_CARD.md` (M1-T04-S04). Jangan split sebelum ada data Modul 2&4 minimal. |
| **Group key tidak sempurna** | `source_chunk_id` dari buku pintar; legal reasoning menghasilkan 0 QA. Jika nanti ada data baru, group key perlu konsisten. | Dokumentasikan asumsi group_key sekarang; revisi jika skema data berubah. |
| **Stratifikasi** | Dengan 20 baris, stratify by `module_id` + `topic` mungkin gagal (kelas terlalu kecil). | Uji di S02 dengan `StratifiedGroupKFold` atau manual; fallback ke group split tanpa stratify. |
| **Persetujuan Anggota 2 & 4** | Subtask wajib "bersama Anggota 2 & 4". Jika tidak tersedia, tidak bisa lanjut. | Jadwalkan sinkronisasi; catat waktu persetujuan. |

**Hal yang WAJIB dikonfirmasi sebelum Eksekusi:**
1. Apakah Tim (Anggota 2 & 4) **setuju melanjutkan split dengan 20 baris hanya Modul 1&3**, atau menunggu data Modul 2&4?
2. Apakah rasio **80/10/10** dan **seed=42** disetujui?
3. Apakah **group_key = `source_chunk_id`** disetujui sebagai kunci anti-kebocoran?

---

### 7. Cara Pengujian/Validasi

| Validasi | Cara Verifikasi |
|----------|-----------------|
| Config tersimpan benar | `cat data/interim/split_config.json` → JSON valid, field lengkap |
| Notebook terupdate | Buka notebook → ada Markdown "M1-T04-S01: Keputusan Split" + Code Cell simpan config |
| Laporan keputusan ada | `cat outputs/split_strategy_decision.md` → berisi analisis, keputusan, persetujuan |
| Persetujuan tercatat | Laporan mencantumkan nama + tanggal persetujuan Anggota 2 & 4 |
| Tidak ada file di `data/processed/` | `ls data/processed/` → hanya `.gitkeep` (split di S02) |

---

### 8. Acceptance Criteria (Sama dengan GitHub Sub-issue M1-T04-S01)

> Dari `docs/TEAM_TASKS.md` baris 118:
> - **Hasil:** konfigurasi split disetujui.
> - **Acceptance criteria:** Dataset dapat digunakan, provenance jelas, handoff diterima Anggota 2. (Catatan: ini criteria M1-T04 gabungan; untuk S01 khusus: **konfigurasi split terdokumentasi & disetujui Anggota 2 & 4 sebelum split dijalankan**.)

**Kriteria Spesifik S01:**
1. ✅ Rasio split (train/val/test) ditentukan dan dicatat
2. ✅ `random_seed` tetap ditentukan dan dicatat
3. ✅ Strategi pengelompokan (group split) anti-kebocoran ditentukan, dijelaskan, dan dicatat
4. ✅ Keputusan disetujui oleh **Anggota 2 (Dzaki)** dan **Anggota 4 (Raihan)** (bukti tertulis di laporan/notebook)
5. ✅ Konfigurasi disimpan ke `data/interim/split_config.json` untuk replikabilitas S02
6. ✅ Notebook Bagian 1 terupdate dengan penjelasan Markdown + Code Cell implementasi + hasil aktual

---

### 9. Dampak terhadap Notebook Utama dan Pekerjaan Anggota Lain

| Dampak | Deskripsi |
|--------|-----------|
| **Notebook Bagian 1** | Tambah 1 section Markdown + 1 Code Cell di akhir Bagian 1 (sebelum "Catatan hasil dataset"). Tidak mengubah bagian Anggota 2, 3, 4. |
| **Anggota 2 (ML Engineer)** | Menerima `split_config.json` sebagai input untuk M2-T03 (konfigurasi fine-tuning). Butuh split final di `data/processed/` (dihasilkan S02) sebelum training. |
| **Anggota 4 (QA Engineer)** | Test case evaluasi (M4-T01) harus konsisten dengan split test set. Perlu tahu distribusi test set setelah S02. |
| **Anggota 3 (Deployment)** | Tidak ada dampak langsung. |
| **Git / Branch** | Commit ini ke `master`/`main` dengan pesan `M1-T04-S01: Keputusan split dataset (rasio, seed, group_key)`. Sebelum commit: `jupyter nbconvert --clear-output --inplace`. Anggota lain `git pull` sebelum lanjut. |

---

### 10. Konflik / Ketergantungan Belum Terpenuhi (Jika Ada)

| Item | Status | Tindakan Diperlukan |
|------|--------|---------------------|
| **Target 300–500 QA belum tercapai** (hanya 20) | ⚠️ **KONFLIK POTENSIAL** | `docs/TEAM_TASKS.md` M1-T03 acceptance criteria: "Target 300–500 pasangan QA". M1-T04 dependensi: "M1-T03 selesai". **Perlu keputusan tim:** lanjut split data tidak lengkap, atau hentikan & tambah data Modul 2&4 dulu? |
| **Modul 2 & 4 = 0 baris** | ⚠️ **KONFLIK POTENSIAL** | Model tidak akan belajar modul ini. Fine-tuning (Anggota 2) dan Evaluasi (Anggota 4) akan terpengaruh. |

> **Rekomendasi:** Jangan lanjut ke Eksekusi S01 sebelum **Tim (Anggota 2 & 4) memutuskan** apakah menerima split dengan data tidak lengkap (20 baris, 2 modul kosong) atau meminta penambahan data Modul 2&4 terlebih dahulu. Keputusan ini harus dicatat di `outputs/split_strategy_decision.md`.

---

### 11. Ringkasan Rencana (Siap untuk Review Manusia)

> **Rencana ini hanya untuk Subtask M1-T04-S01.**  
> **Tidak termasuk:** menjalankan split (S02), validasi split (S03), update Dataset Card (S04).  
> **Langkah berikutnya (S02) baru dimulai setelah:**  
> 1. Rencana ini disetujui  
> 2. Keputusan "lanjut split dengan 20 baris vs tunggu data lengkap" disepakati tim  
> 3. Persetujuan Anggota 2 & 4 tercatat tertulis  

**File yang akan diubah/dibuat saat Eksekusi:**
- `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` (tambah section M1-T04-S01)
- `data/interim/split_config.json` (baru)
- `outputs/split_strategy_decision.md` (baru)

**Estimasi Waktu:** 1 jam (termasuk koordinasi Anggota 2 & 4 untuk persetujuan).