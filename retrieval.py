"""Experimental hybrid retrieval using the existing MiniLM token vectors."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
from models15 import model


def hybrid_scores(texts, question, lexical):
    reader = model("mini")
    weights = reader.w["bert.embeddings.word_embeddings.weight"]
    # Center the vocabulary to reduce the effect of shared vector directions.
    center = weights.mean(axis=0)
    analyze = TfidfVectorizer(stop_words="english").build_analyzer()

    def embed(text):
        text = " ".join(analyze(text))
        encoded = reader.tok.encode(text, add_special_tokens=False)
        ids = [i for part in [encoded, *encoded.overflowing] for i in part.ids
               if i > 103]
        if not ids:
            return np.zeros_like(center)
        return weights[np.unique(ids)].mean(axis=0) - center

    vectors = normalize(np.stack([embed(t) for t in [question, *texts]]))
    semantic = vectors[1:] @ vectors[0]
    # Avoid introducing weak matches on queries with no shared terms.
    return np.where((lexical > 0) | (semantic >= .32),
                    .65 * lexical + .35 * semantic.clip(0, 1), 0)
