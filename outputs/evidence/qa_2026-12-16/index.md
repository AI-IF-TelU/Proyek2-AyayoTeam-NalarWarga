# Bukti QA Teknis — Nalar Warga

Capture 2026-12-16 · endpoint `http://127.0.0.1:8000` · data `data/sft_v21`, `data/kb`

## Matriks pemeriksaan

| Check | Area | Metode | Hasil | Bukti |
|---|---|---|---|---|
| Q01 | Build | compileall backend+pipeline | **PASS** | [checks/Q01.json](checks/Q01.json) |
| Q02 | Build | import 4 modul backend | **PASS** | [checks/Q02.json](checks/Q02.json) |
| Q03 | Kontrak HTTP | /health, /chat (kosong, spasi, >2000, sesi baru), /reset | **PASS** | [checks/Q03.json](checks/Q03.json) |
| Q04 | Test otomatis | cari tests/ dan test_*.py | **FAIL** | [checks/Q04.json](checks/Q04.json) |
| Q05 | Data | hitung split, duplikat, kebocoran id/pertanyaan | **PASS** | [checks/Q05.json](checks/Q05.json) |
| Q06 | Data | alignment KB 5.820 chunk vs embedding 384-d | **PASS** | [checks/Q06.json](checks/Q06.json) |
| Q07 | Retrieval | 8 query, hit@3 + sumber teratas | **PASS** | [checks/Q07.json](checks/Q07.json) |
| Q08 | Stabilitas | 2 request identik, Jaccard token | **INFO** | [checks/Q08.json](checks/Q08.json) |
| Q09 | Kinerja | latensi 44 run live (p50/p95) | **INFO** | [checks/Q09.json](checks/Q09.json) |
| Q10 | Kontrak respons | 44 jawaban: kosong/error/sumber | **PASS** | [checks/Q10.json](checks/Q10.json) |
| Q11 | Dependency | pin versi requirements | **FAIL** | [checks/Q11.json](checks/Q11.json) |
| Q12 | Keamanan | pola token + log isi pesan | **PASS** | [checks/Q12.json](checks/Q12.json) |
| Q13 | Kualitas model | statistik rubrik 24 test | **INFO** | [checks/Q13.json](checks/Q13.json) |
| Q14 | Cakupan | endpoint OpenAPI vs yang diuji | **PASS** | [checks/Q14.json](checks/Q14.json) |

## Bug dan risiko

Lihat `defects.csv` (14 temuan: 3 High, 6 Medium, 3 Low, 2 Info).

Severity: **High** = salah/berbahaya bagi pengguna atau melanggar guardrail; **Medium** = menurunkan kualitas jawaban/kinerja; **Low** = maintainability/rahasia; **Info** = perlu dicatat.

## Catatan metode

- Semua hasil berasal dari eksekusi nyata 2026-12-16; tidak ada angka yang diisi manual.
- Q04 dan Q11 sengaja FAIL: kondisi apa adanya, bukan kegagalan capture.
- Q12 PASS setelah koreksi: kemunculan string `TELEGRAM_BOT_TOKEN=` di dalam kode bukan kebocoran; `.env` runtime dicatat sebagai risiko (QA-D12).
