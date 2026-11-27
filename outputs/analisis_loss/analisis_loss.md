# Analisis Kurva Loss & Resource Usage — M2-T04-S03

**Subtask:** M2-T04-S03 (Anggota 2) · **Tanggal:** 2026-11-27

## 1. Sumber Data
- Log: `outputs\checkpoints\checkpoint-12\trainer_state.json` (log_history 15 entri: 12 train + 3 eval)
- Konfigurasi/resource: `outputs\training_log\training_results.json`

## 2. Tabel Metrik per Step (Train)
| Step | Epoch | Train Loss | Grad Norm | LR |
|---|---|---|---|---|
| 1 | 0.25 | 2.3176 | 3.7406 | 0.0001 |
| 2 | 0.5 | 1.6358 | 2.2096 | 9.166666666666667e-05 |
| 3 | 0.75 | 1.4864 | 3.3268 | 8.333333333333334e-05 |
| 4 | 1.0 | 1.6077 | 2.8535 | 7.500000000000001e-05 |
| 5 | 1.25 | 1.2195 | 1.8039 | 6.666666666666667e-05 |
| 6 | 1.5 | 1.3527 | 2.4867 | 5.833333333333334e-05 |
| 7 | 1.75 | 1.3368 | 1.6138 | 5e-05 |
| 8 | 2.0 | 1.2446 | 1.6783 | 4.166666666666667e-05 |
| 9 | 2.25 | 1.0056 | 1.3377 | 3.3333333333333335e-05 |
| 10 | 2.5 | 1.1105 | 1.5253 | 2.5e-05 |
| 11 | 2.75 | 1.4249 | 1.4299 | 1.6666666666666667e-05 |
| 12 | 3.0 | 1.0714 | 1.2948 | 8.333333333333334e-06 |

## 3. Tabel Metrik per Epoch (Eval)
| Step | Epoch | Eval Loss |
|---|---|---|
| 4 | 1.0 | 1.3158 |
| 8 | 2.0 | 1.2802 |
| 12 | 3.0 | 1.2636 |

## 4. Analisis Diagnostik
- Train loss: 2.3176 -> 1.0714 (turun)
- Eval loss: 1.3158 -> 1.2636 (turun)
- Spike (>0.2 dari step sebelumnya): [{'step': 11, 'loss': 1.4249, 'delta': 0.3144, 'prev_loss': 1.1105}]
- Indikasi overfitting (eval naik + train turun): False
- Indikasi underfitting (train & eval > 2.0): False

## 5. Resource Usage
- Puncak VRAM: 2.797 GiB
- Durasi total training: 73.105 s

## 6. Batas Klaim (WAJIB)
Analisis ini hanya memeriksa kurva loss (training & validation metric). Penurunan loss TIDAK membuktikan kualitas jawaban/penalaran model membaik. Evaluasi kualitas adalah ranah pengujian terpisah (Anggota 4, M4-T03). Dataset validation kecil (n=2) sehingga metrik tidak representatif.

## 7. Artefak
- Grafik: `outputs/analisis_loss/loss_curves.png`
- JSON: `outputs/analisis_loss/analisis_loss.json`
- Markdown: laporan ini
