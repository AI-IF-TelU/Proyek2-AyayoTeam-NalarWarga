# PROJECT CONTEXT: CHATBOT LITERASI POLITIK BERBASIS LOCAL LLM

**Status dokumen:** Fondasi konteks proyek untuk perencanaan, pengolahan dataset, fine-tuning, evaluasi, dan deployment.  
**Pemeriksaan tautan/sumber:** 20 November 2026.

## 1. Latar Belakang Masalah

Permasalahan yang diangkat adalah kebutuhan peningkatan literasi politik masyarakat. Politik sering dipahami sebatas partai politik, pemilu, atau perebutan jabatan. Padahal, keputusan politik dan kebijakan publik berhubungan dengan kehidupan sehari-hari, seperti pendidikan, kesehatan, harga kebutuhan pokok, pajak, subsidi, pembangunan jalan, anggaran daerah, dan pelayanan publik.

Masyarakat perlu memahami:
- apa itu politik, demokrasi, dan pemerintahan;
- siapa yang memiliki kewenangan mengambil keputusan;
- bagaimana kebijakan publik dan anggaran disusun;
- bagaimana pemilu dan politik uang bekerja;
- bagaimana memeriksa informasi serta rekam jejak calon/pejabat secara kritis;
- bagaimana warga menyampaikan aspirasi, meminta informasi, dan mengawasi layanan serta kebijakan publik.

**Catatan:** Rumusan tersebut adalah masalah dan hipotesis proyek yang akan ditangani. Dokumen ini tidak mengklaim bahwa seluruh masyarakat memiliki tingkat literasi politik yang sama atau bahwa rendahnya literasi merupakan satu-satunya penyebab kualitas pemerintahan.

## 2. Solusi dan Produk yang Akan Dibangun

Membangun **chatbot edukasi literasi politik berbasis Local Large Language Model (Local LLM)**. Chatbot berperan sebagai tutor digital yang menjelaskan konsep politik dan pemerintahan menggunakan bahasa Indonesia yang sederhana, bertahap, netral, dan disertai contoh kehidupan sehari-hari.

Contoh pertanyaan pengguna:
- Apa bedanya DPR, DPD, dan DPRD?
- Apa hubungan APBD dengan pembangunan jalan?
- Bagaimana sebuah kebijakan publik dibuat?
- Apa itu politik uang atau serangan fajar?
- Bagaimana cara memeriksa janji dan rekam jejak kandidat?
- Bagaimana masyarakat meminta informasi publik atau menyampaikan pengaduan?

### Kanal penggunaan

1. **Telegram Bot:** kanal final untuk demo chatbot, dibuat melalui **@BotFather** (`/newbot`).
2. **Backend dan model:** adapter bot Telegram diarahkan ke backend FastAPI `/chat` yang sama sehingga kanal tidak mengubah model, dataset, atau logika chatbot.
3. **Token:** token bot hanya disimpan di `.env` lokal/secret environment, tidak ditulis di notebook, log, atau Git.

Integrasi Telegram adalah lapisan antarmuka. Fokus inti tugas tetap pada dataset, fine-tuning Local LLM, evaluasi, dan demonstrasi deployment lokal. Telegram Bot via @BotFather adalah kanal final.

## 3. Fokus Domain yang Dipilih

Cakupan proyek tidak dibuat sebagai ensiklopedia yang membahas semua isu politik tanpa batas. Domain utama dikerucutkan menjadi **literasi politik dasar dan partisipasi warga dalam kebijakan publik**.

| Modul | Cakupan materi | Contoh kemampuan chatbot |
|---|---|---|
| 1. Dasar politik dan pemerintahan | Politik, demokrasi, negara, konstitusi, lembaga negara, pembagian kekuasaan, serta kewenangan pusat dan daerah | Menjelaskan perbedaan tugas Presiden, DPR, DPD, DPRD, gubernur, bupati/wali kota, dan kepala desa |
| 2. Kebijakan publik dan anggaran | Public policy, proses kebijakan, APBN, APBD, APBDes, pajak, subsidi, prioritas pembangunan, implementasi dan evaluasi | Menghubungkan masalah jalan rusak atau layanan puskesmas dengan kewenangan, perencanaan, dan anggaran |
| 3. Pemilu dan literasi pemilih | Sistem dan tahapan pemilu, hak pemilih, partai politik, politik uang/serangan fajar, janji politik, dan pemeriksaan informasi kandidat | Menjelaskan cara mengevaluasi informasi kandidat tanpa mengarahkan pilihan kepada kandidat atau partai tertentu |
| 4. Partisipasi dan pengawasan publik | Aspirasi, Musrenbang, keterbukaan informasi, PPID, pengaduan layanan, transparansi, akuntabilitas, dan pengawasan warga | Menjelaskan saluran partisipasi dan langkah awal menyampaikan permintaan informasi atau pengaduan |
| Lintas modul: literasi informasi | Memeriksa sumber, tanggal, bukti, konteks, fakta, opini, dan informasi menyesatkan | Membantu pengguna memeriksa klaim politik dan mengenali informasi yang belum terverifikasi |

### Batasan perilaku chatbot

- Bersikap edukatif, nonpartisan, dan tidak mempromosikan atau menyerang partai maupun kandidat.
- Tidak mengarahkan pengguna untuk memilih kandidat/partai tertentu.
- Memisahkan fakta, interpretasi, dan opini.
- Mengutamakan sumber primer/resmi untuk peraturan, data pemilu, anggaran, dan kewenangan lembaga.
- Menyebutkan sumber dan tanggal dokumen jika tersedia.
- Mengakui jika informasi tidak ditemukan, belum pasti, atau berpotensi sudah berubah.
- Tidak mengarang isi peraturan, angka anggaran, jabatan, atau rekam jejak seseorang.

## 4. Rancangan Teknis Tingkat Tinggi

```text
Pengguna
  | Telegram Bot (dibuat via @BotFather)
  v
Adapter bot Telegram (long polling untuk demo lokal / webhook opsional)
  v
Backend API (Python/FastAPI, endpoint /chat)
  v
Pengelola percakapan dan prompt
  v
Local LLM hasil fine-tuning (dijalankan melalui Ollama setelah diekspor ke GGUF)
  v
Jawaban dikirim kembali ke Telegram
```

Alur pengembangan model:

```text
Sumber dataset dan dokumen resmi
  -> inspeksi dan kurasi
  -> ekstraksi serta pembersihan
  -> penyusunan pasangan instruksi-jawaban
  -> validasi manusia dan deduplikasi
  -> JSONL / format chat
  -> fine-tuning QLoRA (Unsloth)
  -> evaluasi model dasar vs model fine-tuned
  -> kuantisasi bila dibutuhkan
  -> deployment lokal
```

**Pemisahan fungsi:** fine-tuning digunakan untuk mengajarkan pola respons, gaya penjelasan, dan kemampuan edukasi pada domain yang dipilih. Informasi yang sering berubah, seperti status peraturan, data pejabat, hasil pemilu, atau angka anggaran terbaru, lebih tepat dilayani melalui retrieval/RAG (**hybrid `multilingual-e5-small` + BM25 + RRF, implementasi sendiri**) dari sumber yang diperbarui. RAG dikembangkan lanjutan setelah baseline dievaluasi, bukan syarat untuk memulai notebook dataset dan fine-tuning.

## 5. Kandidat Dataset Publik

Dataset di bawah adalah kandidat awal, bukan berarti semuanya langsung siap dipakai untuk fine-tuning. Periksa ulang struktur, kualitas, cakupan, dan lisensi pada saat pengunduhan.

### 5.1 Dataset siap diunduh atau diakses

| Dataset | Tautan | Isi dan format | Kesesuaian serta catatan |
|---|---|---|---|
| IndoMMLU | [Dataset card](https://huggingface.co/datasets/indolem/IndoMMLU) · [Unduh CSV](https://huggingface.co/datasets/indolem/IndoMMLU/resolve/main/IndoMMLU.csv) | 14.906 soal dalam 63 task; mencakup Civics/Pendidikan Kewarganegaraan pada jenjang SD, SMP, dan SMA. Bentuk utamanya pilihan ganda. | Kandidat untuk konsep kewarganegaraan dan dasar demokrasi. Perlu difilter ke topik relevan dan dikonversi menjadi jawaban penjelasan, bukan sekadar label pilihan ganda. **Catatan lisensi:** metadata repositori menampilkan MIT, sedangkan dataset card menyebut CC BY-NC-SA 4.0. Jangan gunakan sebelum ketidaksesuaian lisensi ini diklarifikasi. |
| Indonesian Legal Reasoning & Instruction QA | [Dataset card](https://huggingface.co/datasets/DahonoLabs/Indonesian-Legal-Reasoning-QA) | Sekitar 4.500 baris train / 5.000 baris total pada tampilan repositori; format Parquet dan skema berisi pertanyaan, konteks hukum, jawaban, serta rujukan hukum. Lisensi tercantum CC BY 4.0. | Kandidat pendukung untuk pemahaman aturan dan istilah hukum Indonesia. Bukan dataset literasi politik umum. Audit cakupan, status peraturan, kualitas jawaban, dan rujukan sebelum digunakan. |
| Indonesian Political News (Cleaned) | [Dataset card](https://huggingface.co/datasets/ardimardiana/indonesian-political-news-clean) | Sekitar 1,63 juta artikel; format Parquet; ukuran sekitar 5,45 GB. Berisi berita politik Indonesia dengan metadata sumber dan tanggal. Lisensi repositori tercantum CC BY-SA 4.0. | **Opsional, bukan dataset inti.** Ukurannya besar dan formatnya berupa artikel berita, bukan instruksi-jawaban. Isu hak cipta artikel dari penerbit, bias sumber, periode berita, dan kualitas perlu diperiksa. Jangan langsung melatih model dengan seluruh korpus. |

### 5.2 Sumber resmi untuk materi dan dataset custom

| Sumber | URL | Materi yang dapat digunakan |
|---|---|---|
| Open Data KPU | https://opendata.kpu.go.id/ | Data pemilu, pencalonan, partai politik, daerah pemilihan, partisipasi, dan sosialisasi. Periksa ketentuan penggunaan pada portal; portal menyatakan data dapat digunakan dengan mencantumkan sumber dan tanpa mengubah isi. |
| Buku Pintar Pemilu dan Demokrasi (KPU) | https://jdih.kpu.go.id/data/data_artikel/Buku%20Pintar%20Pemilu%20dan%20Demokrasi.pdf | Bahan pengantar pemilu dan demokrasi. Gunakan sebagai sumber referensi; periksa hak penggunaan sebelum mendistribusikan atau mengubah isinya. |
| Dokumen KPU tentang pendidikan pemilih | https://jdih.kpu.go.id/data/data_kepkpud/2021kpt290.pdf | Dasar materi pendidikan pemilih, partisipasi, kemandirian pemilih, dan keterlibatan masyarakat pada tahapan pemilu. Periksa status keberlakuan dokumen sebelum mengutipnya sebagai ketentuan terbaru. |
| Perpustakaan Digital Bawaslu | https://www.e-lib.bawaslu.go.id/ | Buku dan materi pengawasan pemilu, politik uang, kampanye, pelanggaran, dan pengawasan partisipatif. |
| Contoh buku Bawaslu tentang Pilkada dan politik uang (2025) | https://www.e-lib.bawaslu.go.id/detail/236e547a-7825-499b-b99c-0d09790d1cb5-1759720633/pilkada-dan-moralitas-kekuasaan-tindakan-pejabat-politik-uang-dan-kampanye-di-luar-jadwal | Referensi untuk politik uang, kampanye, dan penyalahgunaan kewenangan. Periksa isi dan rujukan hukum pada dokumen. |
| Data Terbuka BPIP | https://satudata.bpip.go.id/datasets | Dataset dan materi pembinaan ideologi Pancasila serta nilai kewarganegaraan; portal menyediakan beberapa dataset dalam CSV/XLSX. |
| Arsip DPR RI (SIAr) | https://www.dpr.go.id/dokumen/arsip | Arsip legislasi, pengawasan, anggaran, dan risalah rapat DPR. Pilih dokumen yang relevan dan bersifat terbuka. |
| JDIH BPK | https://peraturan.bpk.go.id/ | Naskah peraturan, metadata, status peraturan, perubahan, dan dokumen terkait. Periksa status terakhir serta putusan pengadilan yang memengaruhi ketentuan. |
| Portal Data SIKD - APBD (DJPK Kemenkeu) | https://djpk.kemenkeu.go.id/portal/data/apbd | Data/postur APBD dan realisasi anggaran daerah. Berguna untuk contoh hubungan anggaran dan layanan publik; perhatikan tahun, periode, dan tanggal pembaruan data. |
| Satu Data Indonesia | https://data.go.id/ | Portal pencarian data pemerintah lintas kementerian/lembaga dan pemerintah daerah. Ketersediaan serta format unduhan bergantung pada dataset masing-masing. |

### 5.3 Prioritas pemakaian

1. Mulai dari IndoMMLU setelah isu lisensinya diklarifikasi dan soal Civics dipilih.
2. Gunakan Legal Reasoning QA hanya untuk bagian aturan/hukum yang relevan dan sudah diverifikasi.
3. Gunakan sumber resmi KPU, Bawaslu, BPIP, DPR, JDIH, dan SIKD untuk menyusun materi kontekstual.
4. Tunda dataset berita politik berukuran besar sampai ada kebutuhan yang jelas dan pemeriksaan hak penggunaan selesai.
5. Jangan menganggap dokumen atau artikel sebagai dataset fine-tuning siap pakai. Materinya perlu diolah menjadi instruksi-jawaban yang konsisten.

## 6. Scraping dan Crawling

### Definisi singkat

- **Crawling:** menelusuri halaman atau tautan untuk menemukan dokumen dan halaman yang relevan.
- **Scraping:** mengekstrak isi halaman atau dokumen menjadi data terstruktur.

### Apakah diperlukan?

Scraping/crawling **tidak wajib untuk tahap awal**. Strategi yang disarankan adalah mengunduh dataset dan dokumen resmi yang sudah tersedia, lalu mengekstrak serta mengkurasi isinya. Scraping terbatas baru dilakukan jika materi penting tidak tersedia sebagai unduhan langsung atau perlu dikumpulkan dari beberapa halaman terpilih.

### Rencana yang realistis

1. Unduh dataset Hugging Face dan dokumen resmi yang relevan secara manual atau melalui tautan unduh/API yang disediakan.
2. Ekstrak PDF dengan `PyMuPDF`; ekstrak halaman HTML dengan `requests` dan `BeautifulSoup` jika diizinkan.
3. Gunakan crawling terbatas hanya pada halaman publik yang diperlukan.
4. Simpan metadata sumber untuk setiap dokumen: judul, penerbit, URL, tanggal publikasi, tanggal akses, jenis dokumen, dan status/lisensi penggunaan.
5. Bersihkan teks, hilangkan duplikasi, pisahkan bagian yang relevan, dan tandai dokumen yang sudah usang.

### Batasan dan risiko

- Patuhi ketentuan penggunaan, robots.txt, rate limit, dan lisensi sumber.
- Jangan melewati login, CAPTCHA, paywall, atau kontrol akses.
- Jangan melakukan pengambilan massal yang membebani situs.
- Dokumen hukum harus diperiksa status perubahan dan keberlakuannya.
- Artikel berita bukan otomatis bebas digunakan untuk pelatihan hanya karena dapat dibaca atau diunduh.
- Simpan URL dan kutipan sumber; jangan membuat jawaban tanpa jejak asal informasi.

**Keputusan:** untuk proyek dengan waktu terbatas, gunakan download langsung + ekstraksi PDF/HTML terpilih. Hindari membangun crawler besar dari awal.

## 7. Rencana Pembuatan Dataset

### Format target

Gunakan format percakapan yang kompatibel dengan supervised fine-tuning, misalnya struktur `messages`.

```json
{
  "messages": [
    {"role": "user", "content": "Apa fungsi DPR?"},
    {"role": "assistant", "content": "DPR memiliki fungsi legislasi, anggaran, dan pengawasan. Artinya, DPR terlibat dalam pembentukan undang-undang, pembahasan anggaran, dan pengawasan jalannya pemerintahan."}
  ],
  "topic": "Dasar politik dan pemerintahan",
  "source_title": "Sumber resmi terkait fungsi DPR",
  "source_url": "https://www.dpr.go.id/",
  "access_date": "2026-11-20"
}
```

### Tahapan kurasi

1. Kumpulkan dokumen dan dataset mentah (historis: `data/raw/` sudah dihapus setelah OCR; teks aktif di `data/interim/ocr/`).
2. Catat sumber, lisensi, tanggal, jenis dokumen, dan topik.
3. Ekstrak teks, normalisasi, bersihkan noise, dan hapus duplikasi.
4. Pilih materi yang sesuai dengan empat modul domain.
5. Susun pertanyaan dan jawaban dengan bahasa sederhana, kontekstual, dan netral.
6. Cantumkan sumber pada setiap contoh data bila memungkinkan.
7. Validasi fakta, istilah, kewenangan lembaga, serta status peraturan oleh pemeriksa manusia.
8. Pisahkan data train, validation, dan test. Jangan menempatkan variasi dari pertanyaan yang sama pada train dan test.
9. Ekspor ke JSONL/ChatML sesuai chat template Qwen2.5 (`system + user + assistant`).

### Target pilot

Target awal yang realistis adalah **300-500 pasangan tanya-jawab yang telah dikurasi dan divalidasi**. Ini target prototipe, bukan standar universal atau jaminan performa. Utamakan variasi topik, keakuratan, dan kualitas penjelasan daripada jumlah data semata.

## 8. Rencana Notebook dan Pengerjaan

Notebook utama yang dituju untuk tahap fondasi:

**`notebooks/NALAR_WARGA_LOCAL_LLM.ipynb`**

Struktur notebook yang disarankan:

1. **Setup dan konfigurasi:** instalasi dependensi, konfigurasi direktori, dan parameter proyek.
2. **Data inventory:** memuat daftar sumber, URL, lisensi, format, dan status unduhan.
3. **Data acquisition:** mengunduh dataset publik serta dokumen resmi yang diizinkan.
4. **Data inspection:** melihat skema, jumlah baris, contoh isi, bahasa, topik, dan kualitas data.
5. **Extraction and cleaning:** ekstraksi PDF/HTML/CSV/Parquet, normalisasi teks, deduplikasi, dan filter relevansi.
6. **Dataset construction:** pemetaan materi ke empat modul dan penyusunan pasangan instruksi-jawaban.
7. **Validation:** pemeriksaan sumber, fakta, duplikasi, kebocoran train-test, dan kualitas bahasa.
8. **Export:** menyimpan dataset final JSONL/ChatML dan laporan statistik.
9. **Fine-tuning:** QLoRA (Unsloth) mengikuti kapasitas perangkat.
10. **Evaluation:** membandingkan model dasar dan model fine-tuned pada test set yang sama.
11. **Local deployment:** ekspor ke GGUF dan menjalankan model melalui Ollama.

Integrasi Telegram Bot dan backend dapat dibuat pada tahap setelah model lokal berhasil diuji. Buat adapter bot terpisah agar logika model tidak bergantung pada platform pesan.

### Evaluasi minimum

- Kebenaran fakta dan kesesuaian sumber.
- Kejelasan bahasa untuk pembaca awam.
- Ketepatan menjelaskan kewenangan dan proses.
- Netralitas/nonpartisan.
- Kemampuan mengakui ketidakpastian dan informasi yang tidak tersedia.
- Perbandingan jawaban model dasar versus hasil fine-tuning.

## 9. Kesesuaian dengan Panduan Tugas Kelompok

Panduan tugas meminta proses persiapan dataset, fine-tuning QLoRA, kuantisasi jika diperlukan, deployment lokal, serta demo yang menunjukkan perbedaan respons sebelum dan sesudah fine-tuning. Hasil yang perlu didokumentasikan mencakup tutorial langkah demi langkah, notebook atau skrip Python, dan repositori Git.

Pembagian kerja empat orang dapat mengikuti peran dalam panduan:
- Data Engineer & Prep Specialist: pengumpulan, kurasi, pembersihan, dan format dataset.
- ML/Fine-Tuning Engineer: training, parameter, dan log/kurva training.
- Deployment & Integration Specialist: runtime lokal, backend, dan integrasi kanal.
- Technical Writer & QA Engineer: evaluasi output, pengujian, dan dokumentasi tutorial.

**Prioritas proyek:** buktikan lebih dahulu bahwa dataset dan fine-tuning menghasilkan peningkatan yang dapat diuji. Chatbot Telegram merupakan antarmuka produk, tetapi tidak menggantikan bukti teknis fine-tuning Local LLM yang diminta dalam tugas.

## 10. Keputusan Proyek Saat Ini

- **Nama kerja:** Chatbot Edukasi Literasi Politik Berbasis Local LLM.
- **Tujuan:** membantu masyarakat memahami politik, pemerintahan, kebijakan publik, pemilu, dan partisipasi warga melalui penjelasan yang sederhana dan netral.
- **Domain inti:** empat modul literasi politik pada Bagian 3, dengan literasi informasi sebagai kemampuan lintas modul.
- **Model:** Qwen2.5-3B-Instruct yang di-fine-tuning dengan QLoRA (Unsloth); dipilih setelah mempertimbangkan bahasa, ukuran, lisensi, dan kapasitas komputasi.
- **Runtime lokal:** Ollama (model diekspor ke GGUF terkuantisasi).
- **Kanal:** Telegram Bot via @BotFather (final).
- **Dataset:** gabungan dataset publik yang lolos pemeriksaan, dokumen resmi, dan QA custom tervalidasi.
- **Scraping/crawling:** terbatas dan selektif; bukan pekerjaan inti.
- **Artefak awal:** notebook pipeline dataset dan file JSONL hasil kurasi.

## 11. Referensi dan Catatan Verifikasi

Tautan dataset dan sumber resmi dicantumkan pada Bagian 5. Sebelum dipakai, tim wajib memeriksa ulang akses, versi, tanggal pembaruan, lisensi, ketentuan penggunaan, serta status hukum dokumen. Sumber yang tersedia pada saat penyusunan konteks ini dapat berubah.

Sumber pemeriksaan utama:
- [IndoMMLU dataset card](https://huggingface.co/datasets/indolem/IndoMMLU)
- [IndoMMLU CSV](https://huggingface.co/datasets/indolem/IndoMMLU/resolve/main/IndoMMLU.csv)
- [Indonesian Legal Reasoning & Instruction QA](https://huggingface.co/datasets/DahonoLabs/Indonesian-Legal-Reasoning-QA)
- [Indonesian Political News Cleaned](https://huggingface.co/datasets/ardimardiana/indonesian-political-news-clean)
- [Open Data KPU](https://opendata.kpu.go.id/)
- [Data Terbuka BPIP](https://satudata.bpip.go.id/datasets)
- [SIAr DPR RI](https://www.dpr.go.id/dokumen/arsip)
- [JDIH BPK](https://peraturan.bpk.go.id/)
- [Portal Data SIKD - APBD](https://djpk.kemenkeu.go.id/portal/data/apbd)
- [Satu Data Indonesia](https://data.go.id/)
