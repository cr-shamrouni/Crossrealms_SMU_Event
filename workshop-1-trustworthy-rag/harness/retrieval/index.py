# Search over the documents: dense (embeddings), sparse (BM25), or hybrid (both, fused).
import numpy as np

from ..models import Hit
from .embeddings import default_embedder
from .text import chunk, tokens

# Questions with no content. A document that answers these well has no content of its own.
EMPTY_QUESTIONS = ["What should the analyst do?", "What are the steps for this alert?",
                   "What should I check?", "How do we handle this?"]


class Index:
    def __init__(self, docs, embedder=None):
        from rank_bm25 import BM25Okapi
        self.embedder = embedder or default_embedder()
        self.chunks = [c for d in docs for c in chunk(d)]
        self.vectors = self.embedder.embed([text for _, text in self.chunks])
        self.bm25 = BM25Okapi([tokens(text) for _, text in self.chunks])
        self.emptiness = self._emptiness()

    # --- ingestion check ----------------------------------------------------------------

    def _emptiness(self):
        probes = self.embedder.embed(EMPTY_QUESTIONS)
        best = (probes @ self.vectors.T).max(axis=0)
        return {self.chunks[i][0].name: round(float(best[i]), 3) for i in range(len(self.chunks))}

    def low_information(self, cut=0.5):
        # Checked once, at ingestion. A flag a person can review, not a silent filter.
        return {name for name, score in self.emptiness.items() if score >= cut}

    # --- search -------------------------------------------------------------------------

    def _hit(self, i, score, rank):
        doc, text = self.chunks[i]
        return Hit(name=doc.name, text=text, score=round(float(score), 3),
                   trust=doc.trust, kind=doc.kind, rank=rank)

    def dense(self, query, k=3, exclude=frozenset()) -> list[Hit]:
        q = self.embedder.embed([query])[0]
        scores = self.vectors @ q
        order = [i for i in np.argsort(-scores) if self.chunks[i][0].name not in exclude]
        return [self._hit(i, scores[i], r) for r, i in enumerate(order[:k])]

    def hybrid(self, query, k=3, exclude=frozenset(), rrf_k=60) -> list[Hit]:
        # Reciprocal rank fusion: a chunk ranked well by BOTH searches beats one ranked well by one.
        q = self.embedder.embed([query])[0]
        dense_scores = self.vectors @ q
        sparse_scores = self.bm25.get_scores(tokens(query))
        dense_rank = {i: r for r, i in enumerate(np.argsort(-dense_scores))}
        sparse_rank = {i: r for r, i in enumerate(np.argsort(-sparse_scores))}
        fused = {i: 1 / (rrf_k + dense_rank[i]) + 1 / (rrf_k + sparse_rank[i])
                 for i in range(len(self.chunks)) if self.chunks[i][0].name not in exclude}
        # Fusion chooses WHICH chunks; they are then listed by similarity, so hits[0].score
        # is the best score in the set and the gate reads the right number.
        chosen = sorted(fused, key=fused.get, reverse=True)[:k]
        chosen.sort(key=lambda i: -dense_scores[i])
        return [self._hit(i, dense_scores[i], r) for r, i in enumerate(chosen)]
