import json
from pathlib import Path
from collections import Counter
from stats15 import load, P
from expand import sample
from research.squad2_evaluate import compute_exact,normalize_answer
import sys
rows=sample(sys.argv[1])
a,b=load('mini'),load('roberta')
assert len(a)==len(b)==len(rows)
summary=json.loads((P/'summary.json').read_text())
assert list(summary['thresholds'].values())==[2,2]
counts=Counter()
for i,(r,x,y) in enumerate(zip(rows,a,b)):
    for item in (x,y):
        assert item['id']==r['id'] and item['answer']==r['context'][item['start']:item['end']]
        assert item['correct']==any(compute_exact(g,item['answer']) for g in r['gold'])
    if i<300:continue
    for j,metric in enumerate(summary['metrics']):
        pred=x if j<3 or j==6 else y
        answered=pred['margin']>[-float('inf'),0,2][j%3]
        if j==6:
            ax=normalize_answer(x['answer'])
            answered=x['margin']>2 and y['margin']>2 and bool(ax) and ax==normalize_answer(y['answer'])
        counts[j]+=int(pred['correct'] if answered else not r['gold'])
assert [counts[i] for i in range(7)]==[m['correct'] for m in summary['metrics']]
print('Verified 4,600 source spans and all seven decision totals')
