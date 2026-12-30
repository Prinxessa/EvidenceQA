from pypdf.errors import PdfReadError
from io import BytesIO

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer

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
    v = TfidfVectorizer(stop_words="english", sublinear_tf=True)
    if not any(v.build_analyzer()(c["text"]) for c in chunks):
        raise ValueError("No searchable words in the documents.")
    x = v.fit_transform([c["text"] for c in chunks])
    scores = (x @ v.transform([q]).T).toarray().ravel()
    if hybrid:
        from retrieval import hybrid_scores
        scores = hybrid_scores([c["text"] for c in chunks], q, scores)
    hits = []
    for i in scores.argsort(kind="stable")[::-1][:k]:
        if scores[i] <= 0:
            break
        c = chunks[i]
        r = model(name).predict(q, c["text"])
        if not r["answer"].strip() or c["text"][r["start"]:r["end"]] != r["answer"]:
            raise RuntimeError("Invalid source span")
        hits.append(dict(**c, similarity=float(scores[i]), **r))
    best = max(hits, key=lambda r: r["margin"], default=None)
    ok = bool(best and best["answer"].strip() and best["margin"] > threshold)
    return dict(
        answer=best["answer"] if ok else None,
        best=best,
        hits=hits,
        threshold=threshold,
        question=q,
    )
