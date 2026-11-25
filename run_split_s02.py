import json, random
from pathlib import Path
from collections import defaultdict

cfg=json.load(open('data/interim/split_config.json',encoding='utf-8'))
seed=cfg['random_seed']
rows=[json.loads(l) for l in open('data/interim/qa_pairs_validated.jsonl',encoding='utf-8')]
groups={}
for r in rows:
    groups.setdefault(r['source_chunk_id'],[]).append(r)

names=list(groups)
random.seed(seed)
random.shuffle(names)

targets={'train':16,'validation':2,'test':2}
assign={}
counts={k:0 for k in targets}
for g in names:
    rem={k:targets[k]-counts[k] for k in targets}
    choice=max(rem,key=lambda k:rem[k])
    assign[g]=choice
    counts[choice]+=len(groups[g])

out={'train':[],'validation':[],'test':[]}
for g,split in assign.items():
    for r in groups[g]:
        r2=dict(r); r2['split']=split
        out[split].append(r2)

Path('data/processed').mkdir(exist_ok=True)
for sp in out:
    with open(f'data/processed/{sp}.jsonl','w',encoding='utf-8') as f:
        for r in out[sp]:
            f.write(json.dumps(r,ensure_ascii=False)+'\n')

print('counts', {k:len(v) for k,v in out.items()})
print('group assignment', assign)
allids=[r['source_chunk_id'] for sp in out for r in out[sp]]
assert len(allids)==len(rows)
g2s=defaultdict(set)
for sp in out:
    for r in out[sp]:
        g2s[r['source_chunk_id']].add(sp)
assert all(len(v)==1 for v in g2s.values())
print('anti-leakage OK')
