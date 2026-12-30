from io import BytesIO
from pathlib import Path

from app import app

client = app.test_client()


def ask(question, files):
    r = client.post(
        "/ask",
        headers={"X-Local": "yes"},
        data={
            "docs": [(BytesIO(Path("samples", f).read_bytes()), f) for f in files],
            "q": question,
            "t": "0",
        },
    )
    assert r.status_code == 200, r.data
    print(r.json["answer"], flush=True)
    return r.json


assert client.get("/").status_code == 200
r = ask("What is the housing deposit?", ["check.pdf", "Admissions.txt"])
assert r["answer"] == "950 yuan" and r["best"]["page"] == 2
assert ask("How much is the monthly housing rent?", [])["answer"] is None
assert ask("What is the housing deposit?", ["Housing.txt"])["answer"] == "800 yuan"
print("Passed")

assert client.post("/ask").status_code == 403
for name, raw in [("notes.txt", b"  "), ("notes.csv", b"unsupported")]:
    response = client.post(
        "/ask",
        headers={"X-Local": "yes"},
        data={"q": "What?", "t": "0", "docs": (BytesIO(raw), name)},
    )
    assert response.status_code == 400
assert ask("zxyunknown", [])["best"] is None
from engine import extract

windows = extract("length.txt", " ".join(map(str, range(321))).encode())
assert len(windows) == 3
assert windows[0]["text"].split()[-40:] == windows[1]["text"].split()[:40]
print("Upload, overlap and zero-match checks passed")
