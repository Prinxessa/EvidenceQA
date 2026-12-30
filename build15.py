import json
from pathlib import Path
p=Path('research/expanded')
summary=json.loads((p/'summary.json').read_text())
summary['resources']={}
for key,name in [('mini','MiniLM'),('roberta','RoBERTa')]:
    env=json.loads((p/(key+'-environment.json')).read_text())
    summary['resources'][name]=round(env['peak_rss']/(1048576 if env['system']=='Darwin' else 1024))

labels = json.loads((p/'questions.json').read_text())
cases = {}
for key, name in [('mini','MiniLM'),('roberta','RoBERTa')]:
    for r in map(json.loads, (p/(key+'.jsonl')).read_text().splitlines()):
        if r['split'] != 'test':
            continue
        q, refs = labels[r['id']]
        assert r['missing'] == (not refs)
        case = cases.setdefault(r['id'], dict(q=q, refs=refs, title=r['title']))
        assert name not in case
        case[name] = [r['margin'], r['answer'], r['correct']]
    assert len(cases) == len(labels) == 2000
    for t, row in enumerate(summary['curves'][name], -25):
        returned = [c for c in cases.values() if c[name][0] > t]
        assert sum(not c['refs'] for c in returned) == row['unsupported']
        assert 1000 - sum(bool(c['refs']) for c in returned) == row['missed']
        assert round(len(returned)/20, 2) == row['coverage']
ranks = json.loads(Path('research/retrieval_ranks.json').read_text())
for qid, rank in ranks['ranks'].items():
    assert cases[qid]['title'] == rank['title'] and cases[qid]['refs']
    cases[qid]['rank'] = [rank['keyword'], rank['hybrid']]
summary['cases'] = list(cases.values())
payload = json.dumps(summary, separators=(',', ':')).replace('<', r'\u003c')
Path('Comparison.html').write_text(Path('comparison.template').read_text().replace('__SUMMARY__', payload))
