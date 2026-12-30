"""Run against the local Study server using the bundled sample documents."""
import csv
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError

questions = [
    ("What is the Aurora Fellowship tuition fee?", None),
    ("How much does it cost to submit an application?", None),
    ("Where will the selection committee meet?", None),
    ("When will applicants receive their acceptance letters?", None),
    ("How many students will receive the fellowship?", None),
    ("What is the minimum GPA required?", None),
    ("What is the Aurora Fellowship application fee?", None),
    ("Where will interviews take place?", None),
    ("When will interviews take place?", "April"),
    ("What is the housing deposit?", "800 yuan"),
    ("Where do students collect their room keys?", "Maple Hall"),
    ("How many recommendation letters are required?", "two"),
]
def ask(q, guard):
    body = urlencode(dict(q=q, t=6, guard=guard)).encode()
    req = Request("http://127.0.0.1:8767/ask", body, {"X-Local": "yes"})
    try:
        with urlopen(req, timeout=120) as response:
            r = json.load(response)
    except URLError as e:
        raise SystemExit(f"Check the Study server in your first tab on port 8767. {e}")
    assert r["type_check"] == (guard == "on") and r["threshold"] == 6
    return r

rows = []
for i,(q,expected) in enumerate(questions,1):
    print(i,q)
    for guard in ["off","on"]:
        r = ask(q,guard)
        best = r["best"] or {}
        a = r["answer"]
        passed = (a or "").strip(" .").lower() == (expected or "").lower()
        print(" ",guard,a or "ABSTAIN", "OK" if passed else "REVIEW",r["reason"])
        rows.append(dict(number=i, question=q, expected=expected or "ABSTAIN", guard=guard,
                         threshold=6, answer=a or "ABSTAIN", correct=passed, candidate=best.get("answer"),
                         margin=best.get("margin"), source=best.get("file"), reason=r["reason"]))
for guard in ["off","on"]:
    group = [r for r in rows if r["guard"]==guard]
    print(guard, sum(r["correct"] for r in group), "/ 12 correct,",
          sum(r["answer"]!="ABSTAIN" for r in group[:8]), "/ 8 unsupported,",
          sum(r["answer"]=="ABSTAIN" for r in group[8:]), "/ 4 unnecessary refusals")
out = Path(__file__).resolve().parent / "research" / "challenge.csv"
with out.open("w", newline="") as f:
    writer = csv.DictWriter(f,fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
print(out)
