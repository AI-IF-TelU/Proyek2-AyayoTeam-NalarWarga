import pandas as pd

df = pd.read_csv('data/interim/indonesian_legal_reasoning_train_extracted.csv')
election_keywords = ['uu 7', 'uu 8', 'uu 10', 'uu 14', 'uu 17', 'uu 22', 'uu 27', 'kpu', 'bawaslu', 'dkpp', 'pemilu', 'pilkada', 'apbn', 'apbd', 'ppid', 'musrenbang', 'keterbukaan informasi']
mask = False
for kw in election_keywords:
    mask = mask | df['peraturan_rujukan'].str.lower().str.contains(kw, na=False)
    mask = mask | df['pertanyaan'].str.lower().str.contains(kw, na=False)
    mask = mask | df['jawaban_resmi'].str.lower().str.contains(kw, na=False)

relevant = df[mask]
for i, row in relevant.head(5).iterrows():
    q = str(row['pertanyaan'])[:150]
    a = str(row['jawaban_resmi'])[:200]
    per = str(row['peraturan_rujukan'])
    pasal = str(row['pasal_terkait'])
    print(f'Q: {q}...')
    print(f'A: {a}...')
    print(f'Peraturan: {per}')
    print(f'Pasal: {pasal}')
    print()