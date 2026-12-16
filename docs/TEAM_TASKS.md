# Pembagian Tugas dan Subtask — Nalar Warga

Dokumen ini membagi pekerjaan proyek **Nalar Warga** kepada empat anggota. Setiap **Parent Task** menjadi satu GitHub Parent Issue. Setiap **Subtask** (`S01`, `S02`, dst.) menjadi satu GitHub Sub-issue.

**Cara pakai dokumen ini:**

1. Temukan nama Anda pada bagian [Anggota 1](#anggota-1--data-engineer--preparation-specialist), [Anggota 2](#anggota-2--ml--fine-tuning-engineer), [Anggota 3](#anggota-3--deployment--integration-specialist), atau [Anggota 4](#anggota-4--technical-writer--qa-engineer).
2. Baca Parent Task dan checklist Subtask yang ditugaskan.
3. **Kerjakan satu subtask pada satu waktu, dari atas ke bawah.** Satu subtask = satu siklus Planning → persetujuan → Execution.
4. Setelah subtask selesai, diuji, dicatat di notebook, dan lolos acceptance criteria, baru lanjut ke subtask berikutnya.

**Format setiap Task:** checklist berurutan `S01` → `S02` → dst. Setiap baris berisi langkah detail dan diakhiri `Hasil: <artefak>`. Tandai `[x]` pada langkah yang sudah selesai.

---

## Aturan kerja

| # | Aturan |
|---|---|
| 1 | **Satu Subtask = satu siklus prompting.** Jalankan Planning Prompt untuk satu Subtask, minta persetujuan, lalu jalankan Execution Prompt untuk Subtask yang sama. |
| 2 | **Jangan mengerjakan seluruh Parent Task sekaligus.** Selesaikan Subtask satu per satu sesuai urutan `S01`, `S02`, dst. |
| 3 | Setiap Subtask wajib punya GitHub Sub-issue sendiri berisi kode, tujuan, langkah, output, dependensi, dan acceptance criteria. |
| 4 | Kode seperti `M1-T01-S01` adalah **ID kerja sementara**. Cantumkan kode ini pada judul GitHub Issue agar mudah dilacak. |
| 5 | Subtask berikutnya baru dimulai setelah Subtask sebelumnya **memenuhi acceptance criteria** dan hasilnya tersedia di branch bersama. |
| 6 | Dataset sumber **sudah final** (lihat `DATASET_CARD.md`). Anggota 1 langsung mengeksekusi akuisisi tanpa tahap riset atau pemilihan kandidat. |
| 7 | Semua anggota boleh me-review. Penanggung jawab utama tetap bertanggung jawab atas kualitas bagiannya. |
| 8 | Notebook utama dikerjakan **bergiliran**. Dilarang mengedit `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` secara bersamaan. |
| 9 | **Satu branch bersama.** Semua anggota menulis ke `master`/`main`; dilarang membuat branch per Sub-issue. `git pull` sebelum menyunting, push setelah commit. |

## Siklus Subtask

```text
Pilih Sub-issue
      │
      ▼
git pull branch bersama terbaru
      │
      ▼
Jalankan PLANNING PROMPT  (satu Subtask saja)
      │
      ▼
Reviewer menyetujui rencana
      │
      ▼
Jalankan EXECUTION PROMPT (Subtask yang sama)
      │
      ▼
Uji hasil + periksa acceptance criteria
      │
      ▼
Commit (sebut kode Subtask) + push ke branch bersama
      │
      ▼
Review anggota lain → lanjut Subtask berikutnya
```

Prompt lengkap: [Template Prompt pada `README.md`](../README.md#template-prompt).

---

# Anggota 1 — Data Engineer & Preparation Specialist

- **Anggota:** Rafa Suryaputra
- **Tanggung jawab:** mengeksekusi akuisisi, kurasi, dan transformasi dataset edukasi politik dari sumber yang sudah final, sampai paket dataset siap training.
- **Bagian notebook:** `Bagian 1 — Persiapan Dataset`.
- **Referensi wajib:** `docs/DATASET_CARD.md`, `docs/PROJECT_CONTEXT.md` (Bagian 5 & 7), `docs/TECH_STACK.md` (Bagian 6).

> **Status per 2026-12-03:** M1-T01, M1-T02, M1-T03-S01–S03, dan M1-T04-S01–S03 selesai teknis. Dataset v3 berisi **423 baris** (train=336 / validation=39 / test=48), keempat modul terisi (143/138/107/35), 340 topik unik, 37 baris `time_sensitive`; audit kesiapan M2 berstatus **PASS** dan tokenization 0 truncation (config 252 langkah). M1-T03-S04 **belum memenuhi acceptance** karena human review belum dilakukan (semua `human_reviewed=false`; 419 valid + 4 baris flagged). M1-T04-S04 **sebagian**: Dataset Card + notebook Bagian 1 diperbarui, tetapi dataset belum final sampai review manusia; adapter M2 lama (pilot 20 baris) wajib dilatih ulang. Provenance kini 40 entri file dan split memakai group key `source_chunk_id` (381 grup; 0 grup melintasi split).

## M1-T01 — Akuisisi dan penyimpanan data

Task checklist berurutan

- [x] **S01.** Catat sumber final di `DATASET_CARD.md` §2; metadata provenance per baris dataset memakai `source_title`, `source_url`, `access_date`. **Hasil:** skema provenance disepakati (file mentah sudah dihapus setelah dataset dibekukan).
- [x] **S02.** Unduh data hanya dari sumber di `DATASET_CARD.md` §2: dokumen resmi KPU, Bawaslu, BPIP, DPR, JDIH BPK, SIKD-APBD (bahan utama) dan Indonesian Legal Reasoning QA (CC BY 4.0, pendukung). Simpan file asli **tanpa mengubah isi** saat akuisisi; setelah OCR dan dataset dibekukan, file mentah dihapus. **Jangan** mengunduh IndoMMLU sampai isu lisensi MIT vs CC BY-NC-SA diklarifikasi. **Hasil:** sumber diunduh, di-OCR, dan dibekukan menjadi dataset final. Catatan: PDF/HTML/parquet asli sudah dihapus; teks OCR ada di `data/interim/ocr/`, URL sumber tersimpan di `source_url` tiap baris dataset. Dataset v3 memakai teks OCR/buku/web; parquet belum dipakai. `2021kpt290.pdf` rusak dan dihapus.
- [x] **S03.** Verifikasi setiap file mentah: ukuran masuk akal, ekstensi sesuai, dapat dibuka (PDF tidak korup, CSV/Parquet terbaca). Catat file rusak, kosong, duplikat, atau tidak relevan; buat inventaris file berhasil. **Hasil:** verifikasi selesai sebelum cleanup; inventaris lama dihapus bersama file mentah. Yang tersisa: 15 OCR `.txt` + dataset final CSV/JSONL.
- [x] **S04.** Lengkapi provenance setiap sumber: tanggal akses aktual, URL, versi/dokumen, lisensi, metode akuisisi. **Hasil:** metadata provenance per baris dataset (`source_title`, `source_url`, `access_date`); file mentah sudah dihapus setelah dataset dibekukan.

| | |
|---|---|
| **Output** | Sumber terverifikasi (historis), teks OCR di `data/interim/ocr/`, dataset final di `data/sft_v21/`. |
| **Acceptance criteria** | Seluruh file dapat ditelusuri ke sumber dan ketentuan penggunaannya; tidak ada file di luar sumber yang disepakati. |
| **Dependensi** | Sumber dataset sudah final — `docs/DATASET_CARD.md` §2. |

## M1-T02 — Ekstraksi, inspeksi, dan pembersihan data

Task checklist berurutan

- [x] **S01.** Inspeksi struktur tiap file sumber (sebelum cleanup): identifikasi format (PDF/CSV/Parquet/HTML), jumlah halaman/baris/dokumen, kolom + tipe data, contoh isi. Tandai data kosong, rusak, atau di luar 4 modul. Dokumentasikan masalah **sebelum** membersihkan. **Hasil:** laporan inspeksi awal.
- [x] **S02.** Ekstrak teks sesuai format: PDF dengan `PyMuPDF`, HTML dengan `requests` + `BeautifulSoup` (hanya jika diizinkan), CSV/Parquet dengan `pandas`. Untuk PDF periksa apakah heading/tabel dipertahankan. Simpan ke `data/interim/`; catat bagian gagal ekstrak — **jangan menebak** isi hilang. **Hasil:** data ekstraksi + catatan error. Catatan 2026-12-03: seluruh **15 PDF** (14 sumber hukum + Buku Pintar) juga diekstrak ke teks OCR `data/interim/ocr/*.txt` — total 1.494 halaman, 1.991.505 karakter, UU 7/2017 300 DPI dan 14 PDF lain 200 DPI. Pipeline memakai OCR untuk 14 sumber hukum; Buku Pintar memakai chunk tervalidasi. Perbandingan OCR vs text layer: `data/interim/ocr/*.txt`.
- [x] **S03.** Normalisasi: UTF-8, rapikan whitespace, perbaiki format teks rusak. Tangani nilai kosong berdasar aturan terdokumentasi (hapus vs default — pilih satu, catat alasan). Hapus boilerplate/noise hanya jika jelas (header/footer PDF, navigasi HTML). Simpan aturan cleaning sebagai kode agar replikabel. **Hasil:** data bersih + kode cleaning.
- [x] **S04.** Deteksi duplikasi exact (hash) dan near-duplicate (cosine/fuzzy) jika relevan. Tandai data di luar 4 modul + literasi informasi. Hapus hanya berdasar kriteria terdokumentasi. Catat jumlah sebelum/sesudah filter. **Hasil:** data terkurasi + statistik perubahan.
- [x] **S05.** Validasi kualitas: konsistensi bahasa (Bahasa Indonesia), kelengkapan metadata, status peraturan/dokumen (beberapa bisa usang). Ambil sampel acak untuk pemeriksaan manual. Catat keterbatasan dan potensi bias sumber. **Hasil:** laporan validasi kualitas.

| | |
|---|---|
| **Output** | Data bersih tervalidasi di `data/interim/` atau `data/sft_v21/`. |
| **Acceptance criteria** | Data lolos kriteria kualitas: bahasa konsisten, metadata utuh, duplikasi yang diketahui tertangani. |
| **Dependensi** | M1-T01 selesai. |

## M1-T03 — Transformasi ke format instruction/QA

Task checklist berurutan

- [x] **S01.** Konfirmasikan skema data training dengan Anggota 2 sesuai `DATASET_CARD.md` §3: tiap baris JSONL memuat `module_id`, `topic`, `source_title`, `source_url`, `access_date`, `split`, `messages` (array `system`/`user`/`assistant`, template Qwen2.5). Dokumentasikan contoh baris lengkap **tanpa membuat data final** sebelum skema disetujui. **Hasil:** skema data training disetujui. Catatan: implementasi `messages` baru ditambahkan 2026-12-03; sebelum itu dataset hanya punya `question`/`answer`.
- [x] **S02.** Susun pasangan QA: pertanyaan mewakili kebutuhan edukasi masyarakat (contoh di `PROJECT_CONTEXT.md` §2); jawaban berdasar sumber terlacak (teks OCR dan `source_url` per baris); Bahasa Indonesia sederhana, bertahap, nonpartisan (ikuti `AI_RULES.md` §2–3); jangan tambah fakta tanpa sumber. **Hasil:** pasangan QA (423 baris; target 300–500 tercapai pada dataset v3).
- [x] **S03.** Tambahkan metadata tiap baris: `module_id` (1–4 atau `cross`), `topic` (slug spesifik), `source_title`, `source_url`, `access_date` (YYYY-MM-DD). Tandai data berbatasan (peraturan berubah, angka belum final). Validasi konsistensi field seluruh dataset. **Hasil:** dataset QA dengan metadata.
- [ ] **S04.** Validasi isi QA: periksa pertanyaan ambigu/duplikat; cocokkan jawaban ke sumber asli (kutipan/angka harus sesuai); periksa bias, bahasa, kesesuaian scope; perbaiki atau tandai data belum valid; lakukan pemeriksaan manusia pada sampel sebelum ekspor. **Hasil:** dataset QA tervalidasi. **Status: belum memenuhi acceptance** — target ukuran tercapai (423 baris) dan validasi otomatis PASS (skema, duplikasi, chat template, provenance, 0 kebocoran split), tetapi human review belum dilakukan (`human_reviewed=false` semua baris; 419 valid + 4 baris flagged). 43 baris ditolak saat build (jawaban terpotong dan artefak OCR/boilerplate).

| | |
|---|---|
| **Output** | Dataset QA tervalidasi dengan metadata lengkap. |
| **Acceptance criteria** | Setiap jawaban relevan, dapat diverifikasi, memiliki sumber; skema konsisten; target 300–500 pasangan QA. |
| **Dependensi** | M1-T02 selesai + skema training disepakati Anggota 2. |

## M1-T04 — Split, dokumentasi, dan handoff dataset

Task checklist berurutan

- [x] **S01.** Tentukan strategi split bersama Anggota 2 & 4: rasio (misal 80/10/10), `random_seed` tetap, dan pengelompokan agar variasi dari pertanyaan sama tidak tersebar lintas split (hindari kebocoran train-test, `PROJECT_CONTEXT.md` §7 tahap 8). Catat keputusan. **Hasil:** konfigurasi split disetujui.
- [x] **S02.** Jalankan split sesuai konfigurasi; simpan ke `data/sft_v21/{train,validation,test}.jsonl`; catat jumlah item per split; pastikan seed + proses replikabel. **Hasil:** dataset final terpisah. **Revisi 2026-12-03 (v3):** split dijalankan ulang pada 423 baris dengan group key `source_chunk_id` dan seed 42 → train=336 / validation=39 / test=48 (381 grup; 0 grup melintasi split). **Run final 2026-12-14 (v2.1):** 236 baris → train 188 / validation 24 / test 24, satu QA per `chunk_id`.
- [x] **S03.** Validasi: periksa duplikasi lintas split, distribusi topik dan panjang teks per split, jumlah + distribusi per `module_id`, laporkan potensi ketidakseimbangan. **Hasil:** statistik + laporan validasi final.
- [ ] **S04.** Perbarui `DATASET_CARD.md`: statistik aktual (jumlah per split, distribusi modul), catatan cleaning, hasil validasi manusia. Pastikan Anggota 2 dapat memuat dataset. Perbarui notebook Bagian 1 dengan langkah + hasil aktual. **Hasil:** Dataset Card + dataset final + notebook Bagian 1. **Status: sebagian** — Dataset Card v3, dataset 423 baris, dan notebook Bagian 1 sudah diperbarui; audit kesiapan M2 PASS. **Run final 2026-12-14 (v2.1):** 236 baris, split 188/24/24, adapter dilatih pada split itu. Belum final: human review belum dilakukan dan modul 4 kosong.

| | |
|---|---|
| **Output** | Dataset final di `data/sft_v21/`, Dataset Card diperbarui, notebook Bagian 1 selesai. |
| **Acceptance criteria** | Dataset dapat digunakan, provenance jelas, handoff diterima Anggota 2. |
| **Dependensi** | M1-T03 selesai + aturan split disetujui. |

---

# Anggota 2 — ML / Fine-Tuning Engineer

- **Anggota:** Dzaki Alwan Firjatullah
- **Tanggung jawab:** memilih base model berdasarkan kebutuhan dan hardware, menyiapkan environment, melakukan fine-tuning, serta menyiapkan artefak model.
- **Bagian notebook:** `Bagian 2 — Persiapan Environment dan Pemeriksaan Hardware` serta `Bagian 3 — Fine-Tuning Local LLM`.
- **Referensi wajib:** `docs/TECH_STACK.md` (Bagian 1, 4, 5), `docs/DATASET_CARD.md`, `docs/PROJECT_CONTEXT.md`.

## M2-T01 — Pemeriksaan hardware dan pemilihan base model

Task checklist berurutan

- [x] **S01.** Periksa OS, CPU, RAM, GPU, VRAM, ruang disk, dukungan CUDA. Catat spesifikasi perangkat anggota yang akan training. Identifikasi batas komputasi + opsi cloud diizinkan (Colab/Kaggle) bila lokal tak memadai. Tulis di notebook Bagian 2. **Hasil:** laporan hardware aktual.
- [x] **S02.** Tetapkan kriteria pemilihan: Bahasa Indonesia, kemampuan instruksi, ukuran parameter vs memori, lisensi, dukungan LoRA/QLoRA, runtime lokal (Ollama/GGUF). Kriteria ini memvalidasi keputusan Qwen2.5-3B-Instruct di `TECH_STACK.md`. **Hasil:** kriteria evaluasi base model (`docs/TECH_STACK.md` §4).
- [x] **S03.** Bandingkan Qwen2.5-3B-Instruct dengan alternatif relevan (misal Llama 3.2-3B, Gemma-2-2B, SEALLM) sesuai kriteria S02. Catat sumber + tanggal pemeriksaan. **Jangan** unduh bobot sebelum disetujui. **Hasil:** matriks perbandingan model (`docs/TECH_STACK.md` §4).
- [x] **S04.** Ajukan hasil ke tim; jika Qwen2.5-3B-Instruct tetap terpilih, catat konfirmasi; jika ada temuan mengubah keputusan, diskusikan sebelum mengubah `TECH_STACK.md`. **Hasil:** base model terpilih (`docs/TECH_STACK.md` §4; opsi (a) — Qwen dipertahankan, ambang lisensi S02 direvisi).

| | |
|---|---|
| **Output** | Laporan hardware dan base model terpilih. |
| **Acceptance criteria** | Spesifikasi aktual tercatat; model dipilih melalui persetujuan tim. |
| **Dependensi** | Tidak ada (paralel dengan dataset Anggota 1). |

## M2-T02 — Persiapan environment dan baseline model

Task checklist berurutan

- [x] **S01.** Konfirmasikan training stack **Unsloth + QLoRA** (`TECH_STACK.md`). Jika ada kendala teknis (misal versi CUDA tak didukung), dokumentasikan + diskusikan alternatif sebelum mengubah keputusan. **Hasil:** keputusan training stack (`docs/TECH_STACK.md` §5; stack dikonfirmasi, `TECH_STACK.md` tidak diubah, 4 kendala lingkungan tanpa kendala kompatibilitas).
- [x] **S02.** Buat/aktifkan virtual environment; instal `unsloth`, `transformers`, `bitsandbytes`, `peft`, `trl` + dependensi disetujui. Catat versi Python + tiap library. **Hasil:** environment training final adalah Colab/Kaggle; dependensi dipasang langsung oleh notebook sel 0.1. `requirements-training.txt` dan `requirements-colab.txt` sudah dihapus pada konsolidasi 2026-12-15.
- [x] **S03.** Periksa versi driver/CUDA; pastikan `torch.cuda.is_available()` true; jalankan uji ringan konsumsi memori; catat hasil + keterbatasan (misal VRAM kurang untuk batch besar). **Hasil:** hasil verifikasi hardware/software. Catatan: pemeriksaan awal menemukan torch CPU-only (`cuda_available=False`); wheel CUDA 12.6 dipasang kemudian dan diverifikasi ulang sebelum baseline.
- [x] **S04.** Ambil Qwen2.5-3B-Instruct dari Hugging Face; muat tokenizer + konfigurasi dengan quantization 4-bit NF4; jalankan inference sederhana (satu prompt edukasi politik); simpan versi/revisi model. **Hasil:** base model dapat dimuat. Catatan: percobaan pertama gagal karena torch CPU-only; percobaan berikutnya berhasil setelah wheel CUDA terpasang (dependensi dipasang notebook sel 0.1).
- [x] **S05.** Terima test case baseline dari Anggota 4; jalankan tanpa fine-tuning dengan parameter inference tetap; simpan prompt + output terstruktur (JSON/CSV); serahkan ke Anggota 4. **Hasil:** output baseline model. Catatan: karena test case M4 belum tersedia, baseline dijalankan pada 2 baris `data/sft_v21/test.jsonl`; ini bukan test set evaluasi M4 yang memadai.

| | |
|---|---|
| **Output** | Environment siap; base model dapat dimuat; output baseline tersedia. |
| **Acceptance criteria** | Instalasi berhasil; model menghasilkan respons awal tanpa error kritis; semua test case baseline dijalankan. |
| **Dependensi** | M2-T01 selesai. |

## M2-T03 — Perencanaan dan konfigurasi fine-tuning

Task checklist berurutan

- [x] **S01.** Terima dataset + Dataset Card dari Anggota 1; periksa schema, jumlah per split, format JSONL, struktur `messages`; cocokkan field dengan chat template Qwen2.5; laporkan ketidaksesuaian ke Anggota 1. **Hasil:** laporan kesiapan dataset. Catatan: audit ulang 2026-12-03 pada dataset v3 (423; 336/39/48) berstatus **PASS** — `messages` 423/423, 0 field target hilang, 0 urutan role salah, 0 konten kosong, 0 duplikat pertanyaan, 0 kebocoran grup, semua `source_url` ada di provenance. Audit 2026-11-27 sebelumnya mencatat `messages` hilang di 20/20 baris pilot.
- [x] **S02.** Evaluasi LoRA vs QLoRA berdasar hardware + model (`TECH_STACK.md` menetapkan QLoRA 4-bit NF4 + adapter LoRA). Tentukan target modules Qwen2.5-3B (misal `q_proj`, `k_proj`, `v_proj`, `o_proj`). Minta persetujuan konfigurasi. **Hasil:** rancangan metode fine-tuning. Catatan: status persetujuan dicatat di notebook dan artefak JSON memakai status `DISETUJUI_DI_NOTEBOOK_SEBELUM_S04`; tidak ada dokumen persetujuan terpisah.
- [x] **S03.** Rancang hyperparameter: `r`, `lora_alpha`, dropout, learning rate, batch size, gradient accumulation, epoch, max sequence length. Jelaskan alasan tiap parameter penting; estimasi VRAM + waktu dari uji/rujukan — **jangan mengarang** tanpa dasar. **Hasil:** konfigurasi training terdokumentasi. Catatan: `status_persetujuan` di artefak diperbarui menjadi `DISETUJUI_DI_NOTEBOOK_SEBELUM_S04`; dasar persetujuan hanya catatan notebook, bukan dokumen terpisah.
- [x] **S04.** Implementasikan pemuatan dataset, terapkan chat template Qwen2.5, periksa truncation/padding/label masking; uji beberapa sampel **tanpa training penuh**. **Hasil:** pipeline tokenization tervalidasi. Catatan: dijalankan ulang pada dataset v3 (2026-12-03) — 336/39/48 sampel, `max_seq_length`=2048, **0 truncation**, mean 209,36 / 211,44 / 214,15 token; label masking terverifikasi. Tidak ada training pada langkah ini.

| | |
|---|---|
| **Output** | Pipeline tokenization tervalidasi; konfigurasi training terdokumentasi. |
| **Acceptance criteria** | Dataset dapat dimuat; metode + hyperparameter direview dan disetujui. |
| **Dependensi** | M1-T04 selesai (dataset final) + M2-T02 selesai. |

## M2-T04 — Pelaksanaan dan monitoring fine-tuning

Task checklist berurutan

- [x] **S01.** Jalankan smoke test (misal 5–10 step, subset kecil) untuk periksa pipeline end-to-end; pastikan loss terhitung, memori tidak overflow, tanpa error; hentikan jika konfigurasi tidak aman. **Hasil:** hasil smoke test. Catatan: status ABORT karena puncak VRAM 3,504 GiB > ambang 3,5 GiB (tanpa OOM); training utama tetap dijalankan dengan konfigurasi sama.
- [x] **S02.** Jalankan fine-tuning utama dengan dataset + konfigurasi disetujui; catat log; simpan checkpoint per strategi (tiap epoch / tiap N step); catat konfigurasi aktual + kendala. **Hasil:** adapter/checkpoint hasil training. Catatan: adapter yang ada dilatih pada **pilot lama 20 baris** (train=16/val=2), bukan dataset v3 (336/39/48; konfigurasi 252 langkah). Adapter tersebut **wajib dilatih ulang**; training pada dataset v3 belum dijalankan di mesin ini (torch CPU-only).
- [x] **S03.** Periksa training loss + validation metric; identifikasi overfitting (val loss naik), underfitting (loss tinggi), atau instabilitas (spike); catat resource usage + durasi aktual; **jangan** klaim model membaik hanya dari loss. **Hasil:** log + analisis training.
- [x] **S04.** Tentukan checkpoint terbaik (val loss terendah / evaluasi kualitatif); simpan adapter, tokenizer, konfigurasi; catat hash/revisi artefak; pastikan tersimpan di lokasi disepakati. **Hasil:** artefak model terpilih.

| | |
|---|---|
| **Output** | Adapter/checkpoint hasil training dengan log dan analisis. |
| **Acceptance criteria** | Training selesai atau kegagalan tercatat dengan bukti + analisis. |
| **Dependensi** | M2-T03 disetujui + training data siap. |

## M2-T05 — Verifikasi model dan handoff

Task checklist berurutan

- [x] **S01.** Muat adapter/checkpoint dari penyimpanan; pastikan tokenizer + base model cocok; jalankan inference uji dengan beberapa prompt edukasi politik; catat error + dependensi. **Hasil:** model hasil fine-tuning dapat dimuat ulang. Catatan: output aktual memuat kekeliruan faktual (mis. jumlah anggota DPRD, UU APBD); ini bukti kualitas belum memadai, bukan kegagalan reload.
- [x] **S02.** Diskusikan format model dengan Anggota 3 (`TECH_STACK.md`: GGUF untuk Ollama); lakukan merge/export hanya jika dibutuhkan + disetujui; **jangan** quantization ganda tanpa alasan; simpan konfigurasi + metadata model. **Hasil:** artefak siap deployment.
- [x] **S03.** Dokumentasikan metode, konfigurasi, alasan, log/kurva training aktual, hasil + keterbatasan di notebook Bagian 2 & 3; pastikan replikabel sesuai batas hardware; kosongkan output sebelum commit. **Hasil:** Bagian 2 & 3 notebook selesai.

| | |
|---|---|
| **Output** | Model terverifikasi; artefak siap deployment; Bagian 2 & 3 notebook selesai. |
| **Acceptance criteria** | Inference berhasil; Anggota 3 menerima model + petunjuk pemuatan valid. |
| **Dependensi** | M2-T04 selesai. |

> **Catatan audit 2026-12-03:** seluruh langkah M2 dieksekusi, tetapi ada tiga hal yang membatasi klaim: (1) konfigurasi S02/S03 tidak punya bukti persetujuan tertulis; (2) smoke test S01 berstatus ABORT, namun S02 dijalankan tanpa perubahan konfigurasi; (3) adapter dilatih pada **pilot lama 20 baris** (train=16/val=2), bukan dataset v3 (train=336/val=39/test=48). Dataset v3 sudah tersedia dan audit kesiapan PASS, tetapi **training belum dijalankan ulang** dan human review belum dilakukan. Model **bukan** hasil final yang siap diklaim; pipeline boleh dipakai sebagai demonstrasi, tetapi evaluasi/deployment harus menunggu review manusia dan retraining pada dataset v3.

---

# Anggota 3 — Deployment & Integration Specialist

- **Anggota:** Firdaus Akbar Amrullah
- **Tanggung jawab:** menjalankan model hasil fine-tuning secara lokal, menyiapkan demo yang dapat diuji, dan mengintegrasikan chatbot **Telegram** melalui **@BotFather** sebagai kanal demo final.
- **Bagian notebook:** `Bagian 4 — Deployment dan Demo Lokal`.
- **Referensi wajib:** `docs/TECH_STACK.md` (Bagian 2, 3, 7, 8), `docs/PROJECT_CONTEXT.md` (Bagian 4).

## M3-T01 — Analisis kebutuhan dan pemilihan runtime

Task checklist berurutan

- [ ] **S01.** Terima spesifikasi artefak dari Anggota 2; periksa format (GGUF atau perlu konversi), ukuran, tokenizer, kebutuhan memori; identifikasi format didukung Ollama; catat prasyarat belum terpenuhi. **Hasil:** laporan kompatibilitas artefak.
- [ ] **S02.** Konfirmasi Ollama sebagai pilihan utama; bandingkan alternatif (llama.cpp langsung, LM Studio, text-generation-webui) berdasar dukungan GGUF, kemudahan replikasi, kebutuhan resource, dokumentasi; periksa versi Ollama terbaru. **Hasil:** matriks perbandingan runtime.
- [ ] **S03.** Konfirmasi Ollama ke tim; catat versi runtime; perbarui langkah deployment di notebook Bagian 4. **Hasil:** runtime disetujui.

| | |
|---|---|
| **Output** | Runtime disetujui + laporan kompatibilitas artefak. |
| **Acceptance criteria** | Keputusan runtime disetujui sebelum implementasi. |
| **Dependensi** | M2-T05-S02 selesai (artefak model diterima). |

## M3-T02 — Persiapan model untuk runtime lokal

Task checklist berurutan

- [ ] **S01.** Instal Ollama via [ollama.com](https://ollama.com); periksa versi + status instalasi; pastikan RAM/VRAM/ruang disk cukup; dokumentasikan langkah di notebook. **Hasil:** runtime siap.
- [ ] **S02.** Periksa apakah artefak sudah GGUF; jika belum, konversi dengan `llama.cpp` (`convert-hf-to-gguf.py`); verifikasi hasil dapat dimuat. **Hasil:** artefak format didukung.
- [ ] **S03.** Evaluasi kebutuhan kuantisasi; `TECH_STACK.md` menetapkan **q4_K_M** untuk demo; diskusikan trade-off ukuran/kecepatan/kualitas dengan Anggota 2, termasuk perbandingan cepat vs fp16; catat konfigurasi + hasil aktual. **Hasil:** artefak terkuantisasi bila perlu.
- [ ] **S04.** Daftarkan model ke Ollama dengan `Modelfile` (template prompt, system message, parameter); jalankan `ollama create` lalu `ollama run` dengan prompt sederhana; catat error + resource. **Hasil:** model terdaftar + dapat dipanggil.
- [ ] **S05.** Jalankan beberapa prompt uji edukasi politik; periksa waktu respons + stabilitas; bandingkan dengan baseline vs fine-tuned; serahkan ke Anggota 4. **Hasil:** laporan smoke test inference lokal.

| | |
|---|---|
| **Output** | Model terpasang di Ollama; inference lokal stabil. |
| **Acceptance criteria** | Runtime menghasilkan respons tanpa error kritis; inference stabil untuk skenario demo. |
| **Dependensi** | M3-T01 selesai + artefak model diterima. |

## M3-T03 — Pembuatan demo chatbot lokal

Task checklist berurutan

- [ ] **S01.** Tetapkan demo minimum sebagai backend **FastAPI `/chat`** yang akan dipakai adapter Telegram (M3-T04); definisikan kontrak request/response, input/output, dan batasan interaksi; minta persetujuan sebelum menambah UI kompleks. **Hasil:** spesifikasi demo minimum + kontrak `/chat`.
- [ ] **S02.** Implementasikan pemanggilan model via Ollama API (`http://localhost:11434/api/generate`) dari endpoint `/chat`; tangani input kosong + error koneksi; pastikan respons kembali ke pengguna; jangan tulis credential di notebook. **Hasil:** endpoint `/chat` terhubung ke model.
- [ ] **S03.** Tentukan kebutuhan memory percakapan; batasi panjang konteks sesuai kemampuan model; tangani reset percakapan; dokumentasikan keterbatasan memory. **Hasil:** demo dengan pengelolaan konteks dasar.
- [ ] **S04.** Jalankan alur input→respons; uji pertanyaan edukasi politik mencakup 4 modul; uji error runtime + input tidak valid; catat hasil + screenshot bila perlu. **Hasil:** demo lokal + catatan pengujian.

| | |
|---|---|
| **Output** | Demo lokal yang dapat dijalankan ulang sesuai instruksi notebook. |
| **Acceptance criteria** | Demo dapat dijalankan; alur input→respons berfungsi. |
| **Dependensi** | M3-T02 selesai. |

## M3-T04 — Integrasi chatbot Telegram (BotFather)

Task checklist berurutan

- [ ] **S01.** Buat bot melalui **@BotFather** (`/newbot`), tentukan nama + username bot, simpan token di `.env` lokal/secret environment (jangan commit), verifikasi token dengan `getMe` tanpa mencetak nilainya; catat dependency adapter Telegram. **Hasil:** bot Telegram aktif + konfigurasi token aman.
- [ ] **S02.** Implementasikan adapter Telegram (long polling untuk demo lokal; webhook opsional bila demo dipublikasikan) yang meneruskan pesan ke backend FastAPI `/chat` dan mengembalikan jawaban; tangani `/start`, `/reset`, input kosong, error koneksi, timeout, dan rate limit. **Hasil:** adapter bot terhubung ke backend/model.
- [ ] **S03.** Uji alur kirim-terima end-to-end untuk pertanyaan 4 modul, input tidak valid, `/start`, dan `/reset`; catat hasil + screenshot/log yang sudah disanitasi; pastikan token tidak muncul di log/notebook/Git. **Hasil:** prototipe Telegram teruji.
- [ ] **S04.** Dokumentasikan langkah BotFather, variabel environment, cara menjalankan bot + backend + Ollama, batasan (bot aktif hanya saat host berjalan, privasi chat, rate limit), dan handoff ke Anggota 4. **Hasil:** dokumentasi setup + handoff Telegram.

| | |
|---|---|
| **Output** | Chatbot Telegram yang terhubung ke backend/model lokal + dokumentasi setup. |
| **Acceptance criteria** | Alur kirim-terima berfungsi end-to-end; token/secret tidak terekspos; langkah setup dapat dijalankan ulang. |
| **Dependensi** | M3-T03 selesai + token bot dari BotFather tersedia. |

> **Catatan:** Kanal final adalah **Telegram Bot via @BotFather**.. M3-T04 adalah bagian dari scope final demo produk, tetapi bot Telegram tidak menggantikan bukti teknis dataset + fine-tuning + evaluasi + deployment lokal (`PROJECT_CONTEXT.md` §9).

---

# Anggota 4 — Technical Writer & QA Engineer

- **Anggota:** Muhammad Raihan Fahrifi
- **Tanggung jawab:** menyusun metode evaluasi, menguji base model dan fine-tuned model, menjaga kualitas jawaban, serta memastikan notebook dan tutorial dapat direplikasi.
- **Bagian notebook:** `Bagian 4 — M4: Evaluasi test split dan ringkasan`; melakukan review seluruh bagian.
- **Referensi wajib:** `docs/AI_RULES.md`, `docs/TECH_STACK.md` (Bagian 10), `docs/PROJECT_CONTEXT.md` (Bagian 8).

## M4-T01 — Perencanaan evaluasi dan test case

Task checklist berurutan

- [ ] **S01.** Turunkan tujuan produk jadi dimensi evaluasi: factuality, relevansi, kejelasan bahasa, kelengkapan, netralitas/nonpartisan, penanganan ketidakpastian (`AI_RULES.md` §9, `TECH_STACK.md` §10). Bedakan penilaian faktual dari gaya bahasa. Ajukan ke tim. **Hasil:** daftar dimensi evaluasi disetujui.
- [ ] **S02.** Susun test case mencakup 4 fokus literasi politik + literasi informasi: pertanyaan sederhana, kontekstual, dan yang butuh pengakuan ketidakpastian; sertakan kasus uji netralitas + potensi halusinasi; catat sumber pembanding untuk pertanyaan faktual. **Hasil:** kumpulan test case.
- [ ] **S03.** Definisikan skala (misal 1–5) + kriteria tiap dimensi; beri contoh respons memenuhi + tidak memenuhi; tentukan cara skor + menangani jawaban tak terverifikasi; hindari skor tanpa definisi operasional. **Hasil:** rubrik evaluasi.
- [ ] **S04.** Tentukan cara menjalankan test set + menyimpan output (format + lokasi file); diskusikan ambang penerimaan dengan tim; tentukan prosedur review manual (penilai + penanganan perbedaan); catat keterbatasan evaluasi. **Hasil:** protokol evaluasi disetujui.

| | |
|---|---|
| **Output** | Protokol evaluasi disetujui (dimensi, test case, rubrik, ambang). |
| **Acceptance criteria** | Prosedur + ambang disetujui sebelum hasil dinilai. |
| **Dependensi** | Tidak ada (paralel). |

---

## M4-T02 — Evaluasi base model sebelum fine-tuning

Task checklist berurutan

- [ ] **S01.** Pastikan versi Qwen2.5-3B-Instruct (revisi HF) + konfigurasi tercatat; test case + prompt template tetap; tetapkan parameter inference (temperature, max_tokens); koordinasikan eksekusi dengan Anggota 2. **Hasil:** konfigurasi baseline tetap.
- [ ] **S02.** Jalankan/terima output baseline dari Anggota 2; nilai setiap output dengan rubrik sama; catat kesalahan faktual, jawaban tak relevan, bias, ketidakpastian tak ditangani; simpan bukti (prompt + respons + skor). **Hasil:** hasil penilaian base model.
- [ ] **S03.** Rekap skor per dimensi + topik; rangkum kekuatan + kelemahan; identifikasi area perlu perhatian setelah fine-tuning; masukkan metode + keterbatasan. **Hasil:** laporan baseline.

| | |
|---|---|
| **Output** | Laporan baseline untuk pembanding pasca-fine-tuning. |
| **Acceptance criteria** | Semua penilaian memiliki bukti + alasan. |
| **Dependensi** | M4-T01 + M2-T02 selesai. |

---

## M4-T03 — Evaluasi fine-tuned model dan perbandingan

Task checklist berurutan

- [ ] **S01.** Gunakan test case, prompt, parameter inference sama dengan baseline sejauh memungkinkan; catat versi model fine-tuned (checkpoint/adapter); simpan semua output aktual; catat perubahan kondisi pengujian. **Hasil:** hasil inference fine-tuned model.
- [ ] **S02.** Terapkan rubrik sama; nilai berdasar bukti + sumber; identifikasi kesalahan baru / perilaku memburuk; catat jawaban perlu perbaikan. **Hasil:** hasil penilaian fine-tuned model.
- [ ] **S03.** Bandingkan skor per dimensi + kategori; tampilkan contoh output yang berubah (side-by-side); jelaskan peningkatan/penurunan/tidak berubah; **jangan** klaim peningkatan bila hasil tak mendukung. **Hasil:** tabel + analisis perbandingan.
- [ ] **S04.** Kelompokkan kesalahan berdasar pola (misal halusinasi modul 3, terlalu teknis modul 2); telusuri penyebab bersama Anggota 1 & 2; ajukan perbaikan dataset/training/prompt; dapatkan persetujuan sebelum perubahan scope. **Hasil:** daftar temuan + rekomendasi.

| | |
|---|---|
| **Output** | Tabel perbandingan, analisis, rekomendasi perbaikan. |
| **Acceptance criteria** | Kesimpulan sesuai data evaluasi aktual; rekomendasi memiliki bukti + prioritas. |
| **Dependensi** | M2-T05 selesai. |

---

## M4-T04 — QA sistem, notebook, dan dokumentasi akhir

Task checklist berurutan

- [ ] **S01.** Periksa jawaban tentang konsep politik/pemerintahan; periksa potensi bias partisan atau ajakan memilih; periksa klaim faktual + kecocokan sumber/tanggal; catat respons perlu perbaikan. **Hasil:** laporan QA konten.
- [ ] **S02.** Restart kernel + jalankan notebook dari atas ke bawah pada environment terdokumentasi; periksa urutan Markdown/Code Cell, path, dependency, file input; catat sel gagal / butuh prasyarat. **Hasil:** hasil pengujian notebook end-to-end.
- [ ] **S03.** Periksa tiap tahap menjelaskan tujuan + alasan; kode diberi penjelasan cukup; screenshot/grafik/tabel bila dipakai; pastikan hasil dari eksekusi aktual. **Hasil:** checklist kualitas tutorial.
- [ ] **S04.** Kumpulkan hasil Anggota 1, 2, 3; lengkapi Bagian 4 notebook dengan hasil aktual; tulis keterbatasan + instruksi replikasi; periksa konsistensi laporan dengan notebook. **Hasil:** Bagian 4 notebook + laporan akhir QA.
- [ ] **S05.** Dokumentasikan alur **satu branch bersama** (`master`/`main`, dilarang branch per Sub-issue); `git pull` sebelum menyunting; clear output sebelum commit (`jupyter nbconvert --clear-output --inplace`); commit pesan menyebut kode Subtask + push; wajib review minimal satu anggota lain; prosedur penyelamatan konflik notebook; salin ringkasan ke `AGENTS.md`. **Hasil:** dokumen alur integrasi Git + ringkasan di `AGENTS.md`.

| | |
|---|---|
| **Output** | Bagian 4 notebook, laporan akhir QA, dokumen alur integrasi Git. |
| **Acceptance criteria** | Notebook dapat direplikasi; hasil konsisten dengan artefak proyek. |
| **Dependensi** | M4-T03 selesai + seluruh bagian notebook selesai. |

---

# Peta dependensi antaranggota

| Tahap | Penanggung jawab | Bergantung pada |
|---|---|---|
| Akuisisi dataset | Anggota 1 | Sumber sudah final (`DATASET_CARD.md`) |
| Ekstraksi & pembersihan | Anggota 1 | Akuisisi selesai |
| Transformasi QA | Anggota 1 | Pembersihan selesai + skema disetujui Anggota 2 |
| Split & handoff | Anggota 1 | QA tervalidasi + aturan split disetujui |
| Pemeriksaan hardware & base model | Anggota 2 | Tidak ada (paralel dengan dataset) |
| Environment & baseline | Anggota 2 | Hardware & base model selesai |
| Konfigurasi fine-tuning | Anggota 2 | Dataset final (M1-T04) + baseline selesai |
| Pelaksanaan fine-tuning | Anggota 2 | Konfigurasi disetujui |
| Verifikasi & handoff model | Anggota 2 | Training selesai |
| Evaluasi baseline | Anggota 4 bersama Anggota 2 | Test case siap + baseline model siap |
| Evaluasi fine-tuned | Anggota 4 | Model hasil fine-tuning (M2-T05) |
| Deployment lokal | Anggota 3 | Artefak model dari Anggota 2 |
| Demo lokal | Anggota 3 | Model terpasang di Ollama |
| Integrasi Telegram (BotFather) | Anggota 3 | Demo lokal stabil + token bot tersedia |
| QA dan tutorial akhir | Anggota 4 | Semua bagian notebook selesai |

# Pemetaan ke notebook utama

| Bagian | Judul | Penanggung jawab utama | Reviewer/kontributor |
|---|---|---|---|
| 0 | Informasi Proyek dan Reproducibility | Anggota 4 | Seluruh anggota |
| 1 | Persiapan Dataset | Anggota 1 | Anggota 4 |
| 2 | Persiapan Environment dan Pemeriksaan Hardware | Anggota 2 | Anggota 3 |
| 3 | Fine-Tuning Local LLM | Anggota 2 | Anggota 1 dan 4 |
| 4 | Deployment dan Demo Lokal | Anggota 3 | Anggota 2 dan 4 |
| 5 | Evaluasi Model | Anggota 4 | Anggota 2 |
| 6 | Hasil Akhir, Perbandingan, dan Replikasi | Anggota 4 | Seluruh anggota |