# Verifikasi Reload Model & Inference Uji — M2-T05-S01

**Subtask:** M2-T05-S01 (Anggota 2) · **Tanggal:** 2026-11-27

## 1. Status Reload
- Status: **PASS**
- Adapter loaded: True | key_mismatch: False
- Tokenizer OK: True
- Reload error: -

## 2. Adapter Config
- Base model: unsloth/Qwen2.5-3B-Instruct-unsloth-bnb-4bit
- r=16, alpha=32, dropout=0.05
- Target modules: ['o_proj', 'down_proj', 'k_proj', 'v_proj', 'up_proj', 'gate_proj', 'q_proj']
- peft_version (train): 0.22.0

## 3. Inference Uji (4 Modul)
### Modul 1 — dasar-politik
- Prompt: Apa bedanya DPR, DPD, dan DPRD?
- Response: Kita mulai dari yang paling atas, yakni Dewan Perwakilan Rakyat Daerah (DPRD). DPRD dibentuk untuk memastikan bahwa daerah memiliki representasi dalam tingkat provinsi, kabupaten/kota. DPRD terdiri dari 250 orang di seluruh Indonesia, diisi oleh 1 dari setiap 300,000 penduduk. Misinya adalah mewadah...

### Modul 2 — kebijakan-anggaran
- Prompt: Bagaimana APBD berhubungan dengan pembangunan jalan di daerah?
- Response: Kita lihat dulu bagaimana APBD itu sendiri. Ada 2 jenis APBD, yaitu APBD Pemkot dan APBD Pemkab. APBD tersebut digunakan untuk membiayai program-program pemerintahan. Misalnya pengadaan barang dan jasa, pemeliharaan sarana dan prasarana, hibah kepada masyarakat, dll.

Berdasarkan pasal 74 UU No. 23 ...

### Modul 3 — pemilu
- Prompt: Apa itu politik uang atau serangan fajar dalam pemilu?
- Response: Politik uang adalah dana yang digunakan untuk mendukung kampanye di pemilu. Serangan fajar adalah cara bagi paslon mendapatkan dukungan dari masyarakat.

### Modul 4 — partisipasi
- Prompt: Bagaimana warga menyampaikan aspirasi melalui Musrenbang?
- Response: Musrenbang (Masyarakat Berkesempatan Mengusulkan) dibentuk untuk mendengarkan aspirasi masyarakat.

## 4. Dependensi
- python: 3.14.0
- torch: 2.14.1+cu126
- cuda_build: 12.6
- cuda_available: True
- device: NVIDIA GeForce RTX 3050 Ti Laptop GPU
- unsloth: 2026.11.12
- transformers: 5.17.0
- peft: 0.22.0

## 5. Batas
Tidak merge/export GGUF (M2-T05-S02), tidak evaluasi kualitas (M4-T03). Output inference hanya verifikasi reload, bukan klaim kualitas.

## 6. Artefak
- `outputs/reload_verification/reload_results.json`
- `outputs/reload_verification/reload_results.md` (laporan ini)
