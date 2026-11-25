import json

with open(r'C:\Users\RAFA\Documents\TUGAS RAFA\SEMESTER 4\ai gen\Proyek2-AyayoTeam-NalarWarga\data\interim\qa_pairs_raw.jsonl', 'r', encoding='utf-8') as f:
    qa_pairs = [json.loads(line) for line in f]

print('Total QA pairs:', len(qa_pairs))
print()
print('Field validation:')
required = ['question', 'answer', 'source_chunk_id', 'module_id', 'topic', 'source_title', 'source_url', 'access_date', 'generation_method']
for field in required:
    count = sum(1 for qa in qa_pairs if field in qa and qa[field])
    print('  ' + field + ': ' + str(count) + '/' + str(len(qa_pairs)))

print()
print('Module distribution:')
from collections import Counter
mod_counts = Counter(q['module_id'] for q in qa_pairs)
for mid in sorted(mod_counts):
    print('  Module ' + str(mid) + ': ' + str(mod_counts[mid]))

print()
print('Sample QA:')
for i, qa in enumerate(qa_pairs[:3]):
    print('  ' + str(i+1) + '. Q: ' + qa['question'])
    print('     A: ' + qa['answer'][:100] + '...')
    print('     Module: ' + str(qa['module_id']) + ', Topic: ' + qa['topic'])
    print()