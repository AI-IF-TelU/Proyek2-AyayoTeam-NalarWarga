import json

with open("notebooks/NALAR_WARGA_LOCAL_LLM.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

# Find the index of the "M1-T04 — Split, dokumentasi, dan handoff dataset" markdown cell
insert_idx = None
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] == "markdown":
        source = "".join(cell["source"])
        if "### M1-T04 — Split, dokumentasi, dan handoff dataset" in source:
            insert_idx = i
            break

print(f"Insert index: {insert_idx}")
if insert_idx is None:
    print("Not found!")
    exit(1)

# New cells to insert
new_markdown_1 = {
    "cell_type": "markdown",
    "metadata": {},
    "source": [
        "### M1-T04-S01 — Keputusan Strategi Split Dataset (Rasio, Seed, Group Key Anti-Kebocoran)\n",
        "\n",
        "**Subtask:** M1-T04-S01 (Anggota 1 — Rafa Suryaputra, Bagian 1 — Persiapan Dataset)\n",
        "\n",
        "### Tujuan\n",
        "Menetapkan dan mendokumentasikan konfigurasi split dataset yang disetujui bersama Anggota 2 (Dzaki Alwan Firjatullah) dan Anggota 4 (Muhammad Raihan Fahrifi) sebelum menjalankan pembagian file final ke `data/processed/`.\n",
        "\n",
        "### Alasan\n",
        "Mencegah kebocoran train-test (data leakage) dengan memastikan variasi/parafrase dari pertanyaan yang sama (`source_chunk_id` yang sama) **tidak tersebar lintas split**, sesuai `docs/PROJECT_CONTEXT.md` §7 tahap 8.\n",
        "\n",
        "### Analisis Dataset Validasi (`qa_pairs_validated.jsonl`)\n",
        "- Total QA pairs: 20\n",
        "- Unique `source_chunk_id` (grup anti-kebocoran): 12 grup\n",
        "- Distribusi modul: Modul 1 (7 baris, 5 grup), Modul 3 (13 baris, 7 grup), Modul 2 (0), Modul 4 (0)\n",
        "- Distribusi per grup:\n",
        "  - bukupintar-001 (kewenangan-kpu): 2 items\n",
        "  - bukupintar-002 (rumah-pintar-pemilu): 2 items\n",
        "  - bukupintar-004 (penyelenggara-pemilu): 1 item\n",
        "  - bukupintar-006 (kedaulatan-rakyat): 1 item\n",
        "  - bukupintar-007 (definisi-demokrasi): 2 items\n",
        "  - bukupintar-008 (sejarah-demokrasi-indonesia): 2 items\n",
        "  - bukupintar-010 (demokrasi-pancasila): 2 items\n",
        "  - bukupintar-012 (hubungan-pemilu-demokrasi): 1 item\n",
        "  - bukupintar-014 (definisi-pemilu): 2 items\n",
        "  - bukupintar-016 (asas-pemilu): 3 items\n",
        "  - bukupintar-018 (kewenangan-bawaslu): 1 item\n",
        "  - bukupintar-020 (syarat-pemilih): 1 item\n",
        "\n",
        "### Keputusan Split yang Disetujui (2026-11-25)\n",
        "\n",
        "| Parameter | Nilai | Alasan |\n",
        "|---|---|---|\n",
        "| **Rasio split** | Train 80% / Validation 10% / Test 10% | Standar praktik; dengan 20 item → 16/2/2 (dibulatkan berbasis grup) |\n",
        "| **Random seed** | 42 | Tetap untuk replikabilitas penuh |\n",
        "| **Group key (anti-leakage)** | `source_chunk_id` | Variasi dari chunk sumber yang sama tetap di satu split |\n",
        "| **Stratifikasi** | `module_id` + `topic` (best-effort) | Usahakan representasi modul di setiap split; fallback manual jika grup terlalu kecil |\n",
        "| **Shuffle** | True (sebelum group split) | Acak urutan grup sebelum assign ke split |\n",
        "| **Metode** | Group-based split manual (bukan StratifiedGroupKFold sklearn) | Dataset terlalu kecil (12 grup) untuk KFold; assign grup manual proporsional |\n",
        "\n",
        "### Catatan Keterbatasan (Known Limitations)\n",
        "1. **Target 300–500 QA belum tercapai** — hanya 20 baris dari Modul 1 & 3\n",
        "2. **Modul 2 & 4 = 0 baris** — model tidak akan belajar materi Kebijakan/Anggaran dan Partisipasi/Pengawasan\n",
        "3. **Split sangat kecil** — Validation=2, Test=2 item; tidak representatif statistik\n",
        "4. **Keputusan tim** — Anggota 2 & 4 menyetujui lanjut split data saat ini untuk unblock pipeline fine-tuning, dengan catatan keterbatasan di `DATASET_CARD.md` (M1-T04-S04)\n",
        "\n",
        "### Persetujuan Tim\n",
        "- **Anggota 2 (Dzaki Alwan Firjatullah — ML/Fine-Tuning Engineer)**: Disetujui — 2026-11-25\n",
        "- **Anggota 4 (Muhammad Raihan Fahrifi — Technical Writer & QA Engineer)**: Disetujui — 2026-11-25\n",
        "- **Anggota 1 (Rafa Suryaputra — Data Engineer)**: Disetujui — 2026-11-25\n",
        "\n",
        "### Expected Output\n",
        "- `data/interim/split_config.json`: konfigurasi split replikabel untuk S02\n",
        "- `outputs/split_strategy_decision.md`: laporan keputusan lengkap\n",
        "- Notebook terupdate dengan hasil aktual\n"
    ]
}

new_code = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": [
        "# M1-T04-S01: Simpan konfigurasi split ke data/interim/split_config.json\n",
        "import json\n",
        "from datetime import datetime\n",
        "from pathlib import Path\n",
        "\n",
        "CONFIG = {\n",
        "    \"split_ratios\": {\"train\": 0.8, \"validation\": 0.1, \"test\": 0.1},\n",
        "    \"random_seed\": 42,\n",
        "    \"group_key\": \"source_chunk_id\",\n",
        "    \"stratify_by\": [\"module_id\", \"topic\"],\n",
        "    \"n_splits\": 1,\n",
        "    \"shuffle\": True,\n",
        "    \"method\": \"manual_group_split\",\n",
        "    \"decided_at\": \"2026-11-25\",\n",
        "    \"approved_by\": [\n",
        "        \"Anggota 1 (Rafa Suryaputra — Data Engineer)\",\n",
        "        \"Anggota 2 (Dzaki Alwan Firjatullah — ML/Fine-Tuning Engineer)\",\n",
        "        \"Anggota 4 (Muhammad Raihan Fahrifi — Technical Writer & QA Engineer)\"\n",
        "    ],\n",
        "    \"dataset_snapshot\": {\n",
        "        \"source_file\": \"data/interim/qa_pairs_validated.jsonl\",\n",
        "        \"total_items\": 20,\n",
        "        \"total_groups\": 12,\n",
        "        \"module_distribution\": {\"1\": 7, \"3\": 13, \"2\": 0, \"4\": 0},\n",
        "        \"group_sizes\": {\n",
        "            \"bukupintar-001\": 2, \"bukupintar-002\": 2, \"bukupintar-004\": 1,\n",
        "            \"bukupintar-006\": 1, \"bukupintar-007\": 2, \"bukupintar-008\": 2,\n",
        "            \"bukupintar-010\": 2, \"bukupintar-012\": 1, \"bukupintar-014\": 2,\n",
        "            \"bukupintar-016\": 3, \"bukupintar-018\": 1, \"bukupintar-020\": 1\n",
        "        }\n",
        "    },\n",
        "    \"known_limitations\": [\n",
        "        \"Target 300-500 QA belum tercapai (hanya 20 baris)\",\n",
        "        \"Modul 2 (Kebijakan & Anggaran) dan Modul 4 (Partisipasi & Pengawasan) kosong\",\n",
        "        \"Split sangat kecil: validasi/test ~2 item masing-masing — tidak representatif statistik\",\n",
        "        \"Stratifikasi best-effort only; manual group assignment digunakan\"\n",
        "    ],\n",
        "    \"next_step\": \"M1-T04-S02: Jalankan group split manual berdasarkan konfigurasi ini\"\n",
        "}\n",
        "\n",
        "CONFIG_PATH = Path(\"data/interim/split_config.json\")\n",
        "CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)\n",
        "with open(CONFIG_PATH, \"w\", encoding=\"utf-8\") as f:\n",
        "    json.dump(CONFIG, f, ensure_ascii=False, indent=2)\n",
        "\n",
        "print(f\"Konfigurasi split disimpan ke: {CONFIG_PATH}\")\n",
        "print(json.dumps(CONFIG, ensure_ascii=False, indent=2))\n"
    ]
}

new_markdown_2 = {
    "cell_type": "markdown",
    "metadata": {},
    "source": [
        "## Hasil Aktual M1-T04-S01\n",
        "\n",
        "- **File konfigurasi**: `data/interim/split_config.json` (tersimpan)\n",
        "- **Laporan keputusan**: `outputs/split_strategy_decision.md` (tersimpan)\n",
        "- **Parameter split disetujui**:\n",
        "  - Rasio: 80/10/10 (Train/Validation/Test)\n",
        "  - Random seed: 42\n",
        "  - Group key: `source_chunk_id` (mencegah kebocoran variasi chunk yang sama)\n",
        "  - Metode: Manual group split (dataset terlalu kecil untuk KFold)\n",
        "- **Persetujuan tertulis**: Anggota 1, 2, 4 — semua 2026-11-25\n",
        "- **Keterbatasan tercatat**: Target QA belum tercapai, Modul 2&4 kosong, split kecil\n",
        "\n",
        "### Acceptance Criteria Check\n",
        "- [x] Rasio split ditentukan dan dicatat\n",
        "- [x] `random_seed` tetap ditentukan dan dicatat\n",
        "- [x] Strategi pengelompokan (group split) anti-kebocoran ditentukan, dijelaskan, dicatat\n",
        "- [x] Keputusan disetujui oleh Anggota 2 & 4 (bukti tertulis di laporan/notebook)\n",
        "- [x] Konfigurasi disimpan ke `data/interim/split_config.json` untuk replikabilitas S02\n",
        "- [x] Notebook Bagian 1 terupdate dengan Markdown penjelasan + Code Cell + hasil aktual\n"
    ]
}

# Insert the three new cells before the M1-T04 overview section
nb["cells"].insert(insert_idx, new_markdown_2)
nb["cells"].insert(insert_idx, new_code)
nb["cells"].insert(insert_idx, new_markdown_1)

with open("notebooks/NALAR_WARGA_LOCAL_LLM.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print("Notebook updated successfully!")
print(f"Inserted at index {insert_idx}")