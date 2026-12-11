# Nalar Warga

**Asisten Edukasi Literasi Politik Berbasis Local LLM**  
Tagline: *Pahami Politik. Pahami Kehidupan.*

## Tujuan repository

Repository ini menyiapkan satu notebook utama sebagai tutorial end-to-end proyek fine-tuning Local LLM untuk edukasi literasi politik masyarakat. Pengerjaan dilakukan bertahap oleh empat anggota dan dikelola melalui GitHub.

## Mulai dari sini

1. Buka repository ini di VS Code.
2. Baca `docs/PROJECT_CONTEXT.md` sampai selesai.
3. Baca `AGENTS.md`, `docs/TEAM_TASKS.md`, `docs/PRD.md`, `docs/TECH_STACK.md`, `docs/AI_RULES.md`, dan `docs/DATASET_CARD.md`.
4. Isi konfigurasi lokal dari `.kilo/member.local.example.json` menjadi `.kilo/member.local.json`.
5. Buka `docs/TEAM_TASKS.md`, pilih satu Subtask yang ditugaskan, lalu salin **Planning Prompt** dari bagian [Template Prompt](#template-prompt) di bawah. Setelah rencana disetujui, jalankan **Execution Prompt** untuk Subtask yang sama. Satu siklus prompt hanya untuk satu Subtask.
6. Jalankan `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` secara bertahap setelah bagian terkait siap. Seluruh anggota berkontribusi pada **satu branch bersama** secara bergiliran — lihat [Proses penulisan bersama](#proses-penulisan-bersama).

## Tech stack final

| Aspek | Keputusan |
|---|---|
| Format output utama | Notebook `.ipynb` (satu notebook) |
| Version control | Git, **satu branch bersama**, pengerjaan saling menunggu bergiliran |
| Base LLM | Qwen2.5-3B-Instruct |
| Fine-tuning | Unsloth + QLoRA (4-bit NF4 + adapter LoRA) |
| Inference & deployment | Ollama + model GGUF terkuantisasi |
| Knowledge retrieval (RAG) | Retrieval-lite 5.000 QA (TF-IDF) untuk demo; LlamaIndex opsi pasca-evaluasi |
| Kanal | Telegram Bot via @BotFather (final) |
| Visualisasi | Grafik (matplotlib) dan catatan hasil langsung di notebook |
| Target dataset | Satu JSONL hasil kurasi, 300–500 pasangan QA tervalidasi (4 modul + literasi informasi) |

Detail dan alasan: `docs/TECH_STACK.md`.

Kanal demo final adalah **Telegram Bot** yang dibuat melalui **@BotFather**. Token bot hanya disimpan di `.env` lokal/secret environment dan tidak boleh ditulis di notebook, log, atau Git.


## Perilaku jawaban chatbot

- Jawaban umum mengikuti panduan sederhana, netral, dan edukatif; format **Inti → Analogi → Proses → Contoh → Batas** belum diwajibkan di prompt final.
- Backend melakukan retrieval 5.000 QA dari `data/processed_grounded/*.jsonl` (format + sitasi) untuk grounding + sitasi; sumber hanya ditampilkan jika URL-nya http(s).
- Pertanyaan tentang pejabat/fakta terkini **tidak ditebak**; diarahkan ke sumber resmi.
- Pertanyaan frekuensi/angka diberi peringatan data dan penjelasan konsep.
- Fakta bertanggal/RAG dokumen eksternal opsional; retrieval-lite 5.000 QA (`data/processed_grounded/*.jsonl`) dipakai backend untuk grounding + sitasi (`qa_index=5000`), sedangkan `current_facts.json`/`rag_docs.jsonl` belum tersedia (`facts=0`, `knowledge=0`).
- Model runtime: Modelfile menulis `PARAMETER num_gpu 0` **hanya di Windows** (Vulkan lokal berhenti di tengah generasi: `ggml_vulkan: device lost on Vulkan0` → Ollama HTTP 500). Di Linux/Kaggle parameter itu tidak ditulis, sehingga Ollama memakai GPU (CUDA) otomatis.
- Backend membuang baris `Batas:`/`Sumber:` yang ditulis model; sitasi hanya ditempel dari hasil retrieval. Jalur fallback mengembalikan jawaban dataset tanpa menggandakan `Inti:` atau blok sitasi.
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

`notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` adalah notebook utama yang berisi tutorial dari persiapan dataset sampai deployment dan demo. Seluruh kode M1–M3 berada di dalam notebook (dapat dijalankan di Colab/Kaggle GPU); artefak hasil ditulis ke `outputs/`. Sel yang prasyaratnya belum tersedia mencetak `SKIP`, bukan berhenti dengan error.

## Struktur ringkas

```text
nalar-warga/
├── AGENTS.md
├── README.md
├── member.local.example.json
├── requirements.txt
├── docs/
│   ├── PROJECT_CONTEXT.md
│   ├── TEAM_TASKS.md
│   ├── PRD.md
│   ├── TECH_STACK.md
│   ├── AI_RULES.md
│   ├── DATASET_CARD.md
│   └── ai-logs/{raw,reports}/
├── notebooks/
│   └── NALAR_WARGA_LOCAL_LLM.ipynb
└── data/
    ├── processed/{train,validation,test}.{jsonl,csv}
    └── interim/ocr/*.txt
```

## Instalasi dasar

### Prasyarat

| Tool | Versi minimal yang diuji | Keterangan |
|---|---|---|
| Git | 2.40+ | untuk clone, branch, dan PR |
| Python | 3.11+ (teruji di 3.14) | jangan pakai versi EOL |
| Node.js + npm | Node 20+ (teruji di 24) | hanya untuk plugin AI logger di `.kilo/` |
| VS Code | terbaru | dengan extension Python + Jupyter |

### 1. Clone repository

```bash
git clone https://github.com/fahritech04/testing.git nalar-warga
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

`requirements.txt` mencakup: `jupyterlab`, `notebook`, `ipykernel`, `nbformat`, `pandas`, `python-dotenv`, `pytest`, `matplotlib`, `numpy`.

> Dependensi training/RAG (`unsloth`, `llama-index`, `transformers`, `bitsandbytes`, dll.) dipasang pada tahap environment/fine-tuning yang sesuai — jangan dipasang dulu sebelum tahap tersebut dimulai. Deployment memakai **Ollama** di luar `pip` (instal via [ollama.com](https://ollama.com), lalu `ollama create` untuk model GGUF hasil ekspor).

### 4. Daftarkan kernel Jupyter

```bash
python -m ipykernel install --user --name nalar-warga --display-name "Python (Nalar Warga)"
```

### 5. Isi konfigurasi identitas anggota

```bash
# Windows PowerShell:
Copy-Item .kilo/member.local.example.json .kilo/member.local.json
# macOS/Linux:
cp .kilo/member.local.example.json .kilo/member.local.json
```

Lalu edit `.kilo/member.local.json`:

```json
{
  "member_id": "nama-5DigitNimTerakhir"
}
```

Ganti `nama-5DigitNimTerakhir` dengan ID Anda sendiri (contoh: `budi-24001`). File ini **tidak ikut ter-commit** (sudah di-ignore). ID ini dipakai plugin AI logger untuk memberi label log sesi per anggota di `docs/ai-logs/`.

### 6. Pasang plugin AI logger (opsional, untuk pencatatan sesi Kilo)

Hanya perlu jika Anda memakai Kilo Code dan ingin sesi tercatat di `docs/ai-logs/`:

```bash
cd .kilo
npm install
cd ..
```

Plugin `.kilo/plugin/nalar-warga-logger.ts` akan otomatis aktif saat Kilo Code berjalan di repository ini. Tanpa langkah ini, pekerjaan notebook tetap bisa dilanjutkan.

### 7. Uji cepat

```bash
pytest
jupyter lab
```

Buka `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`, pilih kernel **Python (Nalar Warga)**, lalu jalankan sel 0.2–0.4 dan `Run All` (Kaggle/Colab GPU). Sel training/eval membutuhkan GPU; tanpa GPU sel mencetak `SKIP`.

## Status dataset

Sumber dataset sudah disepakati tim: dokumen resmi KPU, Bawaslu, BPIP, DPR, JDIH BPK, SIKD-APBD (bahan utama QA custom **modul 1/3/4**; modul 2 dihapus dari scope); IndoMMLU Civics/PKN (tunda sampai lisensi jelas); Indonesian Legal Reasoning & Instruction QA (CC BY 4.0, bagian relevan & tervalidasi). Target awal: satu JSONL berisi 300–500 pasangan QA tervalidasi; keputusan final tim: **5.000 pasangan QA** dengan metadata `topic`, `source_title`, `source_url`, `access_date` per baris. JSONL dipilih karena `messages` berupa array bersarang dan teks Indonesia/Unicode tidak perlu escaping kolom seperti pada CSV; format ini juga langsung dimuat pipeline Hugging Face/Unsloth.

**Status final per 2026-12-11 (dataset v5):** dataset berisi **5.000 pasangan QA** (train=4.000 / validation=500 / test=500), modul 1=3.939, modul 3=962, modul 4=99; **modul 2 dihapus dari scope**; 15 sumber; `human_reviewed=true` untuk seluruh baris (sesuai review tim). Dataset latih notebook: `data/processed_grounded` (`grounded-format-v1`: Inti/Batas + sitasi; 1.207 baris `time_sensitive`). Detail aktual ada di `data/processed_grounded/*.jsonl` dan notebook Bagian 1.

**Histori v3 (2026-12-03):** dataset berisi **423 pasangan QA** (train=336 / validation=39 / test=48), keempat modul terisi (Modul 1=143, Modul 2=138, Modul 3=107, Modul 4=35), 340 topik unik, 37 baris `time_sensitive`. Sumber: 14 PDF peraturan (10 PDF JDIH BPK + UUD 1945 + UU 7/2017 + UU 2/2011 + UU 2/2008), Buku Pintar Pemilu dan Demokrasi (KPU), dan 20 snapshot web resmi (KPU, DPR, Bawaslu, BPIP, JDIH BPK). Semua 15 PDF diekstrak via OCR ke `data/interim/ocr/*.txt` (1.494 halaman). PDF dan HTML mentah sudah dihapus setelah dataset dibekukan; yang tersisa adalah dataset final CSV/JSONL, teks OCR, dan artefak hasil run di `outputs/`. Validasi otomatis (skema, duplikasi, chat template, provenance, kebocoran split) berstatus **PASS** dengan 419 baris `valid` + 4 `flagged`, tetapi **human review belum dilakukan** (`human_reviewed=false`) sehingga dataset belum final. Adapter M2 yang ada masih hasil training pada pilot lama 20 baris dan **wajib dilatih ulang** pada dataset v3 (konfigurasi 252 langkah); training belum dijalankan di mesin ini. Rincian dan keterbatasan: `docs/DATASET_CARD.md`.

Dataset di-generate per tahap Sub-issue Anggota 1 melalui siklus Planning → persetujuan → Execution. Jangan mengunduh di luar sumber yang disepakati, scraping/crawling tanpa persetujuan, membuat data sintetis, split tak terkontrol, atau fine-tuning sebelum dataset final tersedia.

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
5. Output konkret pada setiap langkah, termasuk artefak final beserta folder tujuannya (`data/processed/` untuk dataset final, `data/interim/ocr/` untuk teks OCR) sesuai kolom Output Subtask di `docs/TEAM_TASKS.md`.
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
- Simpan artefak hasil eksekusi di folder yang sudah disepakati: dataset final di `data/processed/` dan teks OCR di `data/interim/ocr/`; folder raw/scripts/outputs sudah dihapus pada cleanup akhir. Jangan menaruh artefak di lokasi lain.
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
