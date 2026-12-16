# outputs/ — struktur artefak

Satu tempat untuk semua hasil pipeline: model, latihan, evaluasi, laporan, dan bukti QA/UAT.

```text
outputs/
├── models/
│   ├── model_final/            # adapter QLoRA (adapter_model.safetensors, tokenizer)
│   ├── model_merged_16bit/     # hasil merge fp16 (cadangan bila konversi GGUF gagal)
│   └── nalar-warga-q4_k_m.gguf # model terkuantisasi untuk Ollama
├── training/
│   ├── artifacts/              # checkpoint Trainer, smoke SFT, trainer_state.json
│   ├── training_results.json   # loss, epoch, early stopping, durasi
│   ├── analisis_loss.json      # analisis kurva loss
│   └── loss_curves.png
├── evaluation/
│   ├── evaluasi_test.csv/json          # 24 baris test split, tiga sistem
│   ├── evaluasi_test_summary.json      # token-F1, ROUGE-L, cosine, latensi
│   ├── evaluasi_systems.png
│   ├── evaluasi_base_vs_ft.csv/json    # 20 prompt kualitatif
│   ├── evaluasi_rubrik_template.csv    # rubrik 20 prompt (base, ft, live)
│   ├── evaluasi_rubrik_test.csv        # rubrik 24 test (base, ft, hybrid, live)
│   ├── evaluasi_rubrik_evidence.csv    # kutipan bukti per jawaban
│   ├── evaluasi_rubrik_live.json       # 44 jawaban sistem terpasang
│   ├── evaluasi_rubrik_rater2_*.csv    # skor penilai kedua
│   └── evaluasi_skor.json              # rata-rata per aspek untuk plot_scores
├── reports/
│   ├── dataset_validation.json
│   ├── sft_generation.json
│   ├── inventaris_sumber.json
│   └── evaluasi_rubrik.json            # ringkasan rubrik: metode, kappa, temuan
├── logs/                       # log tahap pipeline (audit OCR s/d validasi)
└── evidence/                   # arsip bukti QA + UAT (lihat evidence/README.md)
```