"""Rebuild public replay labels from the same SQuAD dev-v2.0.json used by audit15."""
import json
import sys
from pathlib import Path

root = Path("research/expanded")
ids = {r["id"] for r in map(json.loads, (root/"mini.jsonl").read_text().splitlines())
       if r["split"] == "test"}
labels = {}
for article in json.loads(Path(sys.argv[1]).read_text())["data"]:
    for paragraph in article["paragraphs"]:
        for q in paragraph["qas"]:
            if q["id"] in ids:
                labels[q["id"]] = [q["question"], list(dict.fromkeys(a["text"] for a in q["answers"]))]
assert len(labels) == len(ids) == 2000
(root/"questions.json").write_text(json.dumps(labels, sort_keys=True, indent=1)+"\n")
