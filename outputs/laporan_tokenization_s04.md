# Laporan Tokenization QLoRA — M2-T03-S04

Tanggal: 2026-11-27
Anggota: Dzaki Alwan Firjatullah (Anggota 2)
Subtask: M2-T03-S04 — Pipeline tokenization QLoRA (tanpa training penuh)

Model: Qwen/Qwen2.5-3B-Instruct
Dataset: data/processed/{train,validation,test}.jsonl (flat QA, konversi ke messages saat pemuatan)
Max seq length: 2048
Chat template: Qwen2.5 (system -> user -> assistant, add_generation_prompt=False)
Label masking: train_on_responses_only: system/user/special = -100, assistant = token id
Pad token: eos_token (Qwen2.5 tidak punya pad_token terpisah)

## 1. Statistik Per Split
### train
- Jumlah sampel: 16
- Panjang token min/max/mean: 168 / 240 / 200.38
- Sampel ter-truncasi: 0 (0.0%)

### validation
- Jumlah sampel: 2
- Panjang token min/max/mean: 198 / 223 / 210.5
- Sampel ter-truncasi: 0 (0.0%)

### test
- Jumlah sampel: 2
- Panjang token min/max/mean: 211 / 215 / 213.0
- Sampel ter-truncasi: 0 (0.0%)

## 2. Verifikasi Label Masking (Sampel train[0])
Prompt (sebelum assistant) semua -100: True
Assistant (dari posisi 138) semua != -100: True
Total token dihitung loss: 81
Total token -100 (tidak dihitung loss): 138
Tidak ada NaN: True

## 3. Catatan
Dataset pakai flat schema (question/answer), konversi ke messages dilakukan saat pemuatan. Build torch CPU-only: tidak ada pemuatan model 3B dan tidak ada training. Verifikasi runtime (smoke test training) adalah M2-T04-S01 di cloud T4.

## 4. Artefak
- JSON: outputs\laporan_tokenization_s04.json
- Markdown: laporan ini
