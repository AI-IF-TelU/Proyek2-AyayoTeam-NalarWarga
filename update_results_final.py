import json

with open('notebooks/NALAR_WARGA_LOCAL_LLM.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Updated markdown with corrected validation results
new_markdown = {
    "cell_type": "markdown",
    "id": "m1-t02-s03-results",
    "metadata": {},
    "source": [
        "## Hasil Aktual M1-T02-S03\n",
        "\n",
        "### Hasil aktual\n",
        "- File diproses: 3 (1 PDF teks + 2 Legal Reasoning dari Parquet)\n",
        "- Kode cleaning replikabel: `data/interim/cleaning_rules.py` (file terpisah)\n",
        "- Output bersih tersimpan di `data/interim/`\n",
        "- Laporan: `outputs/laporan_cleaning.md`, catatan: `data/interim/catatan_cleaning.md`\n",
        "\n",
        "### Detail per file\n",
        "\n",
        "| File Input | File Output | Original | Cleaned | Perubahan |\n",
        "|------------|-------------|----------|---------|-----------|\n",
        "| `Buku_Pintar_..._extracted.txt` | `buku_pintar_cleaned.txt` | 36,911 chars | 36,128 chars | -783 chars (-2.1%) |\n",
        "| `indonesian_legal_reasoning_train.parquet` | `legal_reasoning_train_cleaned.csv` | 4,500 rows | 4,500 rows | 0 dropped (all messages valid) |\n",
        "| `indonesian_legal_reasoning_test.parquet` | `legal_reasoning_test_cleaned.csv` | 500 rows | 500 rows | 0 dropped (all messages valid) |\n",
        "\n",
        "### Validasi Acceptance Criteria\n",
        "- [x] UTF-8 encoding: semua file terbaca/ditulis UTF-8 tanpa error\n",
        "- [x] Whitespace PDF: kata terpecah digabung (heuristik \u22653 karakter), spasi/newline dinormalisasi\n",
        "- [x] Boilerplate PDF: header/footer KPU (`jdih.kpu.go.id`, `lawang pinter`, `KPU Kota Bogor` pada halaman 1, nomor halaman) dihapus; referensi konten `KPU Kota Bogor`/`Lawang Pinter` dijaga karena merupakan isi dokumen\n",
        "- [x] Missing values `messages`: validasi struktur chat template; 0 baris dihapus (semua 4,500 train + 500 test valid)\n",
        "- [x] Kode replikabel: fungsi `normalize_utf8`, `fix_broken_whitespace`, `remove_pdf_boilerplate`, `clean_legal_reasoning_from_parquet` di `data/interim/cleaning_rules.py`\n",
        "- [x] Laporan statistik sebelum/sesudah per file: `outputs/laporan_cleaning.md`\n",
        "- [x] Artefak output di folder yang disepakati: `data/interim/*cleaned*`, `outputs/laporan_cleaning.md`\n",
        "\n",
        "### Interpretasi\n",
        "- PDF cleaning berhasil mengurangi noise signifikan (header/footer berulang di halaman 1, nomor halaman, whitespace rusak). Teks jadi lebih terbaca.\n",
        "- Legal Reasoning: semua 4,500 baris train dan 500 baris test memiliki `messages` valid (numpy array of dicts dengan role system/user/assistant). Data dibaca dari Parquet asli untuk menghindari korupsi format saat konversi CSV.\n",
        "- Kode cleaning bersifat deterministik \u2014 menjalankan ulang akan menghasilkan output identik.\n",
        "\n",
        "### TODO / Risiko tersisa\n",
        "- Heuristik `fix_broken_whitespace` mungkin over/under-join pada kasus edge (mis. singkatan \"U U D\" \u2192 \"UUD\" vs \"U U D\" yang sengaja dipisah). Perlu review manual sampel output.\n",
        "- Legal Reasoning topik \"Doktrin Hukum\" sebagian besar di luar 4 modul politik \u2014 filter relevansi dilakukan di S04 (deduplikasi & filter).\n",
        "\n",
        "### Validasi Artefak\n",
        "- `data/interim/buku_pintar_cleaned.txt` \u2014 ada, UTF-8, readable (36,128 chars, 1,065 lines)\n",
        "- `data/interim/legal_reasoning_train_cleaned.csv` \u2014 ada, 4,500 rows, kolom utuh, `messages` valid JSON\n",
        "- `data/interim/legal_reasoning_test_cleaned.csv` \u2014 ada, 500 rows, kolom utuh, `messages` valid JSON\n",
        "- `data/interim/cleaning_rules.py` \u2014 ada, modul Python replikabel\n",
        "- `data/interim/catatan_cleaning.md` \u2014 ada\n",
        "- `outputs/laporan_cleaning.md` \u2014 ada\n",
        "\n",
        "**Status: M1-T02-S03 SELESAI \u2014 siap untuk commit setelah review anggota lain.**\n"
    ]
}

# Replace cell at index 21
nb['cells'][21] = new_markdown

with open('notebooks/NALAR_WARGA_LOCAL_LLM.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print('Notebook updated successfully!')