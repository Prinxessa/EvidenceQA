"""Replay identical live candidates with and without the event check."""
import csv
import json
import os
import urllib.parse
from pathlib import Path
import study
from evidence import evaluate

study.BASE = os.getenv("EVIDENCE_URL", "http://127.0.0.1:8767")
root = Path(__file__).resolve().parent
rows = []
def compare(group, q, gold, b):
    result = dict(group=group, question=q, expected=gold or 'ABSTAIN',
                  candidate=b and b['answer'], margin=b and b['margin'])
    for name, verify in [('type', False), ('combined', True)]:
        a, reason = evaluate(q,b,6,True,verify)
        result[name] = a or 'ABSTAIN'
        result[name+'_ok'] = (a or '').lower().strip(' .') == (gold or '').lower().strip(' .')
        result[name+'_reason'] = reason
    rows.append(result)

with (root/'research/challenge.csv').open() as f:
    for r in csv.DictReader(f):
        if r['guard'] != 'on':
            continue
        q = r['question']
        response = study.post(urllib.parse.urlencode(dict(q=q,t=6,guard='on',verify='on')).encode(),
                              'application/x-www-form-urlencoded')
        compare('previous',q,None if r['expected']=='ABSTAIN' else r['expected'],response['best'])
        expected = 'combined' if response.get('evidence_check') else 'type'
        assert (response['answer'] or 'ABSTAIN') == rows[-1][expected]
print('Server mode:', 'updated' if response.get('evidence_check') else 'original + local rule replay')
for line in (root/'verify_cases.txt').read_text().splitlines():
    q,gold,text = line.split('|')
    compare('fresh',q,gold,study.trial(q,text))
for group in ('previous','fresh'):
    items = [r for r in rows if r['group']==group]
    assert len(items)==12
    for key in ('type','combined'):
        print(group,key,sum(r[key+'_ok'] for r in items),'/ 12 correct,',
              sum(r[key]!='ABSTAIN' and r['expected']=='ABSTAIN' for r in items),'unsupported,',
              sum(r[key]=='ABSTAIN' and r['expected']!='ABSTAIN' for r in items),'unnecessary refusals')
    for r in items:
        if not r['combined_ok']:
            print('REVIEW',r['question'],r['combined'],'expected',r['expected'])
with (root/'research/verification.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
