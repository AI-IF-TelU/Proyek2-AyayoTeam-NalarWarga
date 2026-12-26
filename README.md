# Nalar Warga

**Asisten Edukasi Literasi Politik Berbasis Local LLM**  
Tagline: *Pahami Politik. Pahami Kehidupan.*

## Info Deployment (Publik)

Kanal demo publik: **Telegram Bot** — [@NalarWarga_bot](https://t.me/NalarWarga_bot) (dibuat via @BotFather).

> **Catatan:** bot **tidak di-hosting di server publik**; backend FastAPI (`http://127.0.0.1:8000`), Ollama, dan adapter Telegram (`backend/telegram_adapter.py`, long polling) dijalankan **manual** di mesin host. Bot hanya merespons saat host, backend, dan Ollama sedang berjalan.

| Komponen | Alamat / Cara menjalankan |
|---|---|
| Telegram Bot (publik) | https://t.me/NalarWarga_bot |
| Backend FastAPI | `uvicorn backend.chat_api:app --host 127.0.0.1 --port 8000` (lokal) |
| Runtime model | Ollama + model GGUF terkuantisasi (`nalar-warga`) |
| Runbook | [`docs/TELEGRAM_SETUP.md`](docs/TELEGRAM_SETUP.md) |

## Dokumen Laporan

Semua dokumen laporan ada di folder [`dokumen/`](dokumen/).

| Dokumen | File | Halaman |
|---|---|---|
| Laporan Utama — Tutorial Replikasi | [`01_Laporan_Utama_Tutorial_Replikasi.pdf`](dokumen/01_Laporan_Utama_Tutorial_Replikasi.pdf) | 16 |
| Laporan QA dan Evaluasi Model | [`02_Laporan_QA_dan_Evaluasi_Model.pdf`](dokumen/02_Laporan_QA_dan_Evaluasi_Model.pdf) | 19 |
| User Manual Book | [`03_User_Manual_Book.pdf`](dokumen/03_User_Manual_Book.pdf) | 9 |
| Developer Documentation | [`04_Developer_Documentation.pdf`](dokumen/04_Developer_Documentation.pdf) | 24 |
| Chat Bot Awal2 Telegram | [`Chat Bot Awal2 Telegram.pdf`](dokumen/Chat%20Bot%20Awal2%20Telegram.pdf) | 8 |

## Slide Presentasi

- **PDF:** [`dokumen/Nalar-Warga-slides.pdf`](dokumen/Nalar-Warga-slides.pdf) (28 halaman)
- **PPTX:** [`dokumen/Nalar-Warga-slides.pptx`](dokumen/Nalar-Warga-slides.pptx)
- **Link publik:** https://bit.ly/SlidePresentasiNalarWarga

## Link URL

##### Slide Presentasi : https://bit.ly/SlidePresentasiNalarWarga
##### NalarWargaBot : https://t.me/NalarWarga_bot

## Media promosi

![Pamflet promosi Nalar Warga — Pahami Politik. Pahami Kehidupan.](assets/pamflet-promosi.png)

## Bukti UAT

Tangkapan layar User Acceptance Test (UAT) tiap anggota. Geser tabel ke kiri/kanan bila layar sempit.

| Dzaki | Fahri | Firdaus | Rafa |
|---|---|---|---|
| <img src="uat_dzaki.jpeg" alt="UAT Dzaki" width="200"> | <img src="uat_fahri.jpg" alt="UAT Fahri" width="200"> | <img src="uat_firdaus.jpeg" alt="UAT Firdaus" width="200"> | <img src="uat_rafa.jpeg" alt="UAT Rafa" width="200"> |

## Tujuan repository

Repository ini menyiapkan satu notebook utama sebagai tutorial end-to-end proyek fine-tuning Local LLM untuk edukasi literasi politik masyarakat. Pengerjaan dilakukan bertahap oleh empat anggota dan dikelola melalui GitHub.

## Pembagian tugas

Empat anggota mengerjakan **satu branch bersama** secara bergiliran. Langkah detail, dependensi, dan acceptance criteria setiap Subtask ada di `docs/TEAM_TASKS.md`.

| Anggota | Peran | Fokus notebook | Bagian notebook | Parent Task |
|---|---|---|---|---|
| Rafa Suryaputra | Data Engineer & Preparation Specialist | Dataset: audit sumber/OCR, knowledge base, QA, validasi, split | Bagian 1 — M1: Dataset v2.1 | M1-T01 … M1-T04 |
| Dzaki Alwan Firjatullah | ML / Fine-Tuning Engineer | Environment, QLoRA, training, evaluasi loss | Bagian 2 — M2: Environment dan Fine-Tuning QLoRA | M2-T01 … M2-T05 |
| Firdaus Akbar Amrullah | Deployment & Integration Specialist | Deployment: GGUF, Ollama, backend FastAPI, Telegram | Bagian 3 — M3: Deployment Lokal (GGUF → Ollama → Telegram) | M3-T01 … M3-T04 |
| Muhammad Raihan Fahrifi | Technical Writer & QA Engineer | Evaluasi base vs fine-tuned, ringkasan | Bagian 4 — M4: Evaluasi test split dan ringkasan | M4-T01 … M4-T04 |

## Tech stack final

| Aspek | Keputusan |
|---|---|
| Format output utama | Notebook `.ipynb`: satu notebook utama + salinan notebook hasil eksekusi (dengan output) |
| Version control | Git, **satu branch bersama**, pengerjaan saling menunggu bergiliran |
| Base LLM | Qwen2.5-3B-Instruct |
| Fine-tuning | Unsloth + QLoRA (4-bit NF4 + adapter LoRA) |
| Inference & deployment | Ollama + model GGUF terkuantisasi |
| Knowledge retrieval (RAG) | Hybrid retrieval: `multilingual-e5-small` + BM25 + RRF (implementasi sendiri, tanpa LlamaIndex) |
| Kanal | Telegram Bot via @BotFather (final) |
| Visualisasi | Grafik (matplotlib) dan catatan hasil langsung di notebook |
| Dataset final (v2.1) | Satu JSONL: **236 QA tervalidasi** (modul 1 = 118, 3 = 118, 4 = 0), split 188/24/24, `evidence` + metadata halaman |

Detail dan alasan: `docs/TECH_STACK.md`.

Kanal demo final adalah **Telegram Bot** yang dibuat melalui **@BotFather**. Token bot hanya disimpan di `.env` lokal/secret environment dan tidak boleh ditulis di notebook, log, atau Git.


## Perilaku jawaban chatbot

- Jawaban mengikuti kontrak `backend/prompts.py`: tidak ada format wajib, tanpa label `Inti:`/`Batas:`/`Sumber:`; panjang menyesuaikan pertanyaan.
- Backend memakai **hybrid retrieval** (`multilingual-e5-small` + BM25 + RRF) dari `data/kb/kb_eval.jsonl` (default; tanpa chunk test) dan menempelkan sitasi dari metadata chunk: satu label per judul dengan halaman digabung (`judul, hlm. 3-5, 9`), maksimal tiga label.
- Pertanyaan tentang pejabat/fakta terkini **tidak ditebak**; diarahkan ke sumber resmi.
- Pertanyaan frekuensi/angka diberi peringatan data dan penjelasan konsep.
- Fakta bertanggal dibaca dari `data/current_facts.json` bila ada; tanpa file itu, caveat yang berlaku. Tidak ada fallback ke jawaban dataset saat model gagal.
- Model runtime: Modelfile menulis `PARAMETER num_gpu 0` **hanya di Windows** (Vulkan lokal berhenti di tengah generasi: `ggml_vulkan: device lost on Vulkan0` → Ollama HTTP 500). Di Linux/Kaggle parameter itu tidak ditulis, sehingga Ollama memakai GPU (CUDA) otomatis.
- `_clean_reply()` membuang escape ANSI dan footer `Sumber:` yang ditulis model sendiri; label `Batas:` dibiarkan. Sitasi resmi ditempel backend (`Sumber: … .`), sedangkan riwayat sesi menyimpan jawaban model tanpa footer itu.
- Perintah Telegram mengikuti `backend/telegram_adapter.py`: `/start`, `/help` (alias `/bantuan`), `/reset`; pesan lebih dari 2.000 karakter ditolak, dan bot mengirim indikator typing selama backend memproses.
- Runbook Telegram: `docs/TELEGRAM_SETUP.md`.
- Evaluasi base vs fine-tuned ada di Bagian 4 notebook; skor rubrik diisi manual dari output aktual.

## Proses penulisan bersama

Seluruh anggota mengerjakan **satu branch yang sama** (`master`/`main`) dan **saling menunggu**: hanya satu Subtask aktif pada satu waktu.

1. Ambil Subtask berikutnya dari `docs/TEAM_TASKS.md` hanya setelah Subtask sebelumnya selesai, diuji, dan Dicatat di notebook.
2. Lakukan siklus Planning → persetujuan manusia → Execution untuk **satu Subtask**.
3. Sebelum menyunting, `git pull` (atau `git fetch && git rebase origin/master`) agar sinkron dengan rekan tim.
4. Sunting **hanya bagian notebook yang menjadi tanggung jawab Anda** sesuai peta bagian; jangan menimpa bagian orang lain.
5. Commit dengan pesan yang menyebut kode Subtask, lalu push ke branch yang sama. Tidak ada branch per Subtask dan tidak ada PR antar anggota untuk notebook.
6. Anggota berikutnya menarik perubahan Anda sebelum mulai menyunting.

Aturan lengkap ada di `AGENTS.md` bagian 5.

## Output utama

`notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` adalah notebook utama yang berisi tutorial dari persiapan dataset sampai deployment dan demo. `notebooks/output-nalar-warga.ipynb` adalah **salinan notebook yang dijalankan** (Kaggle) lengkap dengan output sel (konfigurasi `GEN_LIMIT=350`, batas 5,5 jam) sebagai bukti hasil. Notebook utama tetap satu-satunya yang disunting untuk tutorial; salinan final hanya diperbarui saat run ulang. Seluruh kode M1–M3 berada di dalam notebook (dapat dijalankan di Kaggle GPU); artefak hasil ditulis ke `outputs/`. Sel yang prasyaratnya belum tersedia mencetak `SKIP`, bukan berhenti dengan error.

## Struktur ringkas

```text
nalar-warga/
├── AGENTS.md
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt              # dependensi dasar notebook
├── assets/
│   ├── pamflet-promosi.png       # pamflet promosi (dipakai di README)
│   └── pahami-politik-pahami-kehidupan.mp4  # video promosi looping
├── docs/
│   ├── PROJECT_CONTEXT.md
│   ├── TEAM_TASKS.md
│   ├── PRD.md
│   ├── TECH_STACK.md
│   ├── AI_RULES.md
│   ├── DATASET_CARD.md
│   ├── RUBRIK_EVALUASI.md        # rubrik penilaian jawaban
│   ├── TELEGRAM_SETUP.md         # runbook bot Telegram
│   ├── SOURCES.json
│   ├── prompt-log/               # log prompt Kilo (.md + .pdf + .jsonl)
│   └── omp-prompt-log/           # log prompt omp.sh (.md + .pdf + .jsonl)
├── notebooks/
│   ├── NALAR_WARGA_LOCAL_LLM.ipynb   # notebook utama (tutorial, tanpa output)
│   └── output-nalar-warga.ipynb      # salinan hasil run (dengan output)
├── backend/
│   ├── __init__.py
│   ├── chat_api.py
│   ├── retrieval.py              # hybrid e5-small + BM25 + RRF
│   ├── prompts.py                # ANSWER_CONTRACT tunggal
│   └── telegram_adapter.py
├── pipeline/                     # pipeline dataset v2.1 (CLI per tahap)
│   ├── sources.py                # sumber kanonis: judul, URL, modul, tanggal akses
│   ├── fetch_sources.py          # unduh + ekstrak 5 sumber baru ke ocr_v21
│   ├── ocr_clean.py              # normalisasi OCR + skor kualitas halaman
│   ├── audit_ocr.py              # audit OCR → outputs/reports/ocr_audit.json
│   ├── build_kb.py               # chunk per halaman, dedup, embeddings
│   ├── build_sft.py              # generate QA dengan teacher model
│   ├── validate_sft.py           # validator dataset QA
│   ├── review_dataset.py         # antrean review manusia → decisions.csv
│   ├── split_dataset.py          # split per modul, satu QA per chunk_id, stratifikasi
│   ├── validate_dataset.py       # validasi final split
│   ├── capture_qa.py             # bukti QA teknis → outputs/evidence/qa_*/
│   └── capture_uat.py            # bukti UAT → outputs/evidence/uat_*/
├── scripts/
│   ├── build_colab_bundle.py     # zip notebook + data untuk Colab/Kaggle
│   └── build_prompt_log.py       # gabung log prompt omp.sh/Kilo → .md + .pdf
├── tests/
│   ├── test_pipeline.py          # OCR, kualitas halaman, chunking, review
│   ├── test_split.py             # split tanpa kebocoran + stratifikasi jenis
│   ├── test_retrieval.py         # RRF, filter semantik, status tidak tersedia
│   └── test_backend.py           # kontrak jawaban, _clean_reply, label sitasi
├── data/
│   ├── sft_v21/{train,validation,test}.{jsonl,csv}
│   │   + manifest.json + source_manifest.json + rows_raw.jsonl
│   ├── kb/{kb_all,kb_eval}.jsonl + embeddings_*.npy + manifest.json
│   ├── interim/ocr/*.txt         # 15 sumber lama
│   └── interim/ocr_v21/*.txt     # 5 sumber baru
└── outputs/
    ├── model_final/              # adapter QLoRA + tokenizer (bobot di-ignore)
    ├── training/                 # training_results, analisis_loss, loss_curves, artifacts/
    ├── evaluation/               # evaluasi_test, evaluasi_systems, rubrik, skor per sistem
    ├── reports/                  # validasi dataset, audit OCR, inventaris sumber, rubrik
    ├── logs/                     # log tiap tahap pipeline
    └── evidence/                 # arsip QA + UAT (manifest SHA256, screenshot)
```

## Instalasi dasar

### Prasyarat

| Tool | Versi minimal yang diuji | Keterangan |
|---|---|---|
| Git | 2.40+ | untuk clone, branch, dan PR |
| Python | 3.11+ (teruji di 3.14) | jangan pakai versi EOL |
| VS Code | terbaru | dengan extension Python + Jupyter |

### 1. Clone repository

```bash
git clone https://github.com/AI-IF-TelU/Proyek2-AyayoTeam-NalarWarga.git nalar-warga
cd nalar-warga
```

### 2. Buat virtual environment Python

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
```

### 3. Pasang dependensi dasar notebook

```bash
pip install -r requirements.txt
```

`requirements.txt` mencakup: `jupyterlab`, `notebook`, `ipykernel`, `nbformat`, `pandas`, `python-dotenv`, `pytest`, `matplotlib`, `numpy`. Sisanya dipakai per tahap: `requirements-rag.txt` (retrieval hybrid, dipasang sel Bagian 4 **setelah** training) dan `requirements-runtime.txt` (backend + adapter Telegram + retrieval untuk paket deployment). Notebook memasang dependensi Colab/Kaggle sendiri di sel 0.1, tanpa membaca file requirements.

> Dependensi training/RAG (`unsloth`, `sentence-transformers`, `transformers`, `bitsandbytes`, dll.) dipasang pada tahap environment/fine-tuning yang sesuai — jangan dipasang dulu sebelum tahap tersebut dimulai. Deployment memakai **Ollama** di luar `pip` (instal via [ollama.com](https://ollama.com), lalu `ollama create` untuk model GGUF hasil ekspor).

### 4. Daftarkan kernel Jupyter

```bash
python -m ipykernel install --user --name nalar-warga --display-name "Python (Nalar Warga)"
```

### 5. Uji cepat

```bash
pytest
jupyter lab
```

Buka `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`, pilih kernel **Python (Nalar Warga)**, lalu jalankan dari sel **0.1 (Dependensi)** dan **0.3 (Setup proyek)** sampai sel terakhir, atau `Run All` di Colab/Kaggle GPU. Sel training/eval membutuhkan GPU; tanpa GPU sel mencetak `SKIP`.

## Status dataset

Sumber dataset sudah disepakati tim: dokumen resmi KPU, Bawaslu, BPIP, DPR, JDIH BPK, SIKD-APBD (bahan utama QA custom **modul 1/3/4**; modul 2 dihapus dari scope); IndoMMLU Civics/PKN (tunda sampai lisensi jelas); Indonesian Legal Reasoning & Instruction QA (CC BY 4.0, bagian relevan & tervalidasi). Target proyek: **300–500 pasangan QA tervalidasi** dengan metadata `topic`, `source_title`, `source_url`, `access_date` per baris. JSONL dipilih karena `messages` berupa array bersarang dan teks Indonesia/Unicode tidak perlu escaping kolom seperti pada CSV; format ini juga langsung dimuat pipeline Hugging Face/Unsloth.

**Status v2.1 — dataset final tersedia (run Kaggle 2026-12-14).** Angka diambil dari `data/sft_v21/manifest.json`, `outputs/reports/dataset_validation.json`, dan log `outputs/logs/`:

| Item | Aktual |
|---|---|
| Baris QA tervalidasi | **236** (modul 1 = 118, modul 3 = 118, modul 4 = **0**) |
| Split | train **188** / validation **24** / test **24** (satu QA per `chunk_id`, seed 42, stratifikasi 8 jenis pertanyaan) |
| Validator | 236/236 lolos; 0 kebocoran `chunk_id`; 0 frasa template |
| Review manusia | belum — semua baris `human_reviewed=false`, `review_status="auto_validated"` |
| Knowledge base | **5.844 chunk** dari **20 sumber** (modul 1 = 3.066, 3 = 1.965, 4 = 813); `kb_eval` 5.820 chunk setelah 24 chunk test dibuang |
| Target proyek | 300–500 baris → **belum tercapai** |

Generation pada `notebooks/output-nalar-warga.ipynb` memakai `GEN_LIMIT=350` (kuota 144/143/63) dan batas 5,5 jam. Dari 1.307 percobaan, 243 baris valid tertulis ke `rows_raw.jsonl` (acceptance 19%; alasan tolak terbanyak `evidence_bukan_kutipan`). Proses **berhenti karena batas waktu 5,5 jam** sebelum modul 4 disampling — modul 4 = 0 karena waktu habis, bukan karena chunk-nya habis. Dataset v3/v5 lama dan `data/processed*` sudah dihapus; selain 236 baris v2.1 tidak ada arsip dataset di repository.

**Training dan evaluasi (Kaggle GPU T4).** Training 188 baris / 24 validasi: 2 epoch, 94 langkah, train loss 1,3826, eval loss 1,5197 → 1,5440 sehingga early stop karena overfitting (`outputs/training/training_results.json`, `outputs/training/analisis_loss.json`, `outputs/training/loss_curves.png`). Evaluasi 24 baris test: skor base dan fine-tuned **identik** (token-F1 0,2721; ROUGE-L 0,2229; cosine 0,9023) — adapter tidak terbukti mengubah output pada run ini, jadi jangan diklaim sebagai peningkatan. Hybrid retrieval: token-F1 0,1646 / ROUGE-L 0,1379 / cosine 0,8838, dengan sitasi di 24/24 baris (`outputs/evaluation/evaluasi_test_summary.json`, `outputs/evaluation/evaluasi_systems.png`).

Dataset di-generate per tahap Sub-issue Anggota 1 melalui siklus Planning → persetujuan → Execution. Jangan mengunduh di luar sumber yang disepakati, scraping/crawling tanpa persetujuan, membuat data sintetis, split tak terkontrol, atau fine-tuning sebelum dataset final tersedia.

## Menjalankan di Kaggle (Run All)

Notebook memvalidasi `data/sft_v21`. Jika dataset belum ada dan GPU tersedia, sel **1.0** membangunnya
otomatis; jika tidak, sel 1.2–training/eval mencetak `SKIP`.


Default: `GEN_LIMIT = 300` → kuota 123/123/54 (300 baris). Plafon 4.313 chunk
(M1 3.066, M3 1.965, M4 813); `GEN_LIMIT = 0` memakai seluruh plafon.

## Template Prompt

Salin salah satu prompt di bawah sesuai tahap Subtask. Isi bagian `[...]` sebelum dipakai.

### Planning Prompt — Satu Subtask

```text
# PLANNING PROMPT — SATU SUBTASK

Bertindak sebagai Kilo Code AI Agent untuk proyek Nalar Warga.

## Target pekerjaan

- Parent Task: [M1-T01 / M2-T01 / M3-T01 / M4-T01]
- Subtask: [M1-T01-S01]

## Instruksi wajib

1. Baca penuh docs/PROJECT_CONTEXT.md.
2. Baca AGENTS.md, README.md, docs/TEAM_TASKS.md, dan docs/PRD.md, TECH_STACK.md, AI_RULES.md, DATASET_CARD.md.
3. Baca GitHub Parent Issue dan Sub-issue yang ditugaskan.
4. Temukan kode Subtask yang sama di docs/TEAM_TASKS.md; gunakan hanya langkah, output, dependensi, dan acceptance criteria untuk Subtask tersebut.
5. Baca file terkait yang perlu dipahami sebelum merencanakan perubahan.
6. Rencanakan satu Subtask saja. Jangan merencanakan atau mengerjakan seluruh Parent Task maupun Subtask berikutnya.
7. Jangan mengubah file, menjalankan implementasi, mengunduh data, atau mengeksekusi eksperimen pada tahap Planning.

## Hasil Planning

Buat rencana implementasi yang memuat:

1. Pemahaman tujuan dan batas scope Subtask.
2. Prasyarat dan status dependensi.
3. File/notebook yang akan dibuat atau diubah, termasuk perubahan pada `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` (Markdown penjelasan + Code Cell implementasi + hasil aktual) pada Bagian notebook yang menjadi tanggung jawab Subtask.
4. Langkah implementasi kecil, berurutan, dan dapat diperiksa.
5. Output konkret pada setiap langkah, termasuk artefak final beserta folder tujuannya (`data/sft_v21/` untuk dataset final, `data/interim/ocr/` untuk teks OCR) sesuai kolom Output Subtask di `docs/TEAM_TASKS.md`.
6. Risiko, asumsi, dan hal yang perlu dikonfirmasi.
7. Cara pengujian/validasi, termasuk cara memverifikasi artefak tersimpan di folder yang benar.
8. Acceptance criteria yang sama dengan GitHub Sub-issue.
9. Dampak terhadap notebook utama dan pekerjaan anggota lain.

Jika langkah pada GitHub Sub-issue berbeda dari docs/TEAM_TASKS.md, atau dependensi belum terpenuhi, laporkan konflik. Jangan memilih sendiri.

Berhenti setelah rencana untuk satu Subtask selesai. Tunggu review dan persetujuan manusia sebelum Execution.
```

### Execution Prompt — Satu Subtask yang Disetujui

```text
# EXECUTION PROMPT — SATU SUBTASK YANG DISETUJUI

Bertindak sebagai Kilo Code AI Agent untuk proyek Nalar Warga.

## Target pekerjaan

- Parent Task: [M1-T01 / M2-T01 / M3-T01 / M4-T01]
- Subtask: [M1-T01-S01]
- Planning yang telah disetujui: [LINK / PATH / TEMPEL RENCANA]

## Instruksi wajib

1. Baca penuh docs/PROJECT_CONTEXT.md.
2. Baca AGENTS.md, README.md, docs/TEAM_TASKS.md, dan docs/PRD.md, TECH_STACK.md, AI_RULES.md, DATASET_CARD.md.
3. Baca GitHub Parent Issue dan Sub-issue yang ditugaskan.
4. Baca rencana Planning yang telah disetujui.
5. Sebelum implementasi, verifikasi status dependensi: cek checklist `[x]` Subtask sebelumnya di docs/TEAM_TASKS.md, riwayat commit di branch (setelah `git pull`), dan isi notebook Bagian terkait. Jika artefak yang menjadi dependensi belum terlihat, hentikan dan laporkan; jangan berasumsi sudah selesai.
6. Pastikan kode Subtask, scope, daftar file, langkah, dependensi, dan acceptance criteria sama dengan rencana yang disetujui.
7. Jika rencana belum disetujui, dependensi belum selesai, atau ada konflik, jangan implementasi; laporkan.

## Batas eksekusi

- Kerjakan satu Subtask yang tercantum di atas saja.
- Ikuti langkah Planning sesuai urutan.
- Jangan mengerjakan Subtask berikutnya meskipun terlihat mudah atau berhubungan.
- Jangan mengubah file di luar scope tanpa persetujuan manusia.
- Jangan mengubah project context, pembagian tugas, atau keputusan yang sudah disepakati.
- Jangan mengarang data, sumber, output, atau hasil pengujian.
- Untuk notebook, tulis penjelasan Markdown sebelum Code Cell yang relevan, tambahkan Code Cell implementasi pada Bagian notebook milik Subtask, lalu isi hasil aktual setelah cell dijalankan.
- Simpan artefak hasil eksekusi di folder yang sudah disepakati: dataset final di `data/sft_v21/` dan teks OCR di `data/interim/ocr/`; folder raw sudah dihapus pada cleanup akhir. Jangan menaruh artefak di lokasi lain.
- Jangan mengedit notebook utama bersamaan dengan anggota lain.
- Patuhi pembatasan dataset pada AGENTS.md dan project context.
- Tulis pesan commit menyebut kode Subtask; sebelum commit, kosongkan output notebook (`jupyter nbconvert --clear-output --inplace`).
- Konfirmasi laporan akhir: file yang dibuat/diubah, langkah selesai/belum, hasil test (termasuk error), TODO/assumption/risiko, dan konfirmasi tidak ada pekerjaan di luar Subtask.

## Validasi dan laporan akhir

Setelah implementasi Subtask:

1. Jalankan pengujian yang relevan.
2. Periksa setiap acceptance criteria dari Sub-issue.
3. Laporkan file yang dibuat/diubah.
4. Laporkan langkah yang selesai dan yang belum.
5. Laporkan hasil test aktual, termasuk error.
6. Catat TODO, asumsi, dan risiko tersisa.
7. Konfirmasi bahwa tidak ada pekerjaan di luar Subtask.

Berhenti setelah satu Subtask selesai. Jangan otomatis melanjutkan ke Subtask berikutnya.
```
