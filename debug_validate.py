import pandas as pd
import numpy as np

df = pd.read_parquet('data/raw/indonesian_legal_reasoning_train.parquet')

# Test the is_valid_messages function on first few rows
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
        print('Exception:', e)
        return False

# Test on first 5 rows
for i in range(5):
    msg = df['messages'].iloc[i]
    result = is_valid_messages(msg)
    print(f'Row {i}: type={type(msg)}, is_ndarray={isinstance(msg, np.ndarray)}, valid={result}')
    if isinstance(msg, np.ndarray):
        print(f'  Shape: {msg.shape}, dtype: {msg.dtype}')
        print(f'  First element: {msg[0]}')

# Also test with apply
print('\n--- Testing with apply ---')
mask = df['messages'].apply(is_valid_messages)
print(f'Valid count: {mask.sum()}')
print(f'Invalid count: {(~mask).sum()}')