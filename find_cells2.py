import json

with open(r'C:\Users\RAFA\Documents\TUGAS RAFA\SEMESTER 4\ai gen\Proyek2-AyayoTeam-NalarWarga\notebooks\NALAR_WARGA_LOCAL_LLM.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] == 'markdown' and 'Hasil aktual M1-T03-S01' in ''.join(cell['source']):
        with open('cell19_md.txt', 'w', encoding='utf-8') as out:
            out.write(str(i) + '\n')
            out.write(repr(''.join(cell['source'])))
    if cell['cell_type'] == 'code' and 'M1_T03_DONE' in ''.join(cell['source']):
        with open('cell20_code.txt', 'w', encoding='utf-8') as out:
            out.write(str(i) + '\n')
            out.write(repr(''.join(cell['source'])))