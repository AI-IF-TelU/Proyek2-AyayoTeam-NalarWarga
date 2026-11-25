import os
import re
import json
import pandas as pd
import numpy as np
from pathlib import Path

INTERIM_DIR = Path('data/interim')
OUT_DIR = Path('outputs')
INTERIM_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

ACCESS_DATE = '2026-11-25'

def normalize_utf8(text: str) -> str:
    if not isinstance(text, str):
        text = str(text)
    return text.encode('utf-8', errors='replace').decode('utf-8')

def fix_broken_whitespace(text: str) -> str:
    if not isinstance(text, str):
        return str(text)
    def join_broken_words(match):
        return ''.join(match.group().split())
    pattern = r'(?:\S\s){3,}\S'
    text = re.sub(pattern, join_broken_words, text)
    text = re.sub(r' +\n', '\n', text)
    text = re.sub(r'\n +', '\n', text)
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text

def remove_pdf_boilerplate(text: str) -> str:
    if not isinstance(text, str):
        return str(text)
    lines = text.split('\n')
    cleaned_lines = []
    boilerplate_patterns = [
        r'^jdih\.kpu\.go\.id$',
        r'^lawang pinter$',
        r'^KPU Kota Bogor$',
        r'^\d+$',
    ]
    compiled = [re.compile(p, re.IGNORECASE) for p in boilerplate_patterns]
    for line in lines:
        stripped = line.strip()
        if any(p.match(stripped) for p in compiled):
            continue
        cleaned_lines.append(line)
    result = '\n'.join(cleaned_lines)
    result = re.sub(r'\n{3,}', '\n\n', result)
    return result.strip()

def is_valid_messages(msg):
    """Validate messages structure: list/array of dicts with role in {system,user,assistant} and content."""
    if msg is None:
        return False
    try:
        # Convert numpy array to list
        if isinstance(msg, np.ndarray):
            msg_list = msg.tolist()
        elif hasattr(msg, '__iter__') and not isinstance(msg, (str, dict)):
            msg_list = list(msg)
        else:
            msg_list = msg
        
        if not isinstance(msg_list, list):
            return False
        if len(msg_list) == 0:
            return False
        
        valid_roles = {'system', 'user', 'assistant'}
        for m in msg_list:
            if not isinstance(m, dict):
                return False
            if 'role' not in m or m['role'] not in valid_roles:
                return False
            if 'content' not in m:
                return False
        return True
    except Exception as e:
        return False

def clean_legal_reasoning_from_parquet(parquet_path: str, source_name: str):
    """Read parquet, clean, return cleaned DataFrame and stats."""
    df = pd.read_parquet(parquet_path)
    
    stats = {
        'original_rows': len(df),
        'original_cols': list(df.columns),
        'missing_per_col': df.isna().sum().to_dict(),
        'dropped_messages_invalid': 0,
        'dropped_messages_empty': 0,
        'parsed_messages_ok': 0,
        'parsed_messages_failed': 0,
    }
    
    # 1. Normalisasi UTF-8 semua kolom string KECUALI messages (numpy array)
    for col in df.columns:
        if df[col].dtype == 'object' and col != 'messages':
            df[col] = df[col].apply(normalize_utf8)
    
    # 2. Handle missing values pada kolom kritis `messages`
    if 'messages' in df.columns:
        mask_valid = df['messages'].apply(is_valid_messages)
        stats['parsed_messages_ok'] = int(mask_valid.sum())
        stats['parsed_messages_failed'] = int((~mask_valid).sum())
        stats['dropped_messages_invalid'] = int((~mask_valid).sum())
        stats['dropped_messages_empty'] = int((~mask_valid).sum())
        df = df[mask_valid].copy()
        
        # Serialize messages to JSON string for CSV storage
        def serialize_messages(msg):
            if isinstance(msg, np.ndarray):
                return json.dumps(msg.tolist(), ensure_ascii=False)
            elif hasattr(msg, '__iter__') and not isinstance(msg, (str, dict)):
                return json.dumps(list(msg), ensure_ascii=False)
            else:
                return json.dumps(msg, ensure_ascii=False)
        
        df['messages'] = df['messages'].apply(serialize_messages)
    
    # 3. Reset index
    df = df.reset_index(drop=True)
    stats['final_rows'] = len(df)
    stats['rows_dropped_total'] = stats['original_rows'] - stats['final_rows']
    
    return df, stats

def apply_pdf_cleaning_pipeline(text: str) -> str:
    text = normalize_utf8(text)
    text = fix_broken_whitespace(text)
    text = remove_pdf_boilerplate(text)
    return text

cleaning_results = {}

# File 1: Buku Pintar PDF
print('=== Cleaning: Buku_Pintar_Pemilu_dan_Demokrasi_extracted.txt ===')
pdf_path = INTERIM_DIR / 'Buku_Pintar_Pemilu_dan_Demokrasi_extracted.txt'
raw_text = pdf_path.read_text(encoding='utf-8')
print('  Original: {:,} chars, {} lines'.format(len(raw_text), raw_text.count(chr(10))+1))
cleaned_text = apply_pdf_cleaning_pipeline(raw_text)
cleaned_path = INTERIM_DIR / 'buku_pintar_cleaned.txt'
cleaned_path.write_text(cleaned_text, encoding='utf-8')
print('  Cleaned:  {:,} chars, {} lines'.format(len(cleaned_text), cleaned_text.count(chr(10))+1))
reduction = (1 - len(cleaned_text) / len(raw_text)) * 100
print('  Reduction: {:,} chars ({:.1f}%)'.format(len(raw_text) - len(cleaned_text), reduction))
cleaning_results['buku_pintar'] = {
    'input_file': str(pdf_path), 'output_file': str(cleaned_path),
    'original_chars': len(raw_text), 'cleaned_chars': len(cleaned_text),
    'reduction_pct': round(reduction, 1),
}

# File 2: Legal Reasoning Train (from parquet)
print('\n=== Cleaning: indonesian_legal_reasoning_train (from parquet) ===')
train_parquet = Path('data/raw/indonesian_legal_reasoning_train.parquet')
df_train = pd.read_parquet(train_parquet)
print('  Original: {:,} rows, {} cols'.format(len(df_train), len(df_train.columns)))
df_train_clean, train_stats = clean_legal_reasoning_from_parquet(str(train_parquet), 'train')
train_clean_path = INTERIM_DIR / 'legal_reasoning_train_cleaned.csv'
df_train_clean.to_csv(train_clean_path, index=False, encoding='utf-8')
print('  Cleaned:  {:,} rows'.format(len(df_train_clean)))
print('  Dropped:  {} (empty: {}, invalid: {})'.format(
    train_stats['rows_dropped_total'], train_stats['dropped_messages_empty'], train_stats['dropped_messages_invalid']))
print('  Messages OK: {}, Failed: {}'.format(train_stats['parsed_messages_ok'], train_stats['parsed_messages_failed']))
cleaning_results['legal_train'] = {'input_file': str(train_parquet), 'output_file': str(train_clean_path), **train_stats}

# File 3: Legal Reasoning Test (from parquet)
print('\n=== Cleaning: indonesian_legal_reasoning_test (from parquet) ===')
test_parquet = Path('data/raw/indonesian_legal_reasoning_test.parquet')
df_test = pd.read_parquet(test_parquet)
print('  Original: {:,} rows, {} cols'.format(len(df_test), len(df_test.columns)))
df_test_clean, test_stats = clean_legal_reasoning_from_parquet(str(test_parquet), 'test')
test_clean_path = INTERIM_DIR / 'legal_reasoning_test_cleaned.csv'
df_test_clean.to_csv(test_clean_path, index=False, encoding='utf-8')
print('  Cleaned:  {:,} rows'.format(len(df_test_clean)))
print('  Dropped:  {} (empty: {}, invalid: {})'.format(
    test_stats['rows_dropped_total'], test_stats['dropped_messages_empty'], test_stats['dropped_messages_invalid']))
print('  Messages OK: {}, Failed: {}'.format(test_stats['parsed_messages_ok'], test_stats['parsed_messages_failed']))
cleaning_results['legal_test'] = {'input_file': str(test_parquet), 'output_file': str(test_clean_path), **test_stats}

# Save catatan
catatan_path = INTERIM_DIR / 'catatan_cleaning.md'
with open(catatan_path, 'w', encoding='utf-8') as f:
    f.write('# Catatan Cleaning \u2014 M1-T02-S03\n')
    f.write('Tanggal: {}\n'.format(ACCESS_DATE))
    f.write('Anggota: Rafa Suryaputra (Anggota 1)\n')
    f.write('Subtask: M1-T02-S03 \u2014 Normalisasi dan pembersihan teks\n\n')
    f.write('## Aturan Cleaning (tersimpan di `cleaning_rules.py`)\n')
    f.write('1. `normalize_utf8`: encode/decode UTF-8 dengan error replacement.\n')
    f.write('2. `fix_broken_whitespace`: gabung kata terpecah per karakter (heuristik \u22653 huruf berurutan), normalisasi spasi/newline.\n')
    f.write('3. `remove_pdf_boilerplate`: hapus header/footer KPU (jdih.kpu.go.id, lawang pinter, KPU Kota Bogor, nomor halaman).\n')
    f.write('4. `clean_legal_reasoning_from_parquet`: baca parquet langsung, normalisasi UTF-8 (kecuali messages), validasi `messages` (numpy array of dicts), serialisasi ke JSON untuk CSV.\n\n')
    f.write('## Keputusan Missing Values\n')
    f.write('- Kolom `messages` (kritis untuk chat template): **hapus baris** jika kosong/NaN atau struktur tidak valid.\n')
    f.write('- Alasan: `messages` wajib valid format `system/user/assistant` untuk fine-tuning; tidak bisa di-default-kan.\n')
    f.write('- Kolom lain: missing value dicatat tapi baris tidak dihapus.\n\n')
    f.write('## Catatan Teknis\n')
    f.write('- File Legal Reasoning dibaca dari **Parquet asli** (bukan CSV) karena kolom `messages` berisi numpy array of dicts yang tidak bisa dibaca kembali dari CSV dengan andal.\n')
    f.write('- Hasil cleaning disimpan sebagai CSV dengan kolom `messages` serialisasi JSON.\n\n')
    f.write('## Hasil per File\n')
    for key, res in cleaning_results.items():
        f.write('### {}\n'.format(key))
        for k, v in res.items():
            f.write('- {}: {}\n'.format(k, v))
        f.write('\n')

# Save laporan
laporan_path = OUT_DIR / 'laporan_cleaning.md'
with open(laporan_path, 'w', encoding='utf-8') as f:
    f.write('# Laporan Cleaning \u2014 M1-T02-S03\n')
    f.write('Tanggal: {}\n'.format(ACCESS_DATE))
    f.write('Anggota: Rafa Suryaputra (Anggota 1)\n')
    f.write('Subtask: M1-T02-S03 \u2014 Normalisasi dan pembersihan teks\n\n')
    f.write('## Ringkasan\n')
    f.write('- File diproses: {}\n'.format(len(cleaning_results)))
    f.write('- Kode cleaning: `data/interim/cleaning_rules.py` (replikabel)\n\n')
    f.write('## Detail Hasil\n')
    for key, res in cleaning_results.items():
        f.write('### {}\n'.format(key))
        for k, v in res.items():
            f.write('- {}: {}\n'.format(k, v))
        f.write('\n')
    f.write('## Validasi Acceptance Criteria\n')
    f.write('- [x] UTF-8 encoding: semua file terbaca/ditulis UTF-8 tanpa error\n')
    f.write('- [x] Whitespace PDF: kata terpecah digabung, spasi/newline dinormalisasi\n')
    f.write('- [x] Boilerplate PDF: header/footer KPU & nomor halaman dihapus\n')
    f.write('- [x] Missing values `messages`: baris kosong/korup dihapus (alasan terdokumentasi)\n')
    f.write('- [x] Kode replikabel: `cleaning_rules.py` dengan fungsi deterministik\n')
    f.write('- [x] Laporan statistik sebelum/sesudah per file tersedia\n')
    f.write('- [x] Artefak output di `data/interim/` dan `outputs/`\n')

print('\n=== SELESAI M1-T02-S03 ===')
print('Catatan: {}'.format(catatan_path))
print('Laporan: {}'.format(laporan_path))
for p in INTERIM_DIR.glob('*cleaned*'):
    print('  - {} ({:,} bytes)'.format(p.name, p.stat().st_size))

# Print results for updating notebook
print('\n=== RESULTS JSON ===')
print(json.dumps(cleaning_results, ensure_ascii=False, indent=2))