# Rancangan Metode Fine-Tuning — M2-T03-S02

Tanggal: 2026-11-27
Anggota: Dzaki Alwan Firjatullah (Anggota 2)
Subtask: M2-T03-S02 — Evaluasi LoRA vs QLoRA dan konfigurasi target_modules

## 1. Evaluasi LoRA vs QLoRA
Metode terpilih: QLoRA (4-bit NF4 + adapter LoRA)

Alasan:
QLoRA menghemat VRAM secara signifikan pada base ~3B dibanding LoRA biasa; cocok untuk GPU berbagi (Colab/Kaggle T4) dan VRAM lokal terbatas (4 GiB). Sesuai keputusan final docs/TECH_STACK.md Bagian 1, 4, 5.

Detail:
- vram_lokal_gib: 4.0
- vram_target_rencana_gib: 8.0
- training_device: cloud (Colab/Kaggle T4), sesuai keputusan M2-T01-S01
- komputasi_dtype: bf16
- quantization_base: 4-bit NF4

## 2. Arsitektur Qwen2.5-3B-Instruct
- hidden_size: 2048
- intermediate_size: 11008
- num_layers: 36
- base_params_b: 3.09

## 3. Target Modules
Attention: q_proj, k_proj, v_proj, o_proj
MLP: gate_proj, up_proj, down_proj
Semua: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj
Catatan: Nama modul perlu diverifikasi ulang terhadap model aktual saat training dijalankan (build torch CPU-only saat ini mencegah pemuatan model).

## 4. Estimasi Parameter Terlatih (LoRA, r=16)
Attention-only: 18,874,368 parameter (0.6108% dari base)
Attention + MLP: 63,995,904 parameter (2.0711% dari base)
Base model: 3,090,000,000 parameter (~3.09 B)
Catatan: Estimasi teoretis berdasarkan arsitektur config, bukan hasil pengukuran aktual training.

## 5. Status Persetujuan Konfigurasi
Status: BELUM_DISETUJUI
Catatan: Konfigurasi metode + target_modules perlu direview dan disetujui tim sebelum melanjutkan ke M2-T03-S03. Cakupan target_modules (attention-only vs attention + MLP) perlu konfirmasi karena memengaruhi parameter terlatih dan VRAM.

## 6. Artefak
- JSON: outputs\rancangan_metode_fine_tuning.json
- Markdown: laporan ini
