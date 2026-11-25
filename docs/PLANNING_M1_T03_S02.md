# RENCANA IMPLEMENTASI — M1-T03-S02: Penyusunan Pasangan QA

**Subtask:** M1-T03-S02 (Anggota 1 — Rafa Suryaputra, Bagian 2 — Persiapan Dataset)
**Parent Task:** M1-T03 — Transformasi ke format instruction/QA
**Tanggal Rencana:** 2026-11-25

---

## 1. Pemahaman Tujuan dan Batas Scope Subtask

### Tujuan
Menyusun **pasangan QA (pertanyaan-jawaban)** yang:
- Pertanyaan mewakili kebutuhan edukasi masyarakat (contoh di `PROJECT_CONTEXT.md` §2)
- Jawaban bersumber dari dokumen terlacak di `data/raw/` (via data bersih di `data/interim/`)
- Bahasa Indonesia sederhana, bertahap, nonpartisan (ikuti `AI_RULES.md` §2–3)
- **Tidak menambah fakta apa pun tanpa sumber**

### Batas Scope
- **Hanya** Subtask S02: penyusunan pasangan QA dari data bersih yang sudah tervalidasi.
- **Tidak** termasuk: S03 (tambah metadata tiap baris), S04 (validasi isi QA), M1-T04 (split & handoff).
- Target akhir keseluruhan M1-T03: **300–500 pasangan QA tervalidasi** dengan metadata lengkap.
- Untuk S02: fokus menghasilkan *kumpulan pasangan QA mentah* (belum metadata `split`, belum validasi manusia menyeluruh).

### Cakupan Modul (sesuai `PROJECT_CONTEXT.md` §3)
| Modul | Topik Utama | Sumber Data Prioritas |
|-------|-------------|----------------------|
| 1. Dasar politik & pemerintahan | Demokrasi, kedaulatan rakyat, lembaga negara, pembagian kekuasaan | Buku Pintar (hal 3–10, 16–24) |
| 2. Kebijakan publik & anggaran | APBN/APBD, proses kebijakan, pajak, subsidi | (Terbatas di data saat ini — perlu catatan) |
| 3. Pemilu & literasi pemilih | Asas Luber/Jurdil, KPU/BAWASLU/DKPP, syarat pemilih, definisi pemilu | Buku Pintar (hal 11–23, 25–38) |
| 4. Partisipasi & pengawasan publik | Musrenbang, PPID, pengaduan, aspirasi | (Tidak langsung tersedia di data saat ini) |
| Lintas (cross). Literasi informasi | Memeriksa sumber, fakta vs opini, konteks | Dapat disintesis dari semua modul |

### Sumber Data Tersedia (setelah M1-T02)
| File | Jumlah Item | Relevansi Modul |
|------|-------------|-----------------|
| `buku_pintar_deduplicated.txt` | 26 (chunk halaman) | Modul 1, 3 (kuat); Modul 2, 4 (lemah) |
| `legal_reasoning_train_deduplicated.csv` | 1,077 | Hukum/peraturan (pendukung, bukan 4 modul langsung) |
| `legal_reasoning_test_deduplicated.csv` | 7 | Sama di atas |

> **Catatan:** Data Legal Reasoning berfokus pada analisis peraturan (PP, Perpres, UU) — **bukan** materi edukasi politik umum. Hanya gunakan subset yang relevan dengan 4 modul (mis. UU Pemilu, UU KPU, Peraturan KPU/BAWASLU). Sebagian besar akan difilter keluar pada S04.

---

## 2. Prasyarat dan Status Dependensi

| Dependensi | Status | Bukti |
|------------|--------|-------|
| M1-T01 selesai (data raw + provenance) | ✅ SELESAI | `data/raw/` berisi 4 file, `provenance.csv` lengkap |
| M1-T02 selesai (ekstraksi, inspeksi, cleaning, dedup, validasi kualitas) | ✅ SELESAI | `data/interim/` berisi file bersih + laporan |
| M1-T03-S01 selesai (skema training disetujui Anggota 2) | ✅ SELESAI | Notebook: skema 7 field tervalidasi, contoh baris VALID |
| Persetujuan skema oleh Anggota 2 | ⏳ MENUNGGU | Notebook mencatat: "Status persetujuan skema oleh Anggota 2: **MENUNGGU**" |

> **Aksi diperlukan:** Sebelum eksekusi S02, **harus** mendapat persetujuan eksplisit dari Anggota 2 (Dzaki) atas skema yang sudah didokumentasikan di notebook (M1-T03-S01). Jika belum disetujui, hentikan dan laporkan.

---

## 3. File/Notebook yang Akan Dibuat atau Diubah

### A. Notebook Utama: `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`
**Bagian:** `Bagian 1. Persiapan Dataset` → Sub-bagian `M1-T03-S02 — Susun pasangan QA`

**Perubahan yang direncanakan:**
1. **Markdown cell** baru: Tujuan, Alasan, Konsep, Langkah, Prasyarat, Expected Output untuk S02.
2. **Code cell** implementasi: Pipeline pembuatan QA dari data bersih.
3. **Markdown cell** hasil aktual: Ringkasan jumlah QA per modul, contoh, catatan keterbatasan.

### B. File Artefak Baru (Output S02)
| File | Lokasi | Deskripsi |
|------|--------|-----------|
| `qa_pairs_raw.jsonl` | `data/interim/` | Pasangan QA mentah (field: `question`, `answer`, `source_chunk_id`, `module_id`, `topic`, `source_title`, `source_url`, `access_date`) — **belum field `split` & `messages`** |
| `qa_generation_log.md` | `outputs/` | Log proses: jumlah chunk diproses, QA dihasilkan, ditolak, alasan penolakan |

> **Catatan:** File `qa_pairs_raw.jsonl` adalah **output S02**. Field `split` dan format `messages` (system/user/assistant) akan ditambahkan pada **S03**.

---

## 4. Langkah Implementasi Kecil, Berurutan, Dapat Diperiksa

| Langkah | Deskripsi | Output Verifikasi |
|---------|-----------|-------------------|
| **S02.1** | **Verifikasi persetujuan skema Anggota 2** — cek notebook/commit/GitHub issue apakah skema M1-T03-S01 sudah disetujui. Jika belum, hentikan. | Checklist: `Skema disetujui Anggota 2 = Ya/Tidak` |
| **S02.2** | **Persiapan chunk teks sumber** — baca `buku_pintar_deduplicated.txt` (sudah per halaman/logis), pecah jadi chunk berbasis topik (bukan halaman mentah). Simpan mapping `chunk_id → teks + metadata sumber`. | `source_chunks.jsonl` di `data/interim/` |
| **S02.3** | **Definisikan daftar topik target per modul** — slug spesifik (contoh: `pembagian-kekuasaan`, `asas-luber-jurdil`, `kewenangan-kpu`, `syarat-pemilih`, `definisi-pemilu`, `demokrasi-pancasila`, `peran-bawaslu`, `dkpp`, `rumah-pintar-pemilu`). Dokumentasikan di Markdown. | Daftar topik tertulis di notebook + `topic_list.json` |
| **S02.4** | **Generate QA dari Buku Pintar (heuristik + template)** — untuk setiap chunk relevan, buat 1–3 pertanyaan representatif (mengacu contoh `PROJECT_CONTEXT.md` §2) dan jawaban berbasis teks chunk. Gunakan prompt template terstruktur (bukan LLM bebas). Validasi otomatis: jawaban harus mengandung kutipan/angka dari chunk. | `qa_buku_pintar.jsonl` |
| **S02.5** | **Filter & kurasi Legal Reasoning** — dari 1,077 item, pilih hanya yang topiknya: UU Pemilu, UU KPU/BAWASLU/DKPP, Peraturan KPU/BAWASLU, hak pilih, asas pemilu. Konversi format `messages` (system Dahono → system Nalar Warga) ke QA sederhana (user/assistant). | `qa_legal_relevant.jsonl` |
| **S02.6** | **Gabungkan & deduplikasi QA** — hapus pertanyaan duplikat/near-duplicate (cosine similarity ≥ 0.9 pada pertanyaan). Pastikan distribusi modul seimbang (target minimal 50 per modul utama, sisanya cross). | `qa_pairs_raw.jsonl` (target 300–500 baris) |
| **S02.7** | **Tambahkan metadata minimal per baris** — `module_id` (1–4/cross), `topic` (slug), `source_title`, `source_url`, `access_date`, `source_chunk_id`. **Belum** `split`, **belum** `messages`. | Field lengkap terisi di `qa_pairs_raw.jsonl` |
| **S02.8** | **Simpan log generasi** — `qa_generation_log.md` di `outputs/`: jumlah per sumber, per modul, ditolak, alasan. | Log tertulis |
| **S02.9** | **Update Notebook** — tambah Markdown hasil aktual: ringkasan jumlah, contoh 3 QA per modul, catatan keterbatasan (Modul 2 & 4 lemah, Legal Reasoning sebagian besar difilter). | Notebook terupdate |

---

## 5. Output Konkret pada Setiap Langkah

| Langkah | Artefak | Lokasi | Format |
|---------|---------|--------|--------|
| S02.2 | `source_chunks.jsonl` | `data/interim/` | JSONL: `chunk_id`, `text`, `page_range`, `source_title`, `source_url`, `access_date` |
| S02.3 | `topic_list.json` | `data/interim/` | JSON: array slug topik per modul |
| S02.4 | `qa_buku_pintar.jsonl` | `data/interim/` | JSONL: `question`, `answer`, `source_chunk_id`, `module_id`, `topic`, `source_title`, `source_url`, `access_date` |
| S02.5 | `qa_legal_relevant.jsonl` | `data/interim/` | Sama di atas |
| S02.6 | `qa_pairs_raw.jsonl` | `data/interim/` | **Artefak utama S02** — gabungan + dedup |
| S02.7 | (sama file S02.6, field metadata lengkap) | `data/interim/` | — |
| S02.8 | `qa_generation_log.md` | `outputs/` | Markdown |
| S02.9 | Notebook updated | `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` | Markdown + Code cell |

---

## 6. Risiko, Asumsi, dan Hal yang Perlu Dikonfirmasi

### Risiko
| Risiko | Dampak | Mitigasi |
|--------|--------|----------|
| Data Modul 2 (kebijakan/anggaran) & Modul 4 (partisipasi) **sangat minim** di Buku Pintar | Target 300–500 QA terancam tidak tercapai dengan kualitas seimbang | Catat keterbatasan eksplisit; gunakan Legal Reasoning untuk UU APBN/APBD jika ada; tandai sebagai *gap* untuk S04 & M1-T04 |
| Legal Reasoning mayoritas **di luar scope** 4 modul (hukum perdata, ketenagakerjaan, dll.) | Banyak item difilter, sisa mungkin < 50 item relevan | Filter ketat pada S02.5; hanya ambil topik: UU 7/2017 (Pemilu), UU KPU, Peraturan KPU/BAWASLU/DKPP |
| Skema belum disetujui Anggota 2 | Blokir eksekusi | Verifikasi S02.1 wajib; jika belum, hentikan & laporkan |
| Pertanyaan generate heuristik terlalu kaku/tidak natural | Kualitas QA rendah | Gunakan template pertanyaan dari `PROJECT_CONTEXT.md` §2 sebagai pola; review manual sampel 20% sebelum S02.6 |

### Asumsi
1. Anggota 2 **sudah/akan menyetujui** skema M1-T03-S01 sebelum S02 dieksekusi.
2. Data di `data/interim/` (buku_pintar_deduplicated.txt, legal_reasoning_*_deduplicated.csv) adalah **versi final bersih** dari M1-T02 — tidak akan berubah.
3. Target 300–500 QA adalah **target akhir M1-T03 (S02+S03+S04)**, bukan wajib tercapai 100% di S02 saja. S02 berfokus **kuantitas & relevansi**, S03 & S04 akan menyaring & memvalidasi.

### Perlu Dikonfirmasi (sebelum eksekusi)
1. ✅ **Persetujuan skema Anggota 2** — wajib.
2. ❓ **Apakah boleh menambah sumber eksternal (mis. download UU 7/2017, Peraturan KPU) untuk melengkapi Modul 2 & 4?** — *Sesuai `DATASET_CARD.md` §2, sumber resmi KPU/BAWASLU/BPIP/DPR/JDIH/SIKD diperbolehkan. Jika ya, tambahkan ke `data/raw/` & `provenance.csv` dulu (di luar S02, perlu koordinasi).*
3. ❓ **Apakah Anggota 4 (QA) ingin terlibat review QA di S02, atau menunggu S04?** — *Rekomendasi: tunggu S04 (validasi isi QA) agar tidak double-work.*

---

## 7. Cara Pengujian/Validasi

| Validasi | Cara | Kriteria Sukses |
|----------|------|-----------------|
| **Struktur file** | Baca `qa_pairs_raw.jsonl`, cek tiap baris punya 9 field wajib | 100% baris valid JSON, field lengkap |
| **Kesesuaian sumber** | Sampel acak 20 baris: bandingkan `answer` dengan `source_chunk_id` teks asli | Jawaban tidak mengandung fakta di luar chunk sumber |
| **Distribusi modul** | Hitung `module_id` value counts | Minimal 40 per modul 1–3, minimal 20 modul 4, cross ≥ 20; total 300–500 |
| **Bahasa & gaya** | Review manual 30 sampel: cek sederhana, bertahap, nonpartisan, tidak mengarang | Lolos review (catat yang tidak lolos untuk perbaikan S04) |
| **Deduplikasi** | Hitung near-duplicate pertanyaan (cosine ≥ 0.9) | < 2% duplikas tersisa |
| **Provenance** | Setiap `source_title` & `source_url` cocok `provenance.csv` | 100% cocok |
| **Notebook** | Jalankan code cell S02 di notebook fresh kernel | Tidak error, output sesuai expected |

---

## 8. Acceptance Criteria (Sama dengan GitHub Sub-issue M1-T03-S02)

> **Dari `TEAM_TASKS.md` baris 104–106:**
> - **Output:** Pasangan QA
> - **Acceptance criteria:** Setiap jawaban relevan, dapat diverifikasi, memiliki sumber; skema konsisten; target 300–500 pasangan QA (target akhir M1-T03 gabungan S02–S04).

**Kriteria khusus S02 (sebagaimana Subtask terpisah):**
1. File `qa_pairs_raw.jsonl` tersedia di `data/interim/` dengan ≥ 300 baris (target ideal 400–500 sebelum filter S04).
2. Setiap baris memiliki 9 field: `question`, `answer`, `source_chunk_id`, `module_id`, `topic`, `source_title`, `source_url`, `access_date`, `generation_method` (heuristik/template/konversi).
3. Setiap `answer` dapat ditelusuri ke `source_chunk_id` → chunk teks asli → file raw → `provenance.csv`.
4. Distribusi `module_id` mencakup 1, 2, 3, 4, `cross` (minimal 1 baris tiap modul).
5. Bahasa Indonesia sederhana, nonpartisan, tidak mengarang fakta (dicek sampling).
6. Log generasi `qa_generation_log.md` tersedia di `outputs/`.
7. Notebook `Bagian 1` terupdate dengan Markdown hasil aktual + Code cell implementasi.

---

## 9. Dampak terhadap Notebook Utama dan Pekerjaan Anggota Lain

| Aspek | Dampak |
|-------|--------|
| **Notebook utama** | Menambah ~3 Markdown cell + 1 Code cell di `Bagian 1` (M1-T03-S02). Output cell akan berisi ringkasan statistik. **Harus `git pull` sebelum edit, `jupyter nbconvert --clear-output` sebelum commit.** |
| **Anggota 2 (ML Engineer)** | Dataset `qa_pairs_raw.jsonl` adalah **input untuk S03** (tambah metadata `split` & `messages`). Anggota 2 butuh skema final (sudah disetujui S01) dan data ini siap untuk tokenization pipeline. |
| **Anggota 4 (QA Engineer)** | Akan melakukan validasi manusia pada S04 (M1-T03-S04) menggunakan `qa_pairs_raw.jsonl` sebagai bahan. Log generasi membantu review. |
| **M1-T04 (Split & Handoff)** | Bergantung pada output S02→S03→S04. Jika S02 tidak menghasilkan cukup QA per modul, split akan tidak seimbang — perlu koordinasi awal. |

---

## 10. Catatan Khusus: Kesenjangan Data Modul 2 & 4

Data saat ini (**Buku Pintar + Legal Reasoning**) **kuat untuk Modul 1 & 3**, **lemah untuk Modul 2 & 4**.

**Rekomendasi rencana (di luar S02, perlu keputusan tim):**
1. **Tambah sumber resmi** untuk Modul 2: UU APBN/APBD, data SIKD-APBD (DJPK), JDIH BPK (peraturan anggaran).
2. **Tambah sumber resmi** untuk Modul 4: UU Keterbukaan Informasi Publik (UU 14/2008), panduan PPID, pedoman Musrenbang (Bappenas/Kemendagri).
3. Jika **tidak ditambah**, target 300–500 QA seimbang **tidak tercapai** — harus dicatat sebagai *known limitation* di `DATASET_CARD.md` & notebook.

> **Keputusan ini di luar scope S02.** S02 hanya memproses data yang **sudah ada di `data/interim/`**. Jika tim setuju tambah sumber, itu menjadi Subtask terpisah (atau bagian M1-T01 tambahan) sebelum S02 dieksekusi ulang.

---

## 11. Checklist Persetujuan (untuk Reviewer)

- [ ] Skema M1-T03-S01 disetujui Anggota 2 (Dzaki)
- [ ] Tidak ada penambahan sumber data baru di S02 (hanya proses data existing)
- [ ] Metode generate QA: heuristik/template berbasis chunk (bukan LLM bebas)
- [ ] Output S02 = `qa_pairs_raw.jsonl` (belum format `messages`, belum `split`)
- [ ] Keterbatasan Modul 2 & 4 dicatat eksplisit
- [ ] Reviewer: ________________ Tanggal: ________________

---

**Status Rencana:** SIAP UNTUK REVIEW MANUSIA  
**Berikutnya:** Tunggu persetujuan → Jalankan **Execution Prompt** untuk M1-T03-S02.