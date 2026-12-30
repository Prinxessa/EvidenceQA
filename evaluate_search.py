"""Compare source retrieval on the frozen SQuAD evaluation split."""
import json
import sys
from pathlib import Path
from expand import sample
from retrieval import PassageIndex


def run(path):
    rows = [r for r in sample(path) if r['split'] == 'test']
    docs = list(dict.fromkeys(r['context'] for r in rows))
    ids = {text: i for i, text in enumerate(docs)}
    queries = [r for r in rows if r['gold']]
    assert len(queries) == 1000 and len(rows) == 2000
    results = {}
    for method in ('keyword', 'hybrid'):
        index = PassageIndex(docs, method == 'hybrid')
        for row in queries:
            record = results.setdefault(row['id'], {'title': row['title']})
            source = ids[row['context']]
            record[method] = next((rank for rank, (idx, _) in enumerate(index.rank(row['q']), 1)
                                   if idx == source), 0)
    output = dict(passages=len(docs), ranks=results)
    Path('research/retrieval_ranks.json').write_text(json.dumps(output, indent=1)+'\n')
    return output


if __name__ == '__main__':
    from search_report import report
    print(report(run(sys.argv[1])))
