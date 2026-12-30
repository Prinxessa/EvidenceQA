import json
import random
import statistics
from pathlib import Path

from engine import extract, model, search

files = sorted(Path("samples").glob("*.txt"))
docs = [extract(f.name, f.read_bytes())[0] for f in files]
cases = [
    (0, "When is the Aurora Fellowship application deadline?", "15 March 2027"),
    (0, "How many recommendation letters are required?", "two"),
    (0, "When will interviews take place?", "April"),
    (0, "How will the committee contact candidates?", "email"),
    (1, "When does the campus residence open?", "2 September 2027"),
    (1, "What is the housing deposit?", "800 yuan"),
    (1, "Where do students collect room keys?", "Maple Hall"),
    (0, "What is the Aurora Fellowship application fee?", None),
    (0, "How many students receive the Aurora Fellowship?", None),
    (0, "Where will interviews take place?", None),
    (0, "What email address should applicants use?", None),
    (1, "How much is the monthly housing rent?", None),
    (1, "When does the campus residence close?", None),
    (1, "How many room keys does each student receive?", None),
]


def norm(s):
    return (s or "").lower().strip(" .")


rows = []
for i, q, g in cases:
    r = search(q, docs)
    p = model("mini").predict(q, docs[i]["text"])
    b = r["best"]
    rows.append(
        dict(
            question=q,
            gold=g,
            source=docs[i]["file"],
            provided=p["answer"] if p["margin"] > 0 else None,
            retrieved=r["answer"],
            forced=b["answer"] if b else p["answer"],
            margin=b and b["margin"],
            selected=b and b["file"],
            abstain=None,
        )
    )


def score(a):
    return [
        sum(bool(x) for x in a),
        sum(norm(x) == norm(r["gold"]) for x, r in zip(a, rows)),
        sum(bool(x) and not r["gold"] for x, r in zip(a, rows)),
    ]


out = {
    k: score([r[k] for r in rows])
    for k in ["provided", "retrieved", "forced", "abstain"]
}
rng = random.Random(31)
out["random_mean"] = list(
    map(
        statistics.mean,
        zip(
            *(
                score([r["forced"] if j in ids else None for j, r in enumerate(rows)])
                for ids in (
                    rng.sample(range(len(rows)), out["retrieved"][0])
                    for _ in range(1000)
                )
            )
        ),
    )
)
print(out)
Path("pilot.json").write_text(
    json.dumps(
        dict(
            columns=["answered", "correct including refusals", "false answers"],
            metrics=out,
            rows=rows,
        ),
        indent=2,
    )
)
