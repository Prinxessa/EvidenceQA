"""Run matched evidence trials against the local EvidenceQA service."""
import json, re, urllib.request, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parent
import os
BASE=os.environ.get("EVIDENCE_URL","http://127.0.0.1:8767")
POLICIES={'Return retrieved candidate':-float('inf'),'Margin > 0':0,'Margin > 6':6,'Margin > 6 + type check':6}
def mismatch(q,a):
    q=q.lower().strip()
    time=re.fullmatch(r'(?:in |on )?(?:january|february|march|april|may|june|july|august|september|october|november|december)(?: \d{4})?|(?:19|20)\d\d',a.strip(' .').lower())
    if q.startswith('where ') and time: return 'The question asks for a place, but the candidate looks like a date.'
    if re.search(r'\b(fee|cost|price|deposit|rent|tuition)\b',q) and q.startswith(('how much ','what is ','what was ')) and not re.search(r'\d|[$£€¥]|\b(free|zero|dollars?|yuan|euros?|pounds?|usd|rmb|cny)\b',a,re.I):
        return 'The question appears to ask for a price, but no amount or currency was recognized.'
    return ''
def decide(q,b,t,guard=False):
    if not b: return None,'No matching passage. The reader did not run.'
    if b['margin']<=t: return None,'The candidate did not clear the margin threshold.'
    reason=mismatch(q,b['answer']) if guard else ''
    return (None,reason) if reason else (b['answer'],'Returned the highest-scoring candidate.')
def post(body,kind):
    req=urllib.request.Request(BASE+'/ask',body,{'Content-Type':kind,'X-Local':'yes'})
    with urllib.request.urlopen(req,timeout=120) as res: return json.load(res)
def trial(q,text):
    boundary=uuid.uuid4().hex
    body=''.join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"{extra}\r\n\r\n{v}\r\n' for k,extra,v in [('q','',q),('t','','0'),('docs','; filename="guide.txt"',text)])+f'--{boundary}--\r\n'
    return post(body.encode(),'multipart/form-data; boundary='+boundary)['best']
def build():
    records=[]
    for line in (ROOT/'cases.txt').read_text().splitlines():
        q,gold,full,partial,absent=line.split('|')
        assert gold in full and gold not in partial+absent
        for condition,doc in zip(['Sufficient','Incomplete','Missing'],[full,partial,absent]):
            b=trial(q,doc)
            if b: assert doc[b['start']:b['end']]==b['answer']
            records.append(dict(question=q,condition=condition,text=doc,gold=gold if condition=='Sufficient' else None,best=b))
    (ROOT/'research/trials.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__': build()
