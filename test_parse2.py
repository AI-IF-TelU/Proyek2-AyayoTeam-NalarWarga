import pandas as pd
import json
import re

df = pd.read_csv('data/interim/indonesian_legal_reasoning_train_extracted.csv', encoding='utf-8')
msg = df.iloc[0]['messages']

print('Testing various parsing approaches...')
print()

# Approach 1: Try to fix the string to be valid JSON
# The string uses single quotes for structure, but content has double quotes and newlines
# Let's try to make it valid JSON

def parse_messages(msg_str):
    """Parse messages string that may have mixed quotes and newlines."""
    # First, try to handle the newlines in content by replacing them with \n
    # But we need to be careful - only newlines inside content strings
    
    # The structure is: [{'role': 'x', 'content': 'y'}, ...]
    # where y can contain newlines and quotes
    
    # Try: replace single quotes around keys/values with double quotes
    # but not single quotes inside content
    
    # This is tricky. Let's try a different approach:
    # The original data from parquet was a list of dicts. 
    # When saved to CSV, pandas uses repr() which gives us this format.
    
    # Let's try to use the original parquet file instead
    pass

# Check if we can read the parquet directly
import pandas as pd
df_parquet = pd.read_parquet('data/raw/indonesian_legal_reasoning_train.parquet')
print('Parquet columns:', df_parquet.columns.tolist())
print('Parquet messages type:', type(df_parquet.iloc[0]['messages']))
print('Parquet messages sample:', df_parquet.iloc[0]['messages'])