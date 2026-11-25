import pandas as pd
import json

df = pd.read_parquet('data/raw/indonesian_legal_reasoning_train.parquet')
print('Messages dtype:', df['messages'].dtype)
print('Messages type:', type(df['messages'].iloc[0]))
print('Messages value:', df['messages'].iloc[0])
print()

msg = df['messages'].iloc[0]
print('Is list?', isinstance(msg, list))
print('Has __iter__?', hasattr(msg, '__iter__'))
print('Len:', len(msg) if hasattr(msg, '__len__') else 'N/A')

# Try iterating
try:
    msg_list = list(msg)
    print('As list:', msg_list)
    print('First item type:', type(msg_list[0]))
    print('First item:', msg_list[0])
except Exception as e:
    print('Error:', e)

# Check if it's numpy array
import numpy as np
print('Is ndarray?', isinstance(msg, np.ndarray))
if isinstance(msg, np.ndarray):
    print('Shape:', msg.shape)
    print('Dtype:', msg.dtype)
    # Convert to list
    as_list = msg.tolist()
    print('As list:', as_list)
    print('First item:', as_list[0])