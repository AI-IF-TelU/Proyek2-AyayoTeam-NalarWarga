import pandas as pd
import json
import ast

df = pd.read_csv('data/interim/indonesian_legal_reasoning_train_extracted.csv', encoding='utf-8')
msg = df.iloc[0]['messages']

print('Full message repr:')
print(repr(msg))
print()

# Try json.loads with single quote replacement
try:
    # Replace single quotes with double quotes, but be careful with apostrophes in content
    fixed = msg.replace("'", '"')
    parsed = json.loads(fixed)
    print('json.loads with quote replace worked:', len(parsed))
    for p in parsed:
        print('  role:', p.get('role'), 'content len:', len(p.get('content', '')))
except Exception as e:
    print('json.loads failed:', e)

# Try ast.literal_eval
try:
    parsed = ast.literal_eval(msg)
    print('ast.literal_eval worked:', len(parsed))
except Exception as e:
    print('ast.literal_eval failed:', e)