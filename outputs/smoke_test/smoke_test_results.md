# Hasil Smoke Test Fine-Tuning QLoRA — M2-T04-S01

**Subtask:** M2-T04-S01 (Anggota 2) · **Tanggal:** 2026-11-27

## 1. Konfigurasi Smoke Test
- max_steps: 10
- subset_train: 8
- subset_val: 2
- per_device_train_batch_size: 1
- gradient_accumulation_steps: 1
- max_seq_length: 2048
- learning_rate: 0.0001
- lora_r: 16
- lora_alpha: 32
- lora_dropout: 0.05
- target_modules: ['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj']

## 2. Hasil
- Status: **ABORT**
- Loss per step: [1.9393, 1.444, 1.6132, 2.1201, 1.5864, 1.453, 1.7083, 1.9702, 1.1499, 0.656]
- NaN/Inf terdeteksi: False
- Eval loss: 1.3607
- Puncak VRAM: 3.504 GiB (batas 3.5 GiB)
- Durasi total train: 12.84 s
- Rata-rata durasi/step: 0.786 s
- Parameter terlatih: 29933568 / 1830055936 (1.6357%)

## 3. Kriteria Abort
- OOM (torch.cuda.OutOfMemoryError) -> hentikan + laporan
- loss=nan/inf pada step manapun -> hentikan + laporan
- puncak VRAM > 3.5 GiB -> hentikan + laporan
- Abort reason: puncak VRAM 3.504 GiB > batas 3.5 GiB

## 4. Interpretasi
Smoke test dihentikan: puncak VRAM 3.504 GiB > batas 3.5 GiB. Perlu penyesuaian konfigurasi (mis. turunkan max_seq_length atau batch size) sebelum training utama (M2-T04-S02). Jangan mengubah konfigurasi sendiri; laporkan ke tim.

## 5. Artefak
- `outputs/smoke_test/smoke_test_results.json`
- `outputs/smoke_test/smoke_test_results.md` (berkas ini)
- `outputs/smoke_test/smoke_test_config.json`

## 6. Batasan
- Smoke test pada subset kecil (8 train + 2 val), tidak representatif untuk kualitas model.
- Tidak menyimpan adapter sebagai artefak training utama (smoke test saja).
- VRAM lokal 4 GiB; hasil tidak menjamin training penuh di hardware yang sama tanpa penyesuaian.
