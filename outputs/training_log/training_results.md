# Hasil Training Utama Fine-Tuning QLoRA — M2-T04-S02

**Subtask:** M2-T04-S02 (Anggota 2) · **Tanggal:** 2026-11-27

## 1. Konfigurasi Aktual
- num_train_epochs: 3
- per_device_train_batch_size: 1
- gradient_accumulation_steps: 4
- effective_batch_size: 4
- learning_rate: 0.0001
- max_seq_length: 2048
- lora_r: 16
- lora_alpha: 32
- lora_dropout: 0.05
- target_modules: ['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj']
- seed: 42
- save_strategy: epoch
- save_total_limit: 3
- eval_strategy: epoch
- bf16: True

## 2. Hasil
- Status: **PASS**
- Train losses: [2.3176, 1.6358, 1.4864, 1.6077, 1.2195, 1.3527, 1.3368, 1.2446, 1.0056, 1.1105, 1.4249, 1.0714]
- Eval losses: [1.3158, 1.2802, 1.2636]
- NaN/Inf: False
- Puncak VRAM: 2.797 GiB
- Durasi total: 73.1 s
- Parameter terlatih: 29933568 / 1830055936 (1.6357%)
- Checkpoint dirs: ['checkpoint-12', 'checkpoint-4', 'checkpoint-8']

## 3. Kendala
VRAM lokal 4 GiB; smoke test S01 puncak 3.504 GiB. Training penuh berisiko OOM. Jika OOM, checkpoint terakhir yang tersimpan (save_strategy=epoch) tetap dapat dipakai.
- Abort reason: -

## 4. Artefak
- Checkpoint: `outputs/checkpoints/checkpoint-*/` + `outputs/checkpoints/final/`
- Log: `outputs/training_log/training_results.json` + `.md`
- Trainer state: outputs\checkpoints\checkpoint-8\trainer_state.json

## 5. Batasan
- Tidak memilih checkpoint terbaik (M2-T04-S04), tidak analisis overfitting mendalam (M2-T04-S03), tidak merge/export (M2-T05).
- VRAM lokal 4 GiB; hasil tidak menjamin training ulang di hardware sama tanpa penyesuaian.
