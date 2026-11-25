import pandas as pd

df = pd.read_csv('data/interim/indonesian_legal_reasoning_train_extracted.csv')

# Search for UUD 1945 specific articles related to our modules
uud_keywords = ['pasal 1', 'pasal 2', 'pasal 3', 'pasal 4', 'pasal 5', 'pasal 6', 'pasal 7', 'pasal 8', 'pasal 9', 'pasal 10', 
                'pasal 11', 'pasal 12', 'pasal 13', 'pasal 14', 'pasal 15', 'pasal 16', 'pasal 17', 'pasal 18', 'pasal 19', 'pasal 20',
                'pasal 21', 'pasal 22', 'pasal 23', 'pasal 24', 'pasal 25', 'pasal 26', 'pasal 27', 'pasal 28', 'pasal 29', 'pasal 30',
                'pasal 31', 'pasal 32', 'pasal 33', 'pasal 34', 'pasal 35', 'pasal 36', 'pasal 37', 'pasal 38', 'pasal 39', 'pasal 40',
                'dpr', 'dpd', 'dprd', 'kpu', 'bawaslu', 'dkpp', 'pemilu', 'demokrasi', 'kedaulatan', 'presiden', 'pemerintahan']

mask = False
for kw in uud_keywords:
    mask = mask | df['pasal_terkait'].str.lower().str.contains(kw, na=False)
    mask = mask | df['pertanyaan'].str.lower().str.contains(kw, na=False)

relevant = df[mask]
print(f'Relevant items: {len(relevant)}')

# Check topics
print('Topics:')
print(relevant['topik'].value_counts())
print()

# Check pasal_terkait
print('Pasal terkait:')
print(relevant['pasal_terkait'].value_counts().head(20))
print()

# Show samples
for i, row in relevant.head(10).iterrows():
    q = str(row['pertanyaan'])[:150]
    a = str(row['jawaban_resmi'])[:200]
    per = str(row['peraturan_rujukan'])
    pasal = str(row['pasal_terkait'])
    topik = str(row['topik'])
    print(f'Topik: {topik}')
    print(f'Q: {q}...')
    print(f'A: {a}...')
    print(f'Peraturan: {per}')
    print(f'Pasal: {pasal}')
    print()