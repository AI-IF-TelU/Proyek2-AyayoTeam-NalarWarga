import json

with open(r'C:\Users\RAFA\Documents\TUGAS RAFA\SEMESTER 4\ai gen\Proyek2-AyayoTeam-NalarWarga\notebooks\NALAR_WARGA_LOCAL_LLM.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Update cell 19 (markdown)
old_md = '**Hasil aktual M1-T03-S01:**\n\n- Skema 7 field terdefinisi: `module_id`, `topic`, `source_title`, `source_url`, `access_date`, `split`, `messages`.\n- Validasi contoh baris: **VALID** — seluruh field lengkap; `module_id` \u2208 1\u20134; `topic` slug valid; `access_date` format `YYYY-MM-DD`; `split` \u2208 {train, validation, test}; `messages` urut `system \u2192 user \u2192 assistant` dan tiap `content` tidak kosong.\n- Contoh baris JSONL (ilustratif, bukan data final) tercetak lengkap dan dapat di-parse JSON.\n- **Tidak ada** file dataset final dibuat di `data/processed/` (batas keras S01 dipatuhi).\n- Status persetujuan skema oleh Anggota 2: **MENUNGGU** \u2014 S02 (penyusunan QA) belum dimulai.\n'

new_md = '**Hasil aktual M1-T03-S01:**\n\n- Skema 7 field terdefinisi: `module_id`, `topic`, `source_title`, `source_url`, `access_date`, `split`, `messages`.\n- Validasi contoh baris: **VALID** — seluruh field lengkap; `module_id` \u2208 1\u20134; `topic` slug valid; `access_date` format `YYYY-MM-DD`; `split` \u2208 {train, validation, test}; `messages` urut `system \u2192 user \u2192 assistant` dan tiap `content` tidak kosong.\n- Contoh baris JSONL (ilustratif, bukan data final) tercetak lengkap dan dapat di-parse JSON.\n- **Tidak ada** file dataset final dibuat di `data/processed/` (batas keras S01 dipatuhi).\n- Status persetujuan skema oleh Anggota 2: **DISETUJUI** (2026-11-25) \u2014 S02 (penyusunan QA) dapat dimulai.\n'

# Update cell 20 (code)
old_code = '# TODO (Anggota 1 / M1-T03): S02 susun pasangan QA -> S03 metadata -> S04 validasi isi.\n# S01 (skema + contoh) SELESAI; S02-S04 belum, menunggu persetujuan skema oleh Anggota 2.\nM1_T03_DONE = False\n\nif not M1_T03_DONE:\n    print("M1-T03 S01 selesai (skema disetujui). S02-S04 belum: menunggu persetujuan Anggota 2 sebelum generate QA final.")\n'

new_code = '# M1-T03-S01: Skema disetujui Anggota 2. Lanjut ke S02: Penyusunan pasangan QA.\nprint("M1-T03-S01: Skema disetujui Anggota 2. Siap lanjut S02.")\n'

# Apply updates
for cell in nb['cells']:
    if cell['cell_type'] == 'markdown':
        src = ''.join(cell['source'])
        if src == old_md:
            cell['source'] = [new_md]
            print('Updated cell 19 (markdown)')
    if cell['cell_type'] == 'code':
        src = ''.join(cell['source'])
        if src == old_code:
            cell['source'] = [new_code]
            print('Updated cell 20 (code)')

with open(r'C:\Users\RAFA\Documents\TUGAS RAFA\SEMESTER 4\ai gen\Proyek2-AyayoTeam-NalarWarga\notebooks\NALAR_WARGA_LOCAL_LLM.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print('Notebook updated successfully')