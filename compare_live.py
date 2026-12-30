"""Run the five demonstration prompts with a fixed retrieval cutoff."""
import csv
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen

questions=[
    ('Where will interviews take place?',None),
    ('What is the Aurora Fellowship application fee?',None),
    ('When will applicants receive their acceptance letters?',None),
    ('What is the housing deposit?','800 yuan'),
    ('How many recommendation letters are required?','two'),
]
def run():
    rows=[]
    for q,gold in questions:
        for mode in ('mini','roberta','both','checked'):
            checked=mode=='checked'
            reader='both' if checked else mode
            flag='on' if checked else 'off'
            data=urlencode(dict(q=q,t=6,mode=reader,conflict='on',guard=flag,verify=flag)).encode()
            req=Request('http://127.0.0.1:8767/ask',data,{'X-Local':'yes'})
            with urlopen(req,timeout=90) as response:
                r=json.load(response)
            assert r['mode']==reader and r['threshold']==6 and r['type_check']==r['evidence_check']==checked
            for hit in r['hits']+r.get('second_hits',[]):
                assert hit['answer']==hit['text'][hit['start']:hit['end']]
            rows.append(dict(question=q,mode=mode,expected=gold or 'Abstain',returned=r['answer'] or 'Abstain',correct=gold==r['answer'],reason=r['reason']))
            print(mode,r['answer'])
    with Path('research/live_modes.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
if __name__=='__main__':
    run()
