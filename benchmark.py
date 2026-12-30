"""Rank each split independently. Keep relevance labels tied to the annotated passage."""

import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

from engine import model
from research.squad2_evaluate import compute_exact

data = json.loads(Path("research/evaluation.json").read_text())
path = Path("research/runs.jsonl")
done = (
    {json.loads(l)["id"] for l in path.read_text().splitlines()}
    if path.exists()
    else set()
)
for split in ["development", "test"]:
    rows = [r for r in data if r["split"] == split]
    docs = list(dict.fromkeys(r["context"] for r in rows))
    v = TfidfVectorizer(stop_words="english", sublinear_tf=True)
    X = v.fit_transform(docs)
    for j, r in enumerate(rows):
        if r["id"] in done:
            continue
        q = r["question"]
        sims = (X @ v.transform([q]).T).toarray().ravel()
        ranked = [int(i) for i in sims.argsort(kind="stable")[::-1][:3] if sims[i] > 0]
        gold = docs.index(r["context"])
        hits = []
        for i in ranked:
            p = model("mini").predict(q, docs[i])
            hits.append(
                dict(
                    doc=i,
                    margin=p["margin"],
                    answer=p["answer"],
                    correct=bool(
                        i == gold
                        and any(compute_exact(g, p["answer"]) for g in r["answers"])
                    ),
                )
            )
        with path.open("a") as f:
            print(
                json.dumps(
                    dict(
                        id=r["id"],
                        split=split,
                        title=r["title"],
                        gold=gold,
                        missing=r["unanswerable"],
                        hits=hits,
                    )
                ),
                file=f,
            )
        if j % 20 == 0:
            print(split, j, flush=True)
