# DATASET CARD — NALAR WARGA

**Status dokumentasi:** keputusan dataset final — sumber, format, dan metode kurasi sudah disepakati tim.
**Tujuan kartu dataset:** mencatat kelahiran dataset secara terstruktur.

## 1. Ringkasan

Dataset **Nalar Warga** adalah satu file **JSONL hasil kurasi berisi 300–500 pasangan QA tervalidasi** berbahasa Indonesia untuk edukasi literasi politik. Saat ini (2026-11-25) dataset berada pada tahap **pilot** dengan 20 pasangan QA (Modul 1 dan 3 saja); target 300–500 pasangan QA seluruh 4 modul masih dalam pengayaan dan belum tercapai. Tidak ditambahkan data sintetis. Setiap baris menyimpan metadata sumber: `topic`, `source_title`, `source_url`, `access_date`.

### 1.1 Statistik Dataset Aktual (2026-11-25)

| Split | Jumlah item |
|---|---|
| train | 16 |
| validation | 2 |
| test | 2 |
| **Total** | **20** |

Distribusi per `module_id` (seluruh dataset):
- Modul 1 (Dasar politik dan pemerintahan): 7
- Modul 2 (Kebijakan publik dan anggaran): 0
- Modul 3 (Pemilu dan literasi pemilih): 13
- Modul 4 (Partisipasi dan pengawasan publik): 0

Strategi split: rasio 80/10/10, `random_seed`=42, pengelompokan oleh `source_chunk_id` (mencegah kebocoran variasi pertanyaan lintas split), stratifikasi best-effort oleh `module_id` + `topic`. Konfigurasi tersimpan di `data/interim/split_config.json`.

**Keterbatasan (dicatat, tidak difabsirkan):** target 300–500 pasangan QA belum tercapai (pilot 20 baris); Modul 2 dan Modul 4 kosong; split validation dan test sangat kecil (n=2 masing-masing), statistik tidak representatif. Tidak ditambahkan data sintetis (AGENTS.md §8.2, DATASET_CARD §6). Perlu penambahan QA dari Modul 2 & 4 sebelum mencapai target.

### 1.2 Catatan Pembersihan (Cleaning)

Sumber: `outputs/laporan_cleaning.md`, `outputs/laporan_dedup.md`, `data/interim/catatan_cleaning.md`, `data/interim/catatan_dedup.md`.

Aturan cleaning (`data/interim/cleaning_rules.py`):
1. `normalize_utf8`: encode/decode UTF-8 dengan error replacement.
2. `fix_broken_whitespace`: gabung kata terpecah per karakter (heuristik ≥3 huruf berurutan), normalisasi spasi/newline.
3. `remove_pdf_boilerplate`: hapus header/footer KPU (jdih.kpu.go.id, lawang pinter, KPU Kota Bogor, nomor halaman).
4. `clean_legal_reasoning_from_parquet`: baca parquet langsung, normalisasi UTF-8 (kecuali `messages`), validasi `messages`, serialisasi ke JSON untuk CSV.

Keputusan missing values: kolom `messages` (kritis untuk chat template) → hapus baris jika kosong/NaN atau struktur tidak valid. Kolom lain: missing value dicatat, baris tidak dihapus.

Hasil ekstraksi (`data/interim/catatan_ekstraksi.md`):
- `2021kpt290.pdf`: GAGAL — bukan PDF valid (magic bytes tidak cocok), dilewati, isi tidak ditebak.
- `Buku_Pintar_Pemilu_dan_Demokrasi.pdf`: BERHASIL — 38 halaman diekstrak.
- `indonesian_legal_reasoning_train.parquet`: BERHASIL — 4500 baris, 11 kolom.
- `indonesian_legal_reasoning_test.parquet`: BERHASIL — 500 baris, 11 kolom.

Hasil pembersihan:
- `buku_pintar`: 36.911 → 36.128 karakter (reduksi 2,1%).
- `legal_train`: 4500 baris, 0 baris dihapus.
- `legal_test`: 500 baris, 0 baris dihapus.

Hasil deduplikasi dan filter cakupan (`data/interim/catatan_dedup.md`):
- Sebelum filter: 5026 item.
- Sesudah filter: 1110 item.
- Exact duplicate (hash SHA-256): 3666 item dihapus.
- Near-duplicate (cosine ≥ 0,9): 245 item dihapus.
- Di luar 4 modul + literasi informasi: 400 item ditandai/dihapus.

Kriteria penghapusan terdokumentasi: exact hash duplicate, near-duplicate cosine ≥ 0,9, konten di luar 4 modul + literasi informasi.

### 1.3 Hasil Validasi Manusia

Sumber: `outputs/laporan_validasi_kualitas.md`, `outputs/laporan_validasi_isi.md`.

- Total baris QA final yang divalidasi isinya: 20 (train 16, validation 2, test 2).
- Status valid: 16; flagged (perlu review/perbaikan): 4.
- Duplikasi exact question: 0 baris; pasang near-duplicate: 0.
- Distribusi `module_id`: Modul 1 = 7, Modul 3 = 13.
- Validasi manusia (`human_reviewed`): **belum dilakukan pada seluruh 20 baris** (semua `human_reviewed=false`); review manual masih menunggu eksekusi (`outputs/laporan_validasi_isi.md` §6).
- 4 baris flagged: 3× `potensi_bias_partisan`, 1× `pertanyaan_potensial_ambigu`. Fakta/angka cocok dengan sumber (heuristik).
- Target 300–500 pasangan QA: **belum tercapai** (pilot 20 baris, hanya Modul 1 & 3). Perlu penambahan QA dari Modul 2 & 4. Tidak dibuat data sintetis (AGENTS.md §8.2, DATASET_CARD §6).
- 4 sumber dalam `data/raw/provenance.csv` memiliki metadata lengkap; `data/raw/2021kpt290.pdf` rusak dan tidak ada konten yang divalidasi dari sumber ini.
- Potensi bias sumber: resmi (KPU), domain hukum (Indonesian Legal Reasoning QA), periode (beberapa dokumen dari 2021), bahasa (hanya Bahasa Indonesia).

Handoff: dataset final tersimpa di `data/processed/{train,validation,test}.jsonl`; Anggota 2 dapat memuat dataset tanpa error (diverifikasi pada M1-T04-S04).

## 2. Sumber yang disepakati

| Sumber | Status | Catatan |
|---|---|---|
| Dokumen & data resmi: KPU, Bawaslu, BPIP, DPR, JDIH BPK, SIKD-APBD | Bahan utama QA custom 4 modul | Periksa hak penggunaan/status dokumen saat eksekusi |
| IndoMMLU (subtask Civics/PKN) — https://huggingface.co/datasets/indolem/IndoMMLU | **Tunda** | Isu lisensi MIT vs CC BY-NC-SA harus diklarifikasi dulu |
| Indonesian Legal Reasoning & Instruction QA (CC BY 4.0) — https://huggingface.co/datasets/DahonoLabs/Indonesian-Legal-Reasoning-QA | Pendukung | Hanya bagian aturan/hukum yang relevan & tervalidasi |
| Indonesian Political News (Cleaned) | **Bukan inti** | Korpus berita, bukan instruksi-jawaban; cadangan bila kebutuhan jelas dan hak penggunaan selesai |

## 3. Skema baris JSONL (target)

Setiap baris minimal memuat:

```json
{
  "module_id": 1,
  "topic": "pembagian-kekuasaan",
  "source_title": "Contoh Sumber Resmi",
  "source_url": "https://contoh.go.id/halaman",
  "access_date": "2026-11-22",
  "split": "train",
  "messages": [
    {"role": "system", "content": "Anda Nalar Warga, tutor literasi politik..."},
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]
}
```

Format mengikuti chat template **Qwen2.5-3B-Instruct** (`system + user + assistant`), siap untuk pipeline **Unsloth + QLoRA**. Struktur multi-turn minimal; fokus awal single-turn edukatif.

## 4. Jenis konten yang diperlukan

Konten yang baik untuk dataset edukasi ini umumnya mencakup:
- penjelasan prosedural dan konseptual yang cukup untuk dijawab ulang dengan bahasa awam
- referensi yang memungkinkan pengecekan atau pelacakan
- materi dengan konteks yang jelas, bukan klaim tunggal tanpa dasar
- variasi pertanyaan pengguna yang mungkin muncul di kanal edukasi

## 5. Kualitas dan pemeriksaan yang diperlukan

Sebelum data digunakan, tim harus memeriksa:
- relevansi dengan empat modul dan literasi informasi
- kejelasan bahasa
- tanda-tanda bias sumber atau periode
- duplikasi dan kerentanan kebocoran train-test
- kecocokan format dengan pipeline fine-tuning yang dipilih
- status peraturan, angka, dan dokumen referensi, karena banyak bahan bersifat berubah

Dataset juga harus disertai pemeriksaan manusia terhadap pasangan instruksi-jawaban sebelum diekspor sebagai bahan training, bila memang rencana proyek memakainya.

## 6. Prasyarat sebelum eksekusi pipeline

Pipeline dataset dijalankan per Sub-issue (Anggota 1) melalui siklus Planning → persetujuan → Execution. Jangan membuat data dummy seolah-olah data nyata.

## 7. Batasan yang dicatat

- Ukuran dataset yang besar belum menjamin kualitas untuk tugas edukasi ini.
- Artikel berita atau korpus umum bukan otomatis dataset instruksi-jawaban yang siap pakai.
- Bahan resmi perlu diperiksa waktu rujukan, status, dan cara penggunaan yang diizinkan.
- Beberapa sumber mungkin tidak boleh digunakan sebelum izin, lisensi, atau ketentuan penggunaannya diklarifikasi.

## 8. Dokumentasi yang harus menyertai dataset

Sebaiknya disediakan atau disiapkan minimal:
- asal tiap komponen
- tanggal pemeriksaan
- catatan lisensi dan ketentuan penggunaan
- daftar modul yang dituju
- catatan pembersihan dan konversi
- statistik singkat tentang jumlah dan distribusi materi
- catatan validasi manusia dan kelemahan yang diketahui

## 9. Status legal dan lisensi

Tidak ada pernyataan final bahwa seluruh kandidat dataset boleh digunakan. Tim wajib memeriksa dan mendokumentasikan kembali lisensi, hak cipta, ketentuan penggunaan, dan status dokumen sebelum data dimasukkan ke pipeline.

## 10. Pembaruan kartu dataset

Kartu ini harus diperbarui setiap kali:
- dataset komponen berubah
- format berubah
- metode kurasi berubah
- dataset mencapai tahap final setelah disetujui
- ditemukan kelemahan penting yang memengaruhi penggunaan

Kartu dataset adalah bagian dari dokumentasi proyek, bukan dokumen sekali jadi.
