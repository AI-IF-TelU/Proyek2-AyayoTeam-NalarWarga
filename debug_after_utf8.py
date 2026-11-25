import pandas as pd
import numpy as np

# Test the exact same flow as the cleaning function
df = pd.read_parquet('data/raw/indonesian_legal_reasoning_train.parquet')

print('Columns:', df.columns.tolist())
print('Messages dtype:', df['messages'].dtype)
print('Messages sample type:', type(df['messages'].iloc[0]))

# Normalize UTF-8 first (this is what the cleaning function does)
def normalize_utf8(text):
    if not isinstance(text, str):
        text = str(text)
    return text.encode('utf-8', errors='replace').decode('utf-8')

for col in df.columns:
    if df[col].dtype == 'object':
        df[col] = df[col].apply(normalize_utf8)

print('\nAfter UTF-8 normalization:')
print('Messages dtype:', df['messages'].dtype)
print('Messages sample type:', type(df['messages'].iloc[0]))
print('Messages sample:', df['messages'].iloc[0])

# Now test validation
def is_valid_messages(msg):
    if msg is None:
        return False
    try:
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
        print('Exception:', e, 'type:', type(msg))
        return False

print('\nTesting validation after UTF-8 normalization...')
mask_valid = df['messages'].apply(is_valid_messages)
print('Valid:', mask_valid.sum(), 'Invalid:', (~mask_valid).sum())