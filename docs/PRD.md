# PRODUCT REQUIREMENTS DOCUMENT — NALAR WARGA

**Status:** final  
**Revisi terakhir:** November 2026 — kanal final Telegram Bot via @BotFather  
**Pemilik dokumen:** Tim Nalar Warga  

## 1. Purpose

Nalar Warga adalah chatbot edukasi literasi politik berbasis Local LLM yang membantu masyarakat memahami politik, pemerintahan, kebijakan publik, pemilu, dan partisipasi warga dengan bahasa sederhana, netral, dan disertai contoh kehidupan sehari-hari.

## 2. Problem

Banyak warga memahami politik secara sempit dan kurang memahami hubungan antara keputusan politik, kebijakan publik, anggaran, dan kehidupan sehari-hari. Di sisi lain, informasi politik yang beredar sering tidak terverifikasi, belum dipahami konteksnya, atau disajikan tanpa penjelasan yang jelas.

## 3. Target user

- Warga awam yang ingin memahami dasar-dasar politik dan pemerintahan.
- Pengguna yang ingin bertanya tentang fungsi lembaga negara, proses kebijakan, anggaran, dan partisipasi publik.
- Pengguna yang ingin memeriksa informasi politik dengan pendekatan kritis, bukan mencari rekomendasi partai atau kandidat.

## 4. Product scope

### 4.1 In scope

- Chatbot edukasi berbahasa Indonesia.
- Penjelasan konseptual dan prosesual pada empat modul utama: dasar politik dan pemerintahan, kebijakan publik dan anggaran, pemilu dan literasi pemilih, serta partisipasi dan pengawasan publik.
- Kemampuan literasi informasi lintas modul: memeriksa sumber, tanggal, konteks, fakta, opini, dan informasi menyesatkan.
- Respons yang disampaikan melalui kanal teks **Telegram Bot** yang dibuat via **@BotFather**; Telegram Bot via @BotFather adalah kanal final.
- Backend yang memisahkan logika chatbot dari kanal antarmuka.
- Model lokal hasil fine-tuning (**Qwen2.5-3B-Instruct**, **QLoRA via Unsloth**) sebagai komponen inti, dengan opsi retrieval/RAG (**hybrid `multilingual-e5-small` + BM25 + RRF**) sebagai pengembangan lanjutan.

### 4.2 Out of scope

- Rekomendasi partai politik atau kandidat.
- Arbitrase isi peraturan, angka anggaran, jabatan, atau rekam jejak pejabat tanpa sumber.
- Penggantian bimbingan hukum resmi atau konsultasi terverifikasi.
- Integrasi Telegram Bot via @BotFather sebagai kanal final.

## 5. Functional requirements

### 5.1 Core behavior

1. Chatbot menjawab pertanyaan pengguna dengan penjelasan yang relevan, bertahap, dan mudah dipahami.
2. Chatbot menyebutkan fakta, interpretasi, dan opini secara terpisah bila memungkinkan.
3. Chatbot mengakui batas pengetahuan, informasi yang belum tersedia, atau informasi yang berpotensi berubah.
4. Chatbot tidak mengarahkan pengguna memilih kandidat atau partai tertentu.
5. Chatbot tidak mengarang isi peraturan, angka, jabatan, atau rekam jejak bersifat faktual.

### 5.2 Modul respons

1. **Modul 1 — Dasar politik dan pemerintahan:** penjelasan tentang politik, demokrasi, negara, konstitusi, lembaga negara, pembagian kekuasaan, dan kewenangan pusat/daerah.
2. **Modul 2 — Kebijakan publik dan anggaran:** proses kebijakan, APBN/APBD/APBDes, pajak, subsidi, prioritas pembangunan, dan kaitannya dengan layanan publik.
3. **Modul 3 — Pemilu dan literasi pemilih:** tahapan pemilu, hak pemilih, partai politik, politik uang/serangan fajar, dan cara memeriksa informasi kandidat.
4. **Modul 4 — Partisipasi dan pengawasan publik:** aspirasi, Musrenbang, keterbukaan informasi, PPID, pengaduan layanan, dan pengawasan warga.
5. **Modul lintas — Literasi informasi:** cara memeriksa klaim, sumber, dan konteks informasi politik.

### 5.3 Kanal dan arsitektur

1. Kanal: **Telegram Bot** yang dibuat melalui **@BotFather** (`/newbot`).
2. Backend: API **FastAPI** dengan endpoint `/chat` yang menerima permintaan dari adapter Telegram, mengelola percakapan, dan memanggil Local LLM atau komponen pendukung.
3. Model: **Qwen2.5-3B-Instruct** (QLoRA via Unsloth) yang dijalankan lewat runtime lokal **Ollama** memakai **GGUF** terkuantisasi.
4. Adapter bot Telegram menangani perintah `/start` dan `/reset`, validasi pesan, error/timeout, serta menyimpan token bot sebagai secret lokal (`.env`), bukan di notebook atau log.
5. Pemisahan: antarmuka Telegram dan logika chatbot dipisahkan sehingga perubahan adapter tidak mengubah model atau logika inti.

### 5.4 Data dan pengetahuan

1. Model dapat merespons berdasarkan pengetahuan yang dihasilkan melalui fine-tuning pada kurasi dataset edukatif.
2. Informasi yang sering berubah dapat ditangani dengan retrieval/RAG (**hybrid `multilingual-e5-small` + BM25 + RRF**) dari sumber yang diperbarui, pada tahap pengembangan lanjutan.
3. Chatbot dapat menyebut sumber atau tanggal bila tersedia, dan menyatakan ketidakpastian bila tidak ada dasar yang cukup.

## 6. Non-functional requirements

### 6.1 Kualitas respons

- Bahasa Indonesia yang jelas dan sesuai tingkat audiens awam.
- Penjelasan tidak terlalu teknis tanpa kejelasan.
- Netral dan nonpartisan.
- Terhindar dari klaim faktual yang tidak didukung sumber.

### 6.2 Penggunaan model

- Model lokal, tidak bergantung pada layanan komersial selama desain inti.
- Infrastruktur dan runtime harus sesuai kapasitas dan ketersediaan perangkat yang dimiliki tim.
- Pipeline notebook harus mendokumentasikan langkah dataset, fine-tuning, evaluasi, dan deployment secara dapat diikuti.

### 6.3 Dokumentasi dan kemantapan proyek

- Setiap tahap dikaitkan dengan dokumen dan notebook yang dapat diverifikasi.
- Status dataset, keputusan model, dan batasan proyek harus tercatat, bukan diandalkan hafalan percakapan.

## 7. Acceptance criteria (tingkat tinggi)

1. Terdapat notebook utama yang mendokumentasikan pipeline end-to-end dari persiapan dataset hingga deployment/demo.
2. Terdapat dokumen perencanaan produk, spesifikasi teknis, aturan berbasis AI, dan kartu dataset yang mendukung notebook dan pekerjaan anggota.
3. Chatbot merespons pertanyaan domain utama dengan penjelasan yang membantu, netral, dan tidak mengarang fakta.
4. Pipeline dapat dijalankan bertahap oleh anggota tim sesuai pembagian tugas.
5. Evaluasi membandingkan respons model dasar dan model fine-tuned pada soal atau contoh yang sama.

## 8. Batasan dan catatan

- Dokumen ini menjadi kerangka PRD; detail keputusan teknis ada di `docs/TECH_STACK.md`.
- Keputusan model dasar, dataset final, format fine-tuning, dan runtime deployment sudah final dan tercatat di `docs/TECH_STACK.md`.
- Dokumen ini diperbarui setiap ada perubahan scope, model, dataset, atau target evaluasi melalui persetujuan tim.
