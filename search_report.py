"""Audit paired retrieval ranks without downloading weights or external data."""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path


def report(data):
    rows = data['ranks']
    labels = json.loads(Path('research/expanded/questions.json').read_text())
    if set(rows) != {qid for qid, (_, refs) in labels.items() if refs} or len(rows) != 1000:
        raise ValueError('Expected exactly the 1,000 answerable test IDs')
    groups = defaultdict(list)
    for row in rows.values():
        a, b = row['keyword'], row['hybrid']
        if any(type(x) is not int or not 0 <= x <= 3 for x in (a,b)):
            raise ValueError('Invalid top-three rank')
        groups[row['title']].append((a,b))
    lines = ['# Passage retrieval audit', '',
             f"{len(rows):,} answerable questions · {data['passages']} unique paragraphs · {len(groups)} articles",
             '', '| Metric | Keyword | Hybrid | Change (points) | 95% interval | Gained | Lost |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for k in (1,3):
        paired = [[(int(0 < a <= k), int(0 < b <= k)) for a,b in group]
                  for group in groups.values()]
        flat = [pair for group in paired for pair in group]
        a, b = [100*sum(col)/len(flat) for col in zip(*flat)]
        blocks = [(sum(y-x for x,y in group), len(group)) for group in paired]
        rng = random.Random(18)
        deltas = []
        for _ in range(5000):
            diff, size = zip(*rng.choices(blocks, k=len(blocks)))
            deltas.append(100*sum(diff)/sum(size))
        deltas.sort()
        lines.append(f'| Recall@{k} | {a:.1f}% | {b:.1f}% | {b-a:+.1f} | '
                     f'{deltas[125]:+.2f} to {deltas[4874]:+.2f} | '
                     f'{flat.count((0,1))} | {flat.count((1,0))} |')
    lines.extend(['', 'A hit means the annotated paragraph appears within the first k results. '
                  'Gained and lost count questions that changed from miss to hit or hit to miss. '
                  'Intervals resample whole articles in pairs 5,000 times with seed 18.',
                  '', 'The corpus includes paragraphs from all 2,000 SQuAD 2.0 test items. '
                  'Only answerable questions have a target source. Paragraphs are supplied directly, '
                  'without PDF parsing, chunking or reader inference. This exploratory comparison reuses '
                  'the reader evaluation split. It cannot establish improved answer accuracy or safety.',
                  '', '## Inspect changed cases', ''])
    for a,b,label in [(False,True,'Recovered'),(True,False,'Lost')]:
        for qid,r in rows.items():
            if bool(r['keyword'])==a and bool(r['hybrid'])==b:
                lines.append(f"- {label} · {r['title']} · {labels[qid][0]} (`{qid}`)")
                break
    lines.extend(['', 'Rank zero means absent from the top three. See [per-question ranks](retrieval_ranks.json) '
                  'and [SQuAD attribution](../THIRD_PARTY.md).'])
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    result = report(json.loads(Path('research/retrieval_ranks.json').read_text()))
    dest = Path('research/Retrieval.md')
    if '--check' in sys.argv:
        if dest.read_text() != result:
            raise SystemExit('Retrieval report differs from saved ranks')
    else:
        dest.write_text(result)
    print(result)
