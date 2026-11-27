# Pemilihan & Penyimpanan Artefak Model Terbaik — M2-T04-S04

**Subtask:** M2-T04-S04 (Anggota 2) · **Tanggal:** 2026-11-27

## 1. Perbandingan Checkpoint
| Checkpoint | Epoch | Eval Loss |
|---|---|---|
| checkpoint-4 | 1 | 1.3158 |
| checkpoint-8 | 2 | 1.2802 |
| checkpoint-12 | 3 | 1.2636 |

## 2. Checkpoint Terpilih
- **checkpoint-12** (eval_loss = 1.2636 — terendah)
- Kriteria: validation loss terendah (objektif, terukur)

## 3. File di `outputs/model_final/`
- adapter_config.json (1416 bytes, sha256=b86436ca32d2648f...)
- adapter_model.safetensors (119801528 bytes, sha256=525814af35fa5a6b...)
- chat_template.jinja (2561 bytes, sha256=8aa40ce145adb73c...)
- tokenizer.json (11422166 bytes, sha256=6b4360dd6a184650...)
- tokenizer_config.json (4607 bytes, sha256=5d255602536c928a...)
- training_config.json (3884 bytes, sha256=09518a70c69c86d0...)

## 4. Verifikasi
- Status: **PASS**
- File hilang: []
- Hash cocok: True

## 5. Batas Klaim
Pemilihan berdasarkan val loss pada dataset validation kecil (n=2) — tidak representatif. Tidak mengklaim kualitas model. Evaluasi kualitas ranah Anggota 4 (M4-T03).

## 6. Artefak
- `outputs/model_final/` (adapter + tokenizer + config + MANIFEST_SHA256.json + selection_report)
