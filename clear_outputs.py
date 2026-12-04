import json

with open('notebooks/NALAR_WARGA_LOCAL_LLM.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        cell['outputs'] = []
        cell['execution_count'] = None

with open('notebooks/NALAR_WARGA_LOCAL_LLM.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=2)

print('Notebook outputs cleared!')