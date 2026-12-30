"""Reader-only expansion. No retrieval and no overlap with the original question IDs."""
import hashlib,json,random,resource,sys,platform
from pathlib import Path
from portable import Reader
from research.squad2_evaluate import compute_exact,compute_f1
OUT=Path('research/expanded')
def sample(path):
    blob=Path(path).read_bytes()
    assert hashlib.sha256(blob).hexdigest()=='80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8'
    prior=json.load(open('research/evaluation.json'))
    skip={r['id'] for r in prior}
    dev={r['title'] for r in prior if r['split']=='development'}
    rng=random.Random(150)
    selected=[]
    for split,n in [('development',150),('test',1000)]:
        pools=[[],[]]
        for art in json.loads(blob)['data']:
            if (art['title'] in dev)!=(split=='development'):continue
            for para in art['paragraphs']:
                for r in para['qas']:
                    if r['id'] not in skip:
                        pools[int(r['is_impossible'])].append(dict(id=r['id'],split=split,title=art['title'],context=para['context'],q=r['question'],gold=[a['text'] for a in r['answers']]))
        for pool in pools:selected.extend(rng.sample(pool,n))
    assert len({r['id'] for r in selected})==2300
    return selected
if __name__=='__main__':
    path,folder,name=sys.argv[1:]
    data=sample(path)
    model=Reader(folder)
    assert model.kind=={'mini':'bert','roberta':'roberta'}[name]
    dest=OUT/(name+'.jsonl')
    rows=[json.loads(x) for x in dest.read_text().splitlines()] if dest.exists() else []
    assert [r['id'] for r in rows]==[r['id'] for r in data[:len(rows)]]
    if len(rows)==len(data):
        print("Using completed records",name)

        sys.exit(0)
    with dest.open('a') as f:
        for i,r in enumerate(data[len(rows):],len(rows)):
            p=model.predict(r['q'],r['context'])
            g=r['gold'] or ['']
            em=max(compute_exact(x,p['answer']) for x in g)
            f1=max(compute_f1(x,p['answer']) for x in g)
            out=dict(id=r['id'],title=r['title'],split=r['split'],missing=not r['gold'],correct=bool(r['gold'] and em),f1=f1 if r['gold'] else 0,**p)
            print(json.dumps(out),file=f,flush=True)
            if i%100==0:print(name,i,flush=True)
    (OUT/(name+'-environment.json')).write_text(json.dumps(dict(system=platform.system(),machine=platform.machine(),peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,weights_bytes=model.size,python=platform.python_version()),indent=2))
