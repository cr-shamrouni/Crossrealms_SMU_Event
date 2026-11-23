"""Retrieval: the knowledge base, how it is searched, and when search results are good enough to use.

corpus.py      load documents from data/corpus/
text.py        words and chunks
embeddings.py  text to vectors (MiniLM, or a hashing fallback for tests)
index.py       dense, keyword (BM25), and hybrid search; the empty-question ingestion check
gate.py        Part 2: below the floor, the model is not asked
"""
