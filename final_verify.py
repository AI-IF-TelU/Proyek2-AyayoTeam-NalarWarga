from pathlib import Path
import pandas as pd

print('=== FINAL ARTIFACT VERIFICATION ===')
print()

interim = Path('data/interim')
print('data/interim/:')
for p in sorted(interim.glob('*cleaned*')):
    if p.is_file():
        print('  {} ({:,} bytes)'.format(p.name, p.stat().st_size))
print('  cleaning_rules.py ({:,} bytes)'.format(Path('data/interim/cleaning_rules.py').stat().st_size))
print('  catatan_cleaning.md ({:,} bytes)'.format(Path('data/interim/catatan_cleaning.md').stat().st_size))

print()
out = Path('outputs')
print('outputs/:')
for p in sorted(out.glob('laporan_cleaning*')):
    if p.is_file():
        print('  {} ({:,} bytes)'.format(p.name, p.stat().st_size))

print()
print('=== KEY METRICS ===')
df_train = pd.read_csv('data/interim/legal_reasoning_train_cleaned.csv', encoding='utf-8')
df_test = pd.read_csv('data/interim/legal_reasoning_test_cleaned.csv', encoding='utf-8')
print('Legal Reasoning Train: {} rows'.format(len(df_train)))
print('Legal Reasoning Test: {} rows'.format(len(df_test)))

text = Path('data/interim/buku_pintar_cleaned.txt').read_text(encoding='utf-8')
print('Buku Pintar Cleaned: {:,} chars, {} lines'.format(len(text), text.count(chr(10))+1))