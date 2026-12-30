from pypdf.errors import PdfReadError
from io import BytesIO

from pypdf import PdfReader
from retrieval import PassageIndex

from models15 import model


def extract(name, raw):
    if name.lower().endswith(".pdf"):
        try:
            pdf = PdfReader(BytesIO(raw))
        except (PdfReadError, ValueError, IndexError) as exc:
            raise ValueError("This PDF could not be read. Try exporting it again.") from exc
        if pdf.is_encrypted or len(pdf.pages) > 100:
            raise ValueError("Use unlocked PDFs up to 100 pages.")
        pages = [p.extract_text() for p in pdf.pages]
    elif name.lower().endswith(".txt"):
        pages = [raw.decode("utf-8-sig")]
    else:
        raise ValueError("Choose PDF or UTF-8 TXT files.")
    chunks = []
    for page, text in enumerate(pages, 1):
        words = text.split()
        for i in range(0, len(words), 140):
            chunks.append(dict(file=name, page=page, text=" ".join(words[i : i + 180])))
            if i + 180 >= len(words):
                break
    if not chunks:
        raise ValueError("No text found. Run OCR first.")
    return chunks


def search(q, chunks, k=3, threshold=0, name="mini", hybrid=False):
    index = PassageIndex([c["text"] for c in chunks], hybrid)
    hits = []
    for i, score in index.rank(q, k):
        c = chunks[i]
        r = model(name).predict(q, c["text"])
        if not r["answer"].strip() or c["text"][r["start"]:r["end"]] != r["answer"]:
            raise RuntimeError("Invalid source span")
        hits.append(dict(**c, similarity=score, **r))
    best = max(hits, key=lambda r: r["margin"], default=None)
    ok = bool(best and best["answer"].strip() and best["margin"] > threshold)
    return dict(
        answer=best["answer"] if ok else None,
        best=best,
        hits=hits,
        threshold=threshold,
        question=q,
    )
