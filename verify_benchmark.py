"""Rescore stored predictions. Use the first occurrence when offsets are unavailable."""
import json
from pathlib import Path
from evidence import evaluate

root=Path(__file__).resolve().parent/'research'
docs=list(dict.fromkeys(r['context'] for r in json.loads((root/'evaluation.json').read_text()) if r['split']=='test'))
rows=json.loads((root/'dashboard.json').read_text())
assert len(rows)==400
for verify in (False,True):
    correct=unsupported=refused=0
    for r in rows:
        text=docs[r['doc']]
        i=text.index(r['answer'])
        b=dict(r,text=text,start=i,end=i+len(r['answer']))
        a,_=evaluate(r['question'],b,6,True,verify)
        correct+=int(r['correct'] if a else r['missing'])
        unsupported+=int(bool(a) and r['missing'])
        refused+=int(not a and not r['missing'])
    print('combined' if verify else 'type',correct,'/ 400 correct,',unsupported,'negative answers,',refused,'positive refusals')
