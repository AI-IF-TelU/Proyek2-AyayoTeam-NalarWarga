# Kriteria Evaluasi Base Model — Nalar Warga (M2-T01-S02)

**Subtask:** M2-T01-S02 (Anggota 2) · **Tanggal:** 2026-11-26 · **Status:** kriteria ditetapkan, belum diterapkan ke model mana pun.
**Fungsi:** dasar penilaian pada M2-T01-S03 dan validasi keputusan **Qwen2.5-3B-Instruct** di `docs/TECH_STACK.md` bagian 4.

## 1. Acuan perangkat (M2-T01-S01, pengukuran aktual)

| Item | Nilai |
|---|---|
| GPU | NVIDIA GeForce RTX 3050 Ti Laptop GPU |
| VRAM | 4.0 GiB |
| Anggaran bobot untuk inference lokal | 3.0 GiB (VRAM - 1.0 GiB overhead estimasi) |
| Batas atas parameter (kuantisasi ~4.5 bit/weight) | ~5.7 miliar parameter |
| Target training QLoRA | cloud tier 16 GiB (Colab/Kaggle T4), seq 2048 |

Batas parameter adalah **estimasi teoretis**, bukan pengukuran konsumsi memori. Pengukuran nyata: M2-T02-S03.

## 2. Kriteria

| # | Kriteria | Bobot | Gate | Ambang | Metode ukur | Bukti yang diminta |
|---|---|---|---|---|---|---|
| 1 | Kemampuan Bahasa Indonesia | 20 | tidak | >= 4 dari 5 prompt uji 4 modul dijawab dalam Bahasa Indonesia tanpa alih bahasa | uji prompt manual per modul + penilaian Anggota 4 (rubrik M4-T01) | kartu model (klaim multibahasa & komposisi data) + hasil uji empiris M2-T02-S05 |
| 2 | Kemampuan mengikuti instruksi (instruction-tuned) | 20 | tidak | >= 3 dari 5 kasus uji mematuhi format system+user dan batasan 'akui bila tidak tahu' | uji prompt terstruktur: definisi, proses, penolakan halusinasi, netralitas | kartu model (varian Instruct) + hasil uji empiris M2-T02-S05 |
| 3 | Ukuran parameter vs memori | 20 | ya | bobot 4-bit <= 3.0 GiB (agar inference lokal muat VRAM 4.0 GiB perangkat S01) DAN QLoRA 4-bit seq 2048 muat <= 16 GiB (tier cloud) | hitung params x bpw / 8 + overhead (estimasi), verifikasi pengukuran M2-T02-S03 | jumlah parameter di kartu model + config arsitektur |
| 4 | Lisensi | 10 | ya | mengizinkan fine-tuning, redistribusi bobot turunan, dan penggunaan non-riset/komersial | baca file LICENSE + kartu model di repositori Hugging Face, catat tanggal pemeriksaan | teks lisensi resmi (bukan ringkasan pihak ketiga) |
| 5 | Dukungan LoRA/QLoRA | 15 | ya | didukung Unsloth/PEFT + bitsandbytes 4-bit NF4; nama target modules tersedia di config | cek dokumentasi daftar model Unsloth + config model | dokumentasi Unsloth/PEFT dan config model |
| 6 | Runtime lokal (Ollama/GGUF) | 15 | ya | tersedia jalur konversi GGUF (llama.cpp) dan template chat Ollama untuk keluarga model | cek dukungan llama.cpp/Ollama + tersedianya tokenizer chat template | dokumentasi llama.cpp/Ollama dan repositori model |

## 3. Aturan keputusan

1. **Gate (syarat mutlak):** semua kriteria gate=true wajib lolos; gagal satu = model dieliminasi.
2. **Skor berbobot:** model yang lolos gate diberi skor 1-5 per kriteria, dikalikan bobot, dinormalkan ke 0-100.
3. **Ambang lolos:** skor berbobot >= 70.
4. Skor **tidak boleh** mengalahkan gate: model dengan lisensi tidak jelas tetap gugur walau skor tinggi.
5. Semua klaim faktual (jumlah parameter, lisensi, dukungan GGUF) wajib disertai sumber + tanggal pemeriksaan pada M2-T01-S03.

## 4. Mengapa kriteria ini memvalidasi Qwen2.5-3B-Instruct

| Kriteria | Alasan relevan bagi Qwen2.5-3B-Instruct |
|---|---|
| Bahasa Indonesia | Keluarga Qwen2.5 mengklaim dukungan multibahasa termasuk Indonesia; harus diuji pada 4 modul, bukan diasumsikan. |
| Kemampuan instruksi | Varian `-Instruct` dipilih agar format `system + user + assistant` pada dataset dipatuhi. |
| Parameter vs memori | ~3B parameter 4-bit berada di bawah batas estimasi perangkat; training tetap di cloud karena VRAM lokal 4 GiB. |
| Lisensi | Lisensi keluarga Qwen2.5 harus dibaca langsung dari repositori resmi sebelum bobot diunduh. |
| LoRA/QLoRA | Model harus terdaftar pada dukungan Unsloth/PEFT agar jalur QLoRA di `TECH_STACK.md` bagian 5 dapat dieksekusi. |
| Ollama/GGUF | Jalur deployment `TECH_STACK.md` bagian 7 menuntut konversi GGUF dan pendaftaran Ollama. |

## 5. Batasan

- Kriteria belum diterapkan ke model mana pun; tidak ada model dinyatakan lolos pada tahap ini.
- Ambang 70 dan pembagian bobot adalah judgment tim, bukan hasil kalibrasi empiris; boleh direvisi lewat persetujuan sebelum M2-T01-S03.
- Netralitas/nonpartisan **tidak** dijadikan kriteria pemilihan base model; itu kewajiban perilaku yang ditangani fine-tuning + prompt (`docs/AI_RULES.md`) dan dievaluasi di Bagian 5.

**Artefak terkait:** `outputs/kriteria_evaluasi_base_model.json` (versi mesin, dipakai M2-T01-S03).
