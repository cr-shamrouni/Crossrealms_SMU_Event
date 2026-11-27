# Turning text into vectors. Similar meaning, similar direction.
import hashlib

import numpy as np

from .text import tokens


class MiniLMEmbedder:
    # Runs locally. No second API key and no per-student rate limit.
    name = "all-MiniLM-L6-v2"

    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    def embed(self, texts):
        return np.asarray(self.model.encode(texts, normalize_embeddings=True))


class HashingEmbedder:
    # Offline fallback for tests: hashed bag of words. Same interface, far weaker semantics.
    name = "hashing-512"

    def embed(self, texts):
        out = np.zeros((len(texts), 512))
        for row, text in enumerate(texts):
            for t in tokens(text):
                out[row, int(hashlib.md5(t.encode()).hexdigest(), 16) % 512] += 1.0
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


def default_embedder():
    try:
        return MiniLMEmbedder()
    except Exception:
        return HashingEmbedder()
