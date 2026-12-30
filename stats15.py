"""Predefined metrics and paired, article-level resampling."""
import json,csv
from pathlib import Path
import numpy as np
from research.squad2_evaluate import normalize_answer
P=Path('research/expanded')
def load(name):
    rows=list(map(json.loads,(P/(name+'.jsonl')).read_text().splitlines()))
    assert len(rows)==len(set(r['id'] for r in rows))==2300
    return rows
def arrays(rows):
    return (np.array([r['margin'] for r in rows]),np.array([r['correct'] for r in rows]),np.array([r['missing'] for r in rows]))
def tune(rows):
    m,c,y=arrays(rows[:300])
    return max(range(-25,26),key=lambda t:(np.where(m>t,c,y).sum(),(m>t).sum(),-abs(t)))
def rate(n,d):
    return round(100*n/d,3) if d else None
def main():
    a,b=map(load,['mini','roberta'])
    assert all((i['id'],i['missing'])==(j['id'],j['missing']) for i,j in zip(a,b))
    assert not {r['title'] for r in a[:300]}&{r['title'] for r in a[300:]}
    assert all(r['split']==('test' if i>=300 else 'development') for i,r in enumerate(a))
    assert not {r['id'] for r in a}&{r['id'] for r in json.load(open('research/evaluation.json'))}
    titles=np.array([r['title'] for r in a[300:]])
    indices=np.unique(titles,return_inverse=True)[1]
    n=indices.max()+1
    draws=np.random.default_rng(150).integers(n,size=(5000,n))
    lengths=np.bincount(indices)[draws].sum(1)
    def interval(values):
        samples=100*np.bincount(indices,weights=values)[draws].sum(1)/lengths
        return [float(round(x,2)) for x in np.percentile(samples,[2.5,97.5])]
    table=[]; times={}; decisions={}; cuts={}; curves={}
    def add(name,mask,rows):
        m,c,y=arrays(rows)
        assert y.sum()==1000
        right=np.where(mask,c,y)
        decisions[name]=right
        tp=(~mask&y).sum()
        f=np.array([r['f1'] for r in rows])
        table.append(dict(policy=name,correct=int(right.sum()),accuracy=rate(right.sum(),len(y)),ci=interval(right),
            coverage=rate(mask.sum(),len(y)),precision=rate((mask&c).sum(),mask.sum()),
            unsupported=int((mask&y).sum()),missed=int((~mask&~y).sum()),
            refusal_precision=rate(tp,(~mask).sum()),refusal_recall=rate(tp,y.sum()),
            refusal_f1=rate(2*tp,(~mask).sum()+y.sum()),token_f1=round(float(100*np.where(mask,f,y).mean()),2)))
    for name,rows in [('MiniLM',a),('RoBERTa',b)]:
        cuts[name]=t=tune(rows)
        test=rows[300:]
        m,c,y=arrays(test)
        times[name]=dict(zip(['mean','median','p95'],[round(float(v)*1000,2) for v in [np.mean([r['seconds'] for r in test]),*np.percentile([r['seconds'] for r in test],[50,95])]]))
        for label,x in [('always',-np.inf),('zero',0),('tuned',t)]:add(name+' '+label,m>x,test)
        curves[name]=[dict(t=i,coverage=rate((m>i).sum(),2000),accuracy=rate(np.where(m>i,c,y).sum(),2000),unsupported=int(((m>i)&y).sum()),missed=int(((m<=i)&~y).sum())) for i in range(-25,26)]
    agree=[i['margin']>cuts['MiniLM'] and j['margin']>cuts['RoBERTa'] and normalize_answer(i['answer'])==normalize_answer(j['answer']) and bool(normalize_answer(i['answer'])) for i,j in zip(a[300:],b[300:])]
    add('Both tuned + agreement',np.array(agree),a[300:])
    deltas={}
    for name,baseline in [('MiniLM tuned','MiniLM zero'),('RoBERTa tuned','RoBERTa zero'),('RoBERTa tuned','MiniLM tuned'),('Both tuned + agreement','MiniLM tuned'),('Both tuned + agreement','RoBERTa tuned')]:
        diff=decisions[name].astype(int)-decisions[baseline]
        sums=np.bincount(indices,weights=diff)
        signs=np.random.default_rng(31).choice([-1,1],size=(10000,n))
        deltas[name+' vs '+baseline]=dict(points=float(round(diff.mean()*100,3)),interval=interval(diff),p=float((1+(abs(signs@sums)>=abs(diff.sum())).sum())/10001))
    report=dict(thresholds=cuts,metrics=table,paired=deltas,latency_ms=times,curves=curves,articles=int(n))
    (P/'summary.json').write_text(json.dumps(report,indent=2))
    with (P/'metrics.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=table[0],lineterminator='\n');w.writeheader();w.writerows(table)
    print(cuts,deltas,times)
if __name__=='__main__':main()
