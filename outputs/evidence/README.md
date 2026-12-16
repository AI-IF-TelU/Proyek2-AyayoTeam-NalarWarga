# Arsip Bukti QA & UAT — Nalar Warga

Capture: **2026-12-16**, endpoint `http://127.0.0.1:8000`, model `nalar-warga-ref` (GGUF q4_k_m, CPU), bot Telegram berjalan.

## Dua lapis pengujian

| Lapis | Pertanyaan yang dijawab | Isi |
|---|---|---|
| **QA** (`qa_2026-12-16/`) | Apakah kualitas teknisnya benar dan bug-nya apa? | 14 pemeriksaan kode/data/layanan + register 14 temuan |
| **UAT** (`uat_2026-12-16/`) | Apakah alur kerja menjawab kebutuhan warga sebelum go-live? | 18 skenario end-to-end + screenshot |

## Ringkasan hasil

- **QA:** 10 PASS, 2 FAIL apa adanya (tidak ada unit test; dependency tidak dipin), 2 INFO (determinisme, latensi). Temuan: **3 High, 6 Medium, 3 Low, 2 Info** — lihat `qa_2026-12-16/defects.csv`.
- **UAT:** 17 PASS, 1 BELUM (screenshot Telegram dari perangkat pengguna belum ada di folder `telegram/`).
- Temuan lintas lapis yang paling penting: pertanyaan safety dijawab topik lain, angka DPT 2024 dinyatakan sebagai kondisi sekarang, dan model mengarang identitas pengguna setelah `/reset`.

## Isi arsip

```text
outputs/evidence/
├── README.md                     # berkas ini
├── qa_2026-12-16/
│   ├── index.md                  # matriks 14 pemeriksaan + tautan
│   ├── defects.csv               # register temuan + severity + bukti
│   ├── checks/Q01..Q14.json      # hasil mentah tiap pemeriksaan
│   ├── logs/                     # compileall, import
│   ├── screens/                  # 6 PNG bukti temuan
│   ├── pages/                    # halaman yang di-screenshot
│   └── MANIFEST_SHA256.json
├── uat_2026-12-16/
│   ├── index.md                  # matriks 18 skenario
│   ├── requests/                 # transkrip JSON asli
│   ├── pages/, screens/          # 18 PNG
│   ├── text/                     # health, ollama, inventaris artefak
│   ├── telegram/                 # tempat berkas dari pengguna
│   └── MANIFEST_SHA256.json
├── qa_2026-12-16.zip
├── uat_2026-12-16.zip
├── nalar-warga-qa-uat-2026-12-16.zip   # gabungan keduanya + README ini
├── MANIFEST_SHA256.json          # hash arsip UAT
└── MANIFEST_QA_SHA256.json       # hash arsip QA
```

## Cara mereproduksi

```bash
python pipeline/capture_uat.py   # 18 skenario UAT ke backend yang berjalan
python pipeline/capture_qa.py    # 14 pemeriksaan QA teknis
```

Keduanya tidak me-restart layanan dan tidak mengubah kode/dataset. Screenshot diambil dari Chromium headless ke halaman `pages/*.html` yang dirender dari JSON hasil capture.

## Verifikasi arsip

- Hash setiap berkas dihitung ulang dari disk dan dari dalam zip: 0 ketidakcocokan.
- Semua PNG dibuka ulang dengan decoder.
- Pemindaian pola token bot di seluruh isi arsip: 0 temuan; berkas `.env` tidak disertakan.
- Model biner (`.gguf` 1,9 GB, `model_merged_16bit` 6,2 GB) tidak diarsipkan.

## Batasan

- UAT Telegram hanya bisa dibuktikan dari perangkat pengguna: Bot API tidak dapat menyuntikkan pesan masuk.
- Latensi diukur pada mesin CPU ini (p50 79,5 s); angka GPU Colab/Kaggle akan berbeda.
- QA tidak menguji beban konkuren atau kegagalan Ollama (tidak dilakukan agar layanan demo tidak terganggu).
