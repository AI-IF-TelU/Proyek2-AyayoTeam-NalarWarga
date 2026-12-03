# Rancangan Teknis Nalar Warga

> **Status:** **Keputusan final tim** — semua aspek teknis di dokumen ini sudah final dan mengikat.
> **Revisi kanal (28 November 2026):** kanal final adalah **Telegram Bot via @BotFather**..
> **Rujukan:** `PROJECT_CONTEXT.md`, `AI_RULES.md`, `DATASET_CARD.md`, `PRD.md`, `TEAM_TASKS.md`, `AGENTS.md`.
> **Cakupan:** spesifikasi teknis lengkap untuk proyek Nalar Warga (chatbot literasi politik berbasis Local LLM) — menggabungkan keputusan stack dan arsitektur sistem dalam satu dokumen.
> **Catatan pelaksanaan:** perubahan apa pun pada dokumen ini wajib persetujuan tim dan mengikuti siklus Planning → persetujuan → Execution di `AGENTS.md`.

---

## 1. Ringkasan Keputusan

| Aspek | Keputusan |
|---|---|
| Studi kasus | Chatbot edukasi literasi politik Bahasa Indonesia, 4 modul (Bagian 3, `PROJECT_CONTEXT`) |
| Base model | **Qwen2.5-3B-Instruct** |
| Metode fine-tuning | **Unsloth + QLoRA** (4-bit NF4 + adapter LoRA, komputasi bf16) |
| Format dataset | Instruksi-jawaban, JSONL/ChatML dengan template Qwen2.5 (`system + user + assistant`) |
| Target volume | 300–500 pasangan QA tervalidasi |
| Runtime lokal | **Ollama**, model diekspor ke **GGUF** (llama.cpp) |
| Kuantisasi demo | q4_K_M untuk demo; evaluasi kecil membandingkan vs fp16 |
| Knowledge retrieval (RAG) | **LlamaIndex** — pengembangan lanjutan setelah baseline dievaluasi |
| Backend | FastAPI satu endpoint `/chat`; adapter bot Telegram terpisah dari logika chatbot |
| Kanal | **Telegram Bot via @BotFather** (final) |
| Evaluasi | Base model vs fine-tuned pada test set sama; rubrik kejelasan, kebenaran, netralitas, kegunaan |
| Pemisahan logika | Antarmuka/adapter Telegram ≠ logika model; perubahan kanal tidak mengubah model |
| Notebook utama | `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb` |

---

## 2. Arsitektur Sistem

Sistem terdiri dari beberapa lapisan utama:

1. Kanal pengguna:
   - Telegram Bot yang dibuat via @BotFather
2. Adapter bot Telegram (long polling untuk demo lokal, webhook opsional) yang menerjemahkan pesan masuk dan keluar.
3. Backend API (Python/FastAPI) yang mengelola percakapan dan logika chatbot.
4. Pengelola percakapan dan prompt yang membentuk pertanyaan ke model.
5. Local LLM hasil fine-tuning (Qwen2.5-3B-Instruct, QLoRA via Unsloth), diekspor ke GGUF dan dijalankan melalui Ollama.
6. Opsional: lapisan retrieval/RAG (**LlamaIndex**) untuk informasi yang sering berubah.

Alur sederhana:

```
pengguna -> Telegram Bot (BotFather) -> adapter bot -> backend API
    -> pengelola percakapan/prompt -> local LLM -> jawaban -> Telegram
```

### 2.1 Pemisahan tanggung jawab

- Antarmuka: menangani protokol Telegram Bot API dan format pesan.
- Backend: menangani validasi input, konteks percakapan, routing, dan integrasi model.
- Model: menghasilkan respons edukatif sesuai gaya dan batasan proyek.
- Data: dataset dan sumber pengetahuan dipisahkan dari logika kanal.
- Evaluasi: terjemahan hasil uji ke notebook dan dokumen proyek.

Pemisahan ini bertujuan agar perubahan kanal tidak mengubah model atau logika inti.

---

## 3. Komponen Inti

### 3.1 Adapter kanal Telegram

Fungsi:
- Menerima pesan masuk dari Telegram Bot API.
- Menyatukan format pesan menjadi kontrak backend `/chat`.
- Mengirim balasan ke chat Telegram.
- Menangani perintah `/start`, `/reset`, idempotency dasar, dan identitas percakapan bila ada.

Saran penyajian awal:
- Adapter bot terpisah (misalnya `python-telegram-bot`) dengan long polling untuk demo lokal.
- Satu titik masuk ke backend FastAPI `/chat`, bukan duplikasi logika chatbot.

### 3.2 Backend API

Fungsi:
- Menerima request dari adapter.
- Menyimpan atau mengelola konteks singkat percakapan.
- Menyusun prompt untuk model.
- Memanggil model lokal.
- Mengembalikan jawaban ke adapter.

Teknologi: Python, **FastAPI** (atau sepadan) dengan satu endpoint `/chat`.
- Menerima teks, memanggil model lokal, mengembalikan jawaban.
- Rate limit, sanitasi input, fallback "belum tersedia / perlu verifikasi" sesuai `AI_RULES.md`.
- Penyimpanan konteks sementara sesuai kebutuhan.

### 3.3 Pengelola percakapan dan prompt

Fungsi:
- Menjaga konteks pesan sebelumnya.
- Menambahkan instruksi sistem, batasan respons, dan contoh perilaku.
- Menentukan kapan respons perlu dibagi menjadi langkah lebih pendek atau lebih terstruktur.

Batasan utama yang perlu dimasukkan ke prompt:
- respons edukatif dan netral
- tidak menganjurkan kandidat/partai
- memisahkan fakta, interpretasi, dan opini
- mengakui ketidakpastian
- tidak mengarang angka/peraturan/rekam jejak

### 3.4 Local LLM

Base model: **Qwen2.5-3B-Instruct**. Fine-tuning: **QLoRA via Unsloth**. Ekspor: **GGUF** untuk deployment. Format data dan hyperparameter dicatat di notebook bagian 3, sesuai hasil validasi.

Fungsi:
- menghasilkan jawaban edukatif dalam bahasa Indonesia
- mengikuti pola respons yang dipelajari dari fine-tuning

### 3.5 Runtime lokal

Fungsi:
- Menjalankan model secara lokal.
- Menyediakan SDK atau endpoint untuk backend.

Runtime yang dipakai: **Ollama** (model GGUF hasil ekspor).

### 3.6 Opsional: RAG (LlamaIndex)

Fungsi:
- mengambil dokumen sumber terbaru
- menyisipkan konteks ke prompt
- mengurangi ketergantungan model pada pengetahuan yang sudah mengeras di dalam bobot

Pengembangan RAG (**LlamaIndex**) bukan syarat awal notebook dataset dan fine-tuning. Lebih cocok sebagai tahap setelah model dasar dapat dijalankan dan dievaluasi.

---

## 4. Base Model — Qwen2.5-3B-Instruct

Instruction-tuned, ekosistem Hugging Face & Ollama matang, footprint realistis untuk VRAM terbatas dengan QLoRA, cocok untuk tutor berbahasa Indonesia.

**Hal yang divalidasi saat eksekusi:**
- Bahasa Indonesia dan gaya edukatif diuji lewat sampel pertanyaan pada 4 modul (baseline & post-finetune).
- Kompatibilitas GGUF/Ollama untuk varian instruksi terkini diverifikasi sebelum diekspor.
- Alternatif cadangan bila hardware tidak memadai: Qwen2.5-1.5B-Instruct; bila GPU besar: Qwen2.5-7B-Instruct.
- Unduh bobot dilakukan saat Sub-issue environment/baseline (`M2-T02`) dimulai sesuai perencanaan.

---

## 5. Fine-Tuning — QLoRA

**Mengapa QLoRA, bukan LoRA biasa:** menghemat VRAM signifikan pada base 3B/4-bit, cocok untuk GPU berbagi (Colab/Kaggle), dan cukup untuk mengajarkan pola jawaban tutor berbahasa Indonesia pada domain literasi politik.

**Konfigurasi awal (sesuaikan dengan hasil validasi, jangan abaikan val loss):**

| Parameter | Nilai awal | Catatan |
|---|---|---|
| Quantization base | 4-bit NF4 | `bitsandbytes` (via `unsloth`) |
| Kompute dtype | bf16 | Sesuaikan bila GPU tidak mendukung bf16 |
| LoRA rank `r` | 16 | Naikkan bila underfit |
| LoRA `alpha` | 32 | Umumnya 2× rank |
| LoRA dropout | 0.05 | — |
| Target modules | q/k/v/o + MLP (arsitektur transformer; cek config resmi model/framework) | Rujuk config resmi model/framework |
| Learning rate | 1e-4 – 2e-4 | Cosine / linear decay, warmup kecil |
| Batch efektif | gradient accumulation | Sesuaikan dengan VRAM |
| Max seq length | 2k – 4k | Cukup untuk dialog edukatif |
| Early stopping | berbasis validasi | Jangan sekadar train loss |

**Catatan eksekusi:**
- Training di Colab/Kaggle (tier GPU T4/RTX yang tersedia), dengan pin versi library dan catat tier GPU aktual.
- Simpan **adapter**, tokenizer, dan konfigurasi ke Hugging Face Hub / Kaggle Models / Drive — artifacts di `/content` atau working directory hilang saat session mati.
- Log training (loss train + val) wajib disimpan sebagai bukti rubrik "Proses Fine-Tuning & Teknis AI".

---

## 6. Dataset & I/O

**Status:** sumber dataset **sudah final** dan disepakati tim. Detail lengkap di `docs/DATASET_CARD.md`.

**Format:** instruksi-jawaban diekspor ke JSONL/ChatML sesuai chat template Qwen2.5 (`system + user + assistant`). Struktur multi-turn minimal; fokus awal single-turn edukatif.

**Sumber yang disepakati (rujuk `PROJECT_CONTEXT` §5):**
1. Dokumen dan dataset resmi: KPU, Bawaslu, BPIP, DPR, JDIH BPK, SIKD-APBD — bahan utama untuk menyusun QA custom pada 4 modul.
2. IndoMMLU (subtask Civics/PKN) — **tunda** sampai isu lisensi (MIT vs CC BY-NC-SA) diklarifikasi.
3. Indonesian Legal Reasoning & Instruction QA (CC BY 4.0) — hanya bagian aturan/hukum yang relevan & tervalidasi.
4. Indonesian Political News (Cleaned) — **bukan inti**; korpus berita, bukan instruksi-jawaban. Cadangan bila kebutuhan jelas dan hak penggunaan selesai.

**Target akhir:** satu dataset JSONL hasil kurasi, 300–500 pasangan tervalidasi, terbagi pada 4 modul + kemampuan lintas modul (literasi informasi). Setiap baris menyimpan metadata sumber (`topic`, `source_title`, `source_url`, `access_date`).

**Pipeline kurasi (rujuk `PROJECT_CONTEXT` §7):**
1. Kumpulkan bahan mentah (historis: `data/raw/` sudah dihapus setelah OCR) dengan metadata sumber/lisensi/tanggal; teks aktif di `data/interim/ocr/`.
2. Ekstraksi & pembersihan: normalisasi teks, hapus duplikasi, filter relevansi pada 4 modul.
3. Konversi soal pilihan ganda / dokumen menjadi penjelasan naratif instruksi-jawaban (bukan label huruf).
4. Gaya jawaban mengikuti `AI_RULES.md`: netral, bahasa sederhana, contoh sehari-hari, jujur bila tidak tahu/berpotensi berubah, tidak memihak, tidak mengarang fakta.
5. Validasi manusia untuk fakta, kewenangan lembaga, status peraturan.
6. Dedup + pisah train/val/test tanpa kebocoran topik.
7. Ekspor JSONL/ChatML sesuai chat template model final.

**Artefak yang diharapkan:**
- notebook pipeline dataset
- dataset final dalam format JSONL
- laporan statistik sederhana

---

## 7. Deployment Lokal — Ollama + GGUF

**Alur:**
1. Gabungkan adapter QLoRA ke base model → bobot penuh.
2. Ekspor ke GGUF (llama.cpp).
3. Daftarkan ke Ollama (`ollama create`), jalankan lewat runtime lokal.
4. Sediakan endpoint API lokal (FastAPI `/chat`) untuk adapter bot Telegram.

**Kuantisasi demo:** q4_K_M untuk demo; lakukan evaluasi kecil untuk membandingkan dengan versi fp16 pada test case sama.

**Backend:** FastAPI (atau sepadan) dengan satu endpoint `/chat`:
- Menerima teks, memanggil model lokal, mengembalikan jawaban.
- Rate limit, sanitasi input, fallback "belum tersedia / perlu verifikasi" sesuai `AI_RULES.md`.
- Adapter bot Telegram **terpisah** dari logika chatbot — perubahan kanal tidak mengubah model atau logika inti.

---

## 8. Telegram Bot (BotFather)

- **Kanal final: Telegram Bot** yang dibuat melalui **@BotFather** (`/newbot`). Telegram Bot via @BotFather digunakan pada scope final.
- **Token bot** hanya disimpan di `.env` lokal/secret environment, tidak ditulis di notebook, log, atau Git. Verifikasi token dengan `getMe` tanpa mencetak nilainya.
- **Mode koneksi:** long polling untuk demo lokal (tidak memerlukan webhook HTTPS publik); webhook hanya jika demo dipublikasikan dan membutuhkan HTTPS.
- **Alur:** Telegram Bot API -> adapter bot -> backend FastAPI `/chat` -> Ollama (model GGUF) -> balasan ke Telegram. Jangan menggandakan logika chatbot.
- **Perintah dasar:** `/start` untuk sambutan, `/reset` untuk menghapus konteks percakapan, dan pesan teks bebas untuk pertanyaan.
- **Batasan:** bot hanya aktif saat host, backend, dan Ollama berjalan; tangani input kosong, error koneksi, timeout, dan rate limit; jangan menyimpan isi percakapan melebihi kebutuhan demo.
- **Pengingat tugas:** integrasi Telegram adalah bagian final deployment (`M3-T04`) setelah demo lokal stabil; bot tidak menggantikan bukti teknis fine-tuning dan evaluasi model.

---

## 9. Pipeline Notebook Utama

Notebook utama: `notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`

Tahap yang perlu ada:
1. Persiapan lingkungan
2. Inspeksi dataset dan sumber
3. Kurasi dan pembersihan
4. Konstruksi dataset
5. Validasi
6. Export dataset
7. Fine-tuning
8. Evaluasi
9. Deployment lokal
10. Demo

Prinsip penyajian:
- setiap tahap diawali dengan markdown yang menjelaskan tujuan, alasan, konsep, langkah, prasyarat, dan expected output
- kode baru dimasukkan setelah penjelasan
- hasil harus sesungguhnya, bukan sekadar placeholder cerita

---

## 10. Evaluasi

**Netralitas & evaluasi:** set tes & case study sama untuk model dasar vs fine-tuned; rubrik kejelasan, kebenaran fakta, netralitas/nonpartisan, kegunaan, kemampuan mengakui ketidakpastian. Catat hasil aktual di notebook — jangan mengarang angka.

Aspek yang diukur:
- kebenaran fakta dan kesesuaian sumber
- kejelasan bahasa untuk pembaca awam
- ketepatan menjelaskan kewenangan dan proses
- netralitas dan nonpartisan
- kemampuan mengakui ketidakpastian dan informasi tidak tersedia
- perbandingan respons model dasar versus model fine-tuned

Metode evaluasi:
- set tes atau contoh soal yang sama untuk kedua model
- penilaian manusia terhadap respons
- pemeriksaan kelemahan berulang pada topik tertentu

---

## 11. Keamanan dan Privasi

- Tidak menyimpan token, password, API key, atau data rahasia di notebook, log, atau Git.
- Identitas anggota untuk log sesi disimpan di file konfigurasi lokal yang tidak di-commit.
- Tidak ada PII dalam log.
- Token bot Telegram wajib disimpan sebagai secret; jika memakai webhook, verifikasi secret token wajib.
- Dialog pengguna tidak digunakan sembarangan; penanganan log direncanakan sesuai kebijakan tim dan ketentuan kanal.
- Backend menghindari paparan kerentanan umum pada webhook dan handler input.

---

## 12. Aspek Pendukung Wajib

- **RAG (LlamaIndex):** bukan syarat awal. Pertimbangkan setelah model jalan & dievaluasi — informasi politik mudah berubah.
- **Dokumentasi & replikasi:** lock versi library; script ekstraksi, export GGUF, command Ollama, konfigurasi bot Telegram (tanpa token); diagram arsitektur; error handling; screenshot; kuantitas data — berkontribusi pada rubrik "Kualitas & Struktur Dokumen Tutorial" (25%).
- **Hardware & environment:** inventaris perangkat anggota; catat tier GPU Colab/Kaggle yang dipakai; pemantauan OOM; pin versi.

---

## 13. Batasan Teknis

- Fokus awal adalah bukti teknik dataset dan fine-tuning lokal, bukan integrasi produk lengkap.
- Telegram adalah kanal antarmuka, bukan komponen inti pembuktian model.
- Fine-tuning diprioritaskan untuk gaya respons dan kemampuan edukasi pada domain terpilih.
- Informasi yang sering berubah lebih cocok ditangani melalui RAG atau pembaruan sumber, bukan hanya melalui model statis.
- Detail hak cipta dataset dan status dokumen resmi harus diverifikasi sebelum digunakan.

---

## 14. Langkah Eksekusi

Eksekusi tetap melalui siklus Sub-issue sesuai `AGENTS.md` dan `TEAM_TASKS.md`:

1. Pipeline dataset (Sub-issue Anggota 1) — sumber sudah disepakati di bagian 6.
2. Persiapan environment + baseline model (`M2-T02`).
3. Fine-tuning QLoRA (`M2-T03`) dengan konfigurasi bagian 5.
4. Evaluasi base vs fine-tuned (`M4-T02`, `M4-T03`).
5. Deployment lokal Ollama + GGUF + backend (`M3-T01`–`M3-T03`).
6. Integrasi Telegram Bot (BotFather) (`M3-T04`) setelah demo lokal stabil; kanal ini adalah demo produk final.

Setiap Sub-issue tetap mengikuti siklus Planning → persetujuan → Execution sesuai `AGENTS.md`.