"""Compare identical candidates across policies. No model download required."""
import csv,json
from study import ROOT,POLICIES,decide

def score(rows,benchmark=False):
    summary=[]
    for name,t in POLICIES.items():
        guard=name.endswith('check')
        counts=dict(correct=0,answered=0,wrong_positive=0,refused_positive=0,negative_answered=0,no_hit=0,positive=0,negative=0)
        for r in rows:
            b=r if benchmark else r['best']
            a,reason=decide(r['question'],b,t,guard)
            negative=r['missing'] if benchmark else r['gold'] is None
            good=r['correct'] if benchmark else (a or '').lower().strip(' .')==(r['gold'] or '').lower().strip(' .')
            counts['negative' if negative else 'positive']+=1
            counts['correct']+=int(negative if not a else good)
            counts['no_hit']+=int(b is None)
            counts['answered']+=int(bool(a))
            counts['negative_answered']+=int(negative and bool(a))
            counts['refused_positive']+=int(not negative and not a)
            counts['wrong_positive']+=int(not negative and bool(a) and not good)
            if not benchmark: r.setdefault('decisions',[]).append([a,reason])
        assert counts['correct']+sum(counts[k] for k in ['wrong_positive','refused_positive','negative_answered'])==len(rows)
        summary.append(dict(policy=name,**counts))
    return summary
if __name__=='__main__':
    cases=json.loads((ROOT/'research/trials.json').read_text())
    saved=json.loads((ROOT/'research/dashboard.json').read_text())
    assert len(cases)==36 and len(saved)==400
    for k in range(0,36,3):
        trio=cases[k:k+3]
        assert len({r['question'] for r in trio})==1
        assert [r['condition'] for r in trio]==['Sufficient','Incomplete','Missing']
    data={'Controlled':score(cases),'Benchmark':score(saved,True)}
    with (ROOT/'research/comparison.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['dataset',*data['Controlled'][0]])
        writer.writeheader()
        for dataset,rows in data.items():
            for row in rows:writer.writerow(dict(dataset=dataset,**row))
    payload=json.dumps(dict(data=data,cases=cases)).replace('<','\\u003c')
    template=(ROOT/'lab.template').read_text()
    (ROOT/'EvidenceLab.html').write_text(template.replace('__DATA__',payload))
