# Konfigurasi Training Fine-Tuning QLoRA — M2-T03-S03

Tanggal: 2026-11-27
Anggota: Dzaki Alwan Firjatullah (Anggota 2)
Subtask: M2-T03-S03 — Rancangan hyperparameter fine-tuning QLoRA

Sumber referensi: docs/TECH_STACK.md Bagian 5 (Fine-Tuning — QLoRA)
Model: Qwen/Qwen2.5-3B-Instruct
Dataset: data/processed/{train,validation,test}.jsonl (train=16, validation=2, test=2, M2-T03-S01)
Target modules: outputs/rancangan_metode_fine_tuning.json (M2-T03-S02)

## 1. Hyperparameter Awal
- metode: QLoRA (4-bit NF4 + adapter LoRA)
- quantization_base: 4-bit NF4
- compute_dtype: bf16
- lora_r: 16
- lora_alpha: 32
- lora_dropout: 0.05
- target_modules_attention: ['q_proj', 'k_proj', 'v_proj', 'o_proj']
- target_modules_mlp: ['gate_proj', 'up_proj', 'down_proj']
- learning_rate: 1e-4 s.d. 2e-4 (nilai final dikunci sebelum smoke test)
- per_device_train_batch_size: 1
- gradient_accumulation_steps: 4
- num_train_epochs: 3
- max_seq_length: 2048
- early_stopping: berdasarkan validation loss
- lr_scheduler: cosine / linear decay, warmup kecil

## 2. Rasional Tiap Parameter
### lora_r
16: kapasitas adapter cukup untuk mengajarkan pola respons tutor edukatif pada domain literasi politik.

### lora_alpha
32 (2 × r): skala penyesuaian adapter. Nilai standar dalam konfigurasi LoRA, seimbang antara kapasitas dan stabilitas konvergensi.

### lora_dropout
0.05: regularisasi ringan. Penting karena dataset kecil (train=16) berisiko overfitting tinggi.

### learning_rate
1e-4 s.d. 2e-4 (rentang TECH_STACK.md): kecepatan konvergensi.

### per_device_train_batch_size
1: konservatif untuk VRAM terbatas.

### gradient_accumulation_steps
4: effective batch size = 1 × 4 × jumlah_device.

### num_train_epochs
3: kecil karena dataset kecil (train=16). Early stopping wajib.

### max_seq_length
2048 (batas bawah rentang TECH_STACK.md 2k–4k).

### early_stopping
berdasarkan validation loss: mencegah overfitting pada dataset kecil.

## 3. Effective Batch Size
Rumus: per_device_train_batch_size × gradient_accumulation_steps × jumlah_device
Per device batch size: 1
Gradient accumulation steps: 4
Jumlah device (asumsi): 1
Effective batch size: 4

## 4. Estimasi VRAM (Teoretis, Tidak Ada Pengukuran Runtime)
- base_model_4bit_nf4_gib: ~1.62 GiB (estimasi: 3.09B params × 4.5 bit/weight / 8 / 1024^3)
- adapter_lora_gib: ~0.02 GiB (estimasi: parameter terlatih attention-only 18,874,368 ≈ 18.9 MB)
- aktivasi_gradien_gib: Tidak dapat dihitung tanpa build torch CUDA + uji runtime; perlu diverifikasi pada smoke test.
- kv_cache_gib: Tidak dapat dihitung tanpa build torch CUDA + uji runtime.
- overhead_runtime_gib: ~1.0 GiB (estimasi KV-cache + runtime, dari S02 parameter_hitung)
- total_perkiraan_gib: ~2.64 GiB (belum termasuk aktivasi dan gradien)
- sumber_rumus: Base 4-bit: params × bit_per_weight / 8 / 1024^3. Adapter LoRA: 2 × r × (fan_in + fan_out) per modul target.
- keterbatasan: Build torch CPU-only mencegah uji konsumsi memori GPU nyata. Semua angka VRAM di atas adalah estimasi teoretis, bukan hasil pengukuran runtime.

## 5. Estimasi Durasi Training (Teoretis)
- estimasi_waktu_training: Tidak dapat ditentukan tanpa uji runtime (build torch CPU-only).
- langkah_training_perkiraan: (16 / 4) × 3 = 12 langkah
- sumber: Kalkulasi teoretis dari ukuran dataset train (16 baris) + effective batch size 4.
- keterbatasan: Waktu aktual perlu diukur pada smoke test (M2-T04-S01) di cloud T4.

## 6. Status Persetujuan
Status: BELUM_DISETUJUI
Catatan: Konfigurasi hyperparameter perlu direview dan disetujui tim sebelum melanjutkan ke M2-T03-S04. Semua angka estimasi VRAM dan durasi memiliki sumber/rumus eksplisit; tidak ada angka dikarangkan. Build torch CPU-only mencegah uji runtime; verifikasi aktual pada smoke test (M2-T04-S01).

## 7. Keterbatasan
- Build torch CPU-only mencegah uji konsumsi memori GPU nyata (torch.cuda.is_available() = False).
- Semua angka estimasi VRAM dan durasi adalah teoretis, bukan hasil pengukuran runtime.
- Tidak ada angka throughput token/detik atau waktu training aktual yang dikarangkan.
- Verifikasi aktual dilakukan pada smoke test (M2-T04-S01) di cloud T4.

## 8. Artefak
- JSON: outputs\konfigurasi_training.json
- Markdown: laporan ini
