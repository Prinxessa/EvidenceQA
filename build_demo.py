"""Package saved predictions for the static site."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent

def write(name, page):
    path = root / "docs" / name
    if "--check" in sys.argv:
        if path.read_text() != page:
            raise SystemExit(f"Run python build_demo.py to update {name}")
    else:
        path.write_text(page)

rows = json.loads((root/"research/trials.json").read_text())[:3]
assert [r["condition"] for r in rows] == ["Sufficient", "Incomplete", "Missing"]
assert rows[0]["best"]["margin"] > 6 >= rows[1]["best"]["margin"]
assert rows[1]["best"]["answer"] == "April" and not rows[2]["best"]
examples = [{k:r[k] for k in ("text","best")} for r in rows]
write("index.html", (root/"landing.template").read_text().replace(
    "__EXAMPLES__", json.dumps(examples).replace("<",r"\u003c")))
for source, dest in [("EvidenceLab.html", "lab.html"), ("Comparison.html", "comparison.html")]:
    text = (root / source).read_text()
    write(dest, text.replace('href="docs/', 'href="').replace('src="docs/', 'src="'))
