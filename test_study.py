import json
from study import ROOT,decide
from compare import score

cases=json.loads((ROOT/'research/trials.json').read_text())
for row in cases:
    b=row['best']
    if b:
        assert row['text'][b['start']:b['end']]==b['answer']
    assert bool(b)==(row['condition']!='Missing')
assert decide('Where are interviews?',dict(answer='April',margin=12.51),6,True)[0] is None
assert decide('When are interviews?',dict(answer='April',margin=12.51),6,True)[0]=='April'
assert decide('Where?',None,0)[0] is None
assert decide('Where?',dict(answer='Maple Hall',margin=6),6)[0] is None
assert len(score(cases))==4
print('36 stored trials and decision checks passed')
