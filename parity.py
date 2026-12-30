import json,sys
from portable import Reader
from pathlib import Path
m=Reader(sys.argv[1])
d=json.load(open('research/evaluation.json'))
prior=json.load(open('research/provided.json'))
errors=[]
for r in [r for r in d if r['split']=='test'][::10]:
    p=m.predict(r['question'],r['context'])
    old=prior[r['id']]
    assert p['answer']==old['answer'],(p,old)
    errors.append(abs(p['margin']-old['margin']))
print('Matched',len(errors),'spans. Maximum margin difference',max(errors))
assert max(errors)<0.01
