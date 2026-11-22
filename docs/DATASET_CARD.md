# DATASET CARD — NALAR WARGA

**Status dokumentasi:** keputusan dataset final — sumber, format, dan metode kurasi sudah disepakati tim.
**Tujuan kartu dataset:** mencatat kelahiran dataset secara terstruktur.

## 1. Ringkasan

Dataset **Nalar Warga** adalah satu file **JSONL hasil kurasi berisi 300–500 pasangan QA tervalidasi** berbahasa Indonesia untuk edukasi literasi politik. Data terbagi pada 4 modul utama plus kemampuan lintas modul (literasi informasi), dan setiap baris menyimpan metadata sumber: `topic`, `source_title`, `source_url`, `access_date`.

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
