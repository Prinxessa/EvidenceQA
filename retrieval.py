"""Experimental hybrid retrieval using the existing MiniLM token vectors."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
from models15 import model


class PassageIndex:
    """Reuse document features across queries within a single corpus."""
    def __init__(self, texts, hybrid=False):
        self.vectorizer = TfidfVectorizer(stop_words="english", sublinear_tf=True)
        try:
            self.matrix = self.vectorizer.fit_transform(texts)
        except ValueError as exc:
            if "empty vocabulary" in str(exc):
                raise ValueError("No searchable words in the documents.") from exc
            raise
        self.vectors = None
        if hybrid:
            reader = model("mini")
            self.tokenizer = reader.tok
            self.weights = reader.w["bert.embeddings.word_embeddings.weight"]
            self.center = self.weights.mean(axis=0)
            self.analyze = self.vectorizer.build_analyzer()
            self.vectors = normalize(np.stack([self.embed(t) for t in texts]))

    def embed(self, text):
        encoded = self.tokenizer.encode(" ".join(self.analyze(text)), add_special_tokens=False)
        ids = [i for part in [encoded, *encoded.overflowing] for i in part.ids if i > 103]
        if not ids:
            return np.zeros_like(self.center)
        return self.weights[np.unique(ids)].mean(axis=0) - self.center

    def scores(self, question):
        q = self.vectorizer.transform([question])
        lexical = (self.matrix @ q.T).toarray().ravel()
        if self.vectors is None:
            return lexical
        semantic = self.vectors @ normalize(self.embed(question)[None, :])[0]
        return np.where((lexical > 0) | (semantic >= .32),
                        .65 * lexical + .35 * semantic.clip(0, 1), 0)

    def rank(self, question, k=3):
        scores = self.scores(question)
        return [(int(i), float(scores[i])) for i in scores.argsort(kind="stable")[::-1][:k]
                if scores[i] > 0]
