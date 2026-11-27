# Deployment Handoff — M2-T05-S02 (Anggota 2 -> Anggota 3)

**Tanggal:** 2026-11-27

## 1. Artefak
- Model merged 16-bit: `outputs/model_merged/` (5.759 GiB)
- Merge method: PEFT merge_and_unload() pada base fp16 lokal (CPU), tanpa double quantization
- Quantization status: BELUM_terkuantisasi (fp16 penuh; GGUF q4_K_M dilakukan Anggota 3 di M3-T02-S03)
- Double quantization: DIHINDARI: LoRA di-merge ke base fp16 asli (bukan 4-bit), lalu Anggota 3 kuantisasi fp16->q4_K_M sekali

## 2. Langkah untuk Anggota 3 (M3-T02)
1. Konversi `outputs/model_merged/` ke GGUF via `llama.cpp/convert-hf-to-gguf.py` (M3-T02-S02).
2. Kuantisasi ke **q4_K_M** (M3-T02-S03) — sekali kuantisasi dari fp16, bukan dari 4-bit.
3. Registrasi ke Ollama via `Modelfile` + `ollama create` (M3-T02-S04).

## 3. File Metadata
- chat_template.jinja (2561 bytes, sha256=8aa40ce145adb73c...)
- config.json (1644 bytes, sha256=4edfa031db85a546...)
- generation_config.json (281 bytes, sha256=aabd78e40a25d453...)
- model.safetensors (6171926680 bytes, sha256=7f436c875286eda7...)
- tokenizer.json (11421892 bytes, sha256=3fd169731d2cbde9...)
- tokenizer_config.json (419 bytes, sha256=f2f0f552f3596695...)

## 4. Batas
Tidak konversi GGUF (M3-T02), tidak kuantisasi (M3-T02-S03), tidak registrasi Ollama (M3-T02-S04), tidak evaluasi kualitas (M4-T03).
