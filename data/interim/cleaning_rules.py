"""
Modul Cleaning Rules — M1-T02-S03
Normalisasi dan pembersihan teks untuk dataset Nalar Warga.

Fungsi-fungsi ini deterministik dan replikabel.
"""

import re
import json
import pandas as pd
import numpy as np


# ============================================================
# 1. NORMALISASI UTF-8
# ============================================================

def normalize_utf8(text: str) -> str:
    """Pastikan teks valid UTF-8, ganti karakter tidak valid."""
    if not isinstance(text, str):
        text = str(text)
    return text.encode('utf-8', errors='replace').decode('utf-8')


# ============================================================
# 2. PERBAIKAN WHITESPACE PDF
# ============================================================

def fix_broken_whitespace(text: str) -> str:
    """
    Perbaiki whitespace rusak khas PDF (PyMuPDF):
    - Gabung kata terpecah per karakter: "d e m o k r a s i" -> "demokrasi"
    - Hapus spasi berlebih di sekitar newline
    - Normalisasi newline (max 2 beruntun)
    Heuristik: pola huruf(spasi)huruf(spasi)huruf... minimal 4 karakter berturut.
    """
    if not isinstance(text, str):
        return str(text)
    
    # Pola: karakter non-spasi diikuti spasi, berulang >= 3 kali (kata terpecah)
    def join_broken_words(match):
        return ''.join(match.group().split())
    
    pattern = r'(?:\S\s){3,}\S'
    text = re.sub(pattern, join_broken_words, text)
    
    # Normalisasi spasi di sekitar newline
    text = re.sub(r' +\n', '\n', text)
    text = re.sub(r'\n +', '\n', text)
    text = re.sub(r' {2,}', ' ', text)
    
    # Max 2 newline beruntun
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text


# ============================================================
# 3. PENGHAPUSAN BOILERPLATE PDF KPU
# ============================================================

def remove_pdf_boilerplate(text: str) -> str:
    """
    Hapus boilerplate PDF KPU yang jelas:
    - Header: "jdih.kpu.go.id", "lawang pinter", "KPU Kota Bogor"
    - Footer: nomor halaman saja di baris (pola ^\d+$)
    - Baris kosong berlebih
    """
    if not isinstance(text, str):
        return str(text)
    
    lines = text.split('\n')
    cleaned_lines = []
    
    boilerplate_patterns = [
        r'^jdih\.kpu\.go\.id$',
        r'^lawang pinter$',
        r'^KPU Kota Bogor$',
        r'^\d+$',  # nomor halaman saja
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


# ============================================================
# 4. PIPELINE CLEANING PDF
# ============================================================

def apply_pdf_cleaning_pipeline(text: str) -> str:
    """Pipeline lengkap cleaning teks PDF."""
    text = normalize_utf8(text)
    text = fix_broken_whitespace(text)
    text = remove_pdf_boilerplate(text)
    return text


# ============================================================
# 5. VALIDASI MESSAGES (CHAT TEMPLATE)
# ============================================================

def is_valid_messages(msg) -> bool:
    """Validasi struktur messages: list/array of dicts dengan role valid dan content."""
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
    except Exception:
        return False


def serialize_messages(msg) -> str:
    """Serialisasi messages ke JSON string untuk penyimpanan CSV."""
    if isinstance(msg, np.ndarray):
        return json.dumps(msg.tolist(), ensure_ascii=False)
    elif hasattr(msg, '__iter__') and not isinstance(msg, (str, dict)):
        return json.dumps(list(msg), ensure_ascii=False)
    else:
        return json.dumps(msg, ensure_ascii=False)


# ============================================================
# 6. CLEANING LEGAL REASONING DARI PARQUET
# ============================================================

def clean_legal_reasoning_from_parquet(parquet_path: str, source_name: str):
    """
    Baca parquet, bersihkan, return (DataFrame bersih, stats dict).
    
    Catatan: Kolom `messages` TIDAK dinormalisasi UTF-8 karena berisi numpy array,
    bukan string. Normalisasi UTF-8 hanya diterapkan pada kolom string lainnya.
    """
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
    
    # 1. Normalisasi UTF-8 semua kolom string KECUALI messages
    for col in df.columns:
        if df[col].dtype == 'object' and col != 'messages':
            df[col] = df[col].apply(normalize_utf8)
    
    # 2. Validasi dan filter messages
    if 'messages' in df.columns:
        mask_valid = df['messages'].apply(is_valid_messages)
        stats['parsed_messages_ok'] = int(mask_valid.sum())
        stats['parsed_messages_failed'] = int((~mask_valid).sum())
        stats['dropped_messages_invalid'] = int((~mask_valid).sum())
        stats['dropped_messages_empty'] = int((~mask_valid).sum())
        df = df[mask_valid].copy()
        
        # Serialisasi messages ke JSON string
        df['messages'] = df['messages'].apply(serialize_messages)
    
    # 3. Reset index
    df = df.reset_index(drop=True)
    stats['final_rows'] = len(df)
    stats['rows_dropped_total'] = stats['original_rows'] - stats['final_rows']
    
    return df, stats


# ============================================================
# 7. CONTOH PENGGUNAAN
# ============================================================

if __name__ == '__main__':
    # Contoh: cleaning PDF
    # with open('data/interim/Buku_Pintar_Pemilu_dan_Demokrasi_extracted.txt', 'r', encoding='utf-8') as f:
    #     raw = f.read()
    # cleaned = apply_pdf_cleaning_pipeline(raw)
    # with open('data/interim/buku_pintar_cleaned.txt', 'w', encoding='utf-8') as f:
    #     f.write(cleaned)
    
    # Contoh: cleaning Legal Reasoning
    # df_clean, stats = clean_legal_reasoning_from_parquet(
    #     'data/raw/indonesian_legal_reasoning_train.parquet', 'train'
    # )
    # df_clean.to_csv('data/interim/legal_reasoning_train_cleaned.csv', index=False, encoding='utf-8')
    pass