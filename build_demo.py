"""Package only the two self-contained study pages for static hosting."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
for source, dest in [("EvidenceLab.html", "lab.html"), ("Comparison.html", "comparison.html")]:
    text = (root / source).read_text()
    page = text.replace("</style>", '</style><nav style="margin-bottom:24px"><a style="color:inherit" href="index.html">← EvidenceQA demos</a></nav>', 1)
    path = root / "docs" / dest
    if "--check" in sys.argv:
        if path.read_text() != page:
            raise SystemExit(f"Run python build_demo.py to update {dest}")
    else:
        path.write_text(page)
