# DATASET CARD — NALAR WARGA v2.1

**Status:** dataset final v2.1 **dibangun 2026-12-14** pada Kaggle (GPU T4): **236 QA tervalidasi**, split 188/24/24. Angka di bawah dibaca dari `data/sft_v21/manifest.json` dan `outputs/reports/dataset_validation.json`.
**Pengganti:** dataset v3/v5 (`data/processed`, `data/processed_grounded`) **dihapus** pada 2026-12-12 dan tidak dipakai lagi. Tidak ada arsip dataset lama di repository ini.

## 1. Ringkasan

Dataset: pasangan QA berbahasa Indonesia untuk edukasi literasi politik, dibangun dari 20 dokumen resmi.

| Item | Aktual |
|---|---|
| Total baris | **236** |
| Modul 1 (dasar politik & pemerintahan) | **118** |
| Modul 3 (pemilu & literasi pemilih) | **118** |
| Modul 4 (partisipasi & pengawasan publik) | **0** — generation berhenti karena batas waktu sebelum modul 4 disampling |
| Split | train **188** / validation **24** / test **24** |
| Jenis pertanyaan | 8 jenis, 28–30 baris per jenis |
| Review manusia | belum — `human_reviewed=false`, `review_status="auto_validated"` |
| Format | JSONL `messages` (system → user → assistant), jawaban prosa, `evidence`, metadata halaman |

Angka aktual selalu dibaca dari `data/sft_v21/manifest.json`. Bila file itu tidak ada, dataset final belum dibangun.

## 2. Sumber (20 dokumen resmi)

15 sumber lama (teks sudah ada di `data/interim/ocr/`):

UUD 1945; UU 23/2014; UU 15/2011; UU 7/2017; UU 2/2008; UU 2/2011; UU 14/2008; PP 61/2010;
Buku Pintar Pemilu dan Demokrasi (KPU); Buku Sistem Politik Indonesia; Dasar-Dasar Ilmu Politik;
Pendidikan Politik dalam Dinamika Kehidupan Politik; Pendidikan Politik sebagai Proses Belajar;
Politik Uang di Indonesia; How Everyday Life Matters (terjemahan).

5 sumber baru (diunduh 2026-12-12, teks di `data/interim/ocr_v21/`):

| `doc_id` | Sumber | URL | Modul utama |
|---|---|---|---|
| `bawaslu_parmas_2019` | Serial Evaluasi Penyelenggaraan Pemilu Serentak 2019: Perihal Partisipasi Masyarakat | https://www.bawaslu.go.id/sites/default/files/publikasi/PARMAS%20EBOOK.pdf | 4 |
| `bawaslu_pusat_pengawasan_2017` | Panduan Pusat Pengawasan Partisipatif | https://www.bawaslu.go.id/sites/default/files/publikasi/panduan%20pengawasan_Rev_3%2Bbled%26cris.pdf | 4 |
| `bawaslu_perbawaslu_2_2023` | Peraturan Bawaslu Nomor 2 Tahun 2023 tentang Pengawasan Partisipatif | https://peraturan.bpk.go.id/Download/322122/Peraturan%20Bawaslu%20Nomor%202%20Tahun%202023.pdf | 4 |
| `kpu_pedoman_pendidikan_pemilih` | Buku Pedoman Pendidikan Pemilih (KPU) | https://www.kpu.go.id/koleksigambar/Buku_Pedoman_Pendidikan_Pemilih.pdf | 3 |
| `kpu_indeks_partisipasi_2024` | Indeks Partisipasi Pemilu 2024 (KPU) | https://siparmas.kpu.go.id/SiparmasFILE/DokumenModul/Dokumen-Modul-1107WIB171627.pdf | 3 |

Metadata lengkap: `docs/SOURCES.json` dan `data/sft_v21/source_manifest.json` (`doc_id`, judul, URL, file OCR, modul, `access_date`).

## 3. Ekstraksi dan audit OCR

| Item | Nilai aktual |
|---|---|
| Dokumen | 20 (semua `status=ok`) |
| Halaman | 3.099 |
| Karakter (manifest) | 5.095.645 |
| Karakter setelah normalisasi | 4.986.538 |
| Halaman flagged | **190** |
| Override manual | 0 |
| Tesseract `ind` | tidak tersedia di mesin build; 5 PDF baru sudah punya text layer |
| Koreksi `SISTEM ITI IK` | 0 tersisa; `SISTEM POLITIK INDONESIA` ditemukan |

Halaman flagged (pendek, rasio alfabet rendah, token rusak, simbol berlebih) **tidak** masuk knowledge base
kecuali ada override di `data/sft_v21/ocr_overrides.json`. Laporan:
`outputs/reports/ocr_audit.json`, `outputs/reports/ocr_flagged_pages.csv`.

## 4. Knowledge base

| Item | Nilai aktual |
|---|---|
| Chunk | **5.844** (unik) |
| Modul 1 / 3 / 4 | **3.066 / 1.965 / 813** |
| Panjang chunk | median 864 karakter; maksimum 1.199; tidak melintasi halaman |
| Near-duplicate dibuang | 369 (cosine ≥0,95) |
| Embedding | `intfloat/multilingual-e5-small`, `[5844, 384]`, float32, L2-normalized |
| File | `data/kb/kb_all.jsonl`, `embeddings_all.npy`, `manifest.json` |

`kb_eval.jsonl` + `embeddings_eval.npy` dibangun ulang dengan
`python -m pipeline.build_kb --eval-only` **setelah split**, agar chunk test tidak masuk knowledge base evaluasi.
Pada run final: **5.820 chunk** di `kb_eval` (5.844 − 24 chunk test).

## 5. Skema baris

```json
{
  "id": "nw-v21-00001",
  "module_id": 4,
  "question_type": "procedure",
  "topic": "keterbukaan-informasi-publik",
  "source_title": "UU 14/2008",
  "source_url": "https://peraturan.bpk.go.id/",
  "source_file": "data/interim/ocr/uu14_2008_keterbukaan_informasi.txt",
  "page_start": 5,
  "page_end": 5,
  "access_date": "2026-12-11",
  "chunk_id": "uu14_2008_keterbukaan_informasi-p0005-c01",
  "chunk_text": "...",
  "question": "...",
  "answer": "...",
  "evidence": ["kutipan persis 1", "kutipan persis 2"],
  "confidence": "high",
  "messages": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "answer_style": "prose",
  "generation_method": "sft-v2.1-teacher",
  "source_verified": true,
  "validation_status": "valid",
  "human_reviewed": false,
  "review_status": "auto_validated",
  "reviewed_by": "",
  "reviewed_at": null,
  "review_note": "Lolos validasi otomatis pipeline v2.1; menunggu review manusia."
}
```

Aturan penting: `messages[2].content == answer`; `messages[0].content == backend.prompts.ANSWER_CONTRACT`;
tidak ada label `Inti:`/`Batas:`/`Sumber:`; pertanyaan 4–30 kata; jawaban 18–220 kata; `evidence` 1–3 kutipan
persis dari `chunk_text`.

## 6. Hasil build final (Kaggle T4, 2026-12-14)

Notebook sel 1.0 menjalankan urutan build otomatis di Kaggle. Profil run final (`notebooks/nalar-warga-final.ipynb`):
`GEN_LIMIT=350` (kuota 144/143/63), teacher Qwen2.5-3B-Instruct 4-bit, `max_new_tokens=512`, batch 4, satu GPU.

| Tahap | Hasil |
|---|---|
| Smoke teacher | 5 baris valid / 24 percobaan; generation dilanjutkan |
| Generation | 1.307 percobaan → 243 baris valid (acceptance 19%); alasan tolak terbanyak `evidence_bukan_kutipan` |
| Batas waktu | **berhenti di 5,5 jam** (20.000 detik), sebelum modul 4 dijadwalkan |
| Validasi | 236 baris setelah dedup `chunk_id`; 236/236 lolos validator, 0 kebijakan gagal |
| Split | 188 / 24 / 24, satu QA per `chunk_id`, seed 42, stratifikasi 8 jenis pertanyaan |
| `kb_eval` | 5.820 chunk (24 chunk test dibuang) |

Konsekuensi yang harus dilaporkan apa adanya:

1. **Dataset 236 baris < target 300–500.** Tidak ada padding, baris sintetis, atau baris dari `kb_all`.
2. **Modul 4 kosong.** Chunk modul 4 tersedia (813 di KB), tetapi generation belum sampai ke modul itu.
3. **Review manusia belum.** Semua baris `auto_validated`; belum ada `decisions.csv`.

Log per tahap: `outputs/logs/` (di artefak run; folder log tidak di-commit).

## 7. Review manusia

- Baris hasil generation otomatis: `human_reviewed=false`, `review_status="auto_validated"`.
- `human_reviewed=true` hanya sah bila `reviewed_by` dan `reviewed_at` terisi; validator menolak selain itu.
- Alur: `python -m pipeline.review_dataset queue --n 100 --out outputs/review/queue.csv`,
  isi kolom `decision` (`accept`/`edit`/`reject`) + `note`, lalu
  `python -m pipeline.review_dataset apply --decisions outputs/review/decisions.csv --reviewer <nama>`.
- Review dilakukan **sebelum split**; setelah `apply`, jalankan ulang `split_dataset`.

## 8. Cara membangun ulang

```bash
python -m pipeline.fetch_sources
python -m pipeline.audit_ocr --check
python -m pipeline.build_kb --min-chunks 3000
python -m pipeline.build_sft --teacher hf:Qwen/Qwen2.5-7B-Instruct \
  --fallback-teacher hf:Qwen/Qwen2.5-3B-Instruct
python -m pipeline.validate_sft --input data/sft_v21/rows_raw.jsonl --strict
python -m pipeline.split_dataset
python -m pipeline.validate_dataset --strict
python -m pipeline.build_kb --eval-only
```

## 9. Keterbatasan

- Kualitas QA bergantung pada teacher model dan chunk; validator otomatis bukan pengganti review manusia.
- 190 halaman flagged mengurangi cakupan sumber.
- Status peraturan dapat berubah; baris terkait memerlukan verifikasi tanggal.
- Dataset **tidak boleh diklaim 300–500 baris atau `human_reviewed`** sampai manifest/validator menunjukkan hasilnya; pada run final angkanya 236 baris `auto_validated`.
- Run resmi memakai `--no-embeddings`; validasi ulang lokal dengan embedding aktif (`--strict`) menandai **1 pasangan pertanyaan dengan cosine >0,92** (`duplicate_question_cosine=1`) sehingga status strict gagal. Run resmi tidak melihat temuan ini; jangan menganggapnya bersih.
- Modul 4 belum terwakili; pertanyaan partisipasi/pengawasan publik belum punya contoh training.
