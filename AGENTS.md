# AGENTS.md — Instruksi Kilo Code untuk Nalar Warga

## 1. Wajib baca sebelum bekerja

Sebelum menjawab atau mengubah file, baca:

1. `docs/PROJECT_CONTEXT.md` (context domain kanonis, wajib dibaca penuh).
2. `README.md`.
3. `docs/TEAM_TASKS.md`.
4. `docs/PRD.md`.
5. `docs/AI_RULES.md`.
6. `docs/DATASET_CARD.md`.
7. GitHub Issue/Sub-issue yang sedang ditugaskan.
8. Template prompt terkait di bagian `README.md`.

Jangan mengandalkan ringkasan percakapan jika file sumber tersedia. Jika context utama tidak ditemukan atau konflik antar dokumen mengubah scope, hentikan perubahan dan laporkan.

## 2. Tujuan dan output

Produk: **Nalar Warga**, chatbot edukasi literasi politik berbasis Local LLM.
Kanal demo final: **Telegram Bot** yang dibuat melalui **@BotFather**; token bot disimpan sebagai secret lokal (`.env`) dan tidak di-commit.
Output pembelajaran utama: satu notebook `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` yang dikembangkan step-by-step dari persiapan dataset sampai deployment dan demo.

## 3. Aturan kerja

- **Satu branch bersama:** seluruh anggota mengerjakan branch yang sama (`master`/`main`) dan saling menunggu bergiliran. Dilarang membuat branch per Sub-issue atau merge antar branch untuk notebook. Sebelum menyunting, sinkronkan (`git pull`) agar tidak menimpa pekerjaan anggota lain.
- Kerjakan hanya Issue/Sub-issue yang ditugaskan. Satu siklus Planning → persetujuan → Execution hanya untuk satu GitHub Sub-issue. Jangan mengerjakan seluruh Parent Task sekaligus.
- Temukan Subtask Code yang ditugaskan di `docs/TEAM_TASKS.md` dan ikuti langkah serta acceptance criteria pada Subtask tersebut.
- Jangan melanjutkan ke Subtask berikutnya sebelum Subtask saat ini selesai, diuji, dan dicatat di notebook.
- Setiap selesai Subtask: commit dengan pesan menyebut kode Subtask, lalu push ke branch bersama. Anggota berikutnya wajib `git pull` sebelum menyunting.
- Jalankan Planning Prompt terlebih dahulu. Jangan coding sebelum rencana direview dan disetujui manusia.
- Execution hanya boleh mengikuti rencana yang telah disetujui.
- Jangan mengubah scope, keputusan teknis/stack final (`docs/TECH_STACK.md`), keputusan produk, pembagian tugas, atau struktur utama tanpa persetujuan.
- Jangan mengarang hasil eksekusi, evaluasi, angka, sumber, atau keberhasilan test.
- Tandai asumsi dan TODO dengan jelas.
- Jangan menghapus atau menimpa pekerjaan anggota lain.
- Jangan menyimpan token, password, API key, atau data rahasia ke notebook, log, atau Git.
- Jelaskan kode yang tidak langsung jelas dengan komentar atau Markdown.
- Utamakan kode sederhana, readable, modular, dan DRY; jangan membuat abstraksi berlebihan.

## 4. Aturan dataset — keputusan sumber & metode final

Keputusan sumber, format, dan metode kurasi dataset **sudah final** (lihat `docs/TECH_STACK.md` bagian 6 dan `docs/DATASET_CARD.md`). Target: satu JSONL berisi 300–500 pasangan QA tervalidasi dengan metadata `topic`, `source_title`, `source_url`, `access_date`.

Dataset di-*generate* per tahapnya sesuai Sub-issue (Anggota 1) melalui siklus Planning → persetujuan → Execution. Selama tahap eksekusi dataset, dilarang:

- mengunduh dataset di luar sumber yang disepakati;
- scraping/crawling tanpa persetujuan;
- ekstraksi dokumen untuk dataset tanpa catatan provenance;
- membuat data sintetis/pasangan QA seolah-olah data nyata;
- membuat split train/validation/test tanpa kebocoran topik terkontrol;
- menjalankan fine-tuning sebelum dataset final tersedia.

## 5. Aturan notebook tunggal

- Semua tahapan tutorial berada di `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`.
- Setiap tahap diawali Markdown: tujuan, alasan, konsep, langkah, prasyarat, dan expected output.
- Setelah itu baru Code Cell.
- Akhiri tahap dengan hasil aktual, interpretasi, dan validasi.
- Jangan menulis output eksperimen palsu.
- Karena beberapa anggota mengubah satu notebook, perubahan notebook harus diintegrasikan bergiliran. Sinkronkan branch dengan branch utama sebelum membuat perubahan.
- Semua anggota menulis pada **satu branch bersama** (`master`/`main`). Dilarang membuat branch per Sub-issue; commit langsung ke branch bersama setelah Subtask disetujui, dengan pesan commit menyebut kode Subtask. Sebelum menyunting, `git pull` agar tidak menimpa rekan tim.
- Kosongkan output notebook sebelum commit agar diff kecil dan metadata tidak memicu konflik.
- Minta minimal satu anggota lain mereview perubahan notebook; dilarang mengedit `.ipynb` langsung di web GitHub.
- Aturan lengkap: subtask `M4-T04-S05` di `docs/TEAM_TASKS.md`.
- Jangan membuat notebook tambahan kecuali disetujui tim.

## 6. Pencatatan prompt omp.sh (bukti laporan)

Seluruh prompt pengguna pada folder/proyek ini melalui **omp.sh** dicatat lengkap — hanya prompt, tanpa respons — lalu digabung menjadi satu `.md` + satu `.pdf` di `docs/omp-prompt-log/`. Log plugin Kilo di `docs/ai-logs/` terpisah dan tidak boleh digabung.

- Sumber: arsip sesi omp.sh untuk folder ini (`archive.sessions` + `archive.messages(kinds=["user"])`; cadangan `archive.session().prompts` bila transkrip sesi tidak memuat pesan pengguna). Semua sesi, bukan hanya sesi berjalan.
- Store kanonis: `docs/omp-prompt-log/prompts.jsonl`; hasil baca: `PROMPT-LOG.md` dan `PROMPT-LOG.pdf`.
- Alur: `python scripts/build_prompt_log.py import-dump <dump.json>` (gabung + render ulang), `add --text "..."` untuk prompt yang belum terindeks, `build` untuk render ulang, `list` untuk ringkasan.
- Log Kilo Code terpisah: hasil di `docs/prompt-log/PROMPT-LOG.md` + `.pdf` (store: `docs/prompt-log/prompts.jsonl`). `kilo import` membaca `docs/ai-logs/reports/*.md` bila laporan masih ada; `kilo build` merender ulang dari store.
- Perbarui log setiap ada prompt baru. Prompt dicatat apa adanya; jangan diringkas. Jangan commit/push direktori log ini kecuali diminta pemilik repo.

## 7. Penyelesaian task

Task selesai hanya jika acceptance criteria pada Issue terpenuhi, kode/notebook diuji sesuai kemampuan saat ini, dokumentasi diperbarui, dan perubahan notebook direview minimal satu anggota lain. Laporkan hal yang belum dapat diuji.
