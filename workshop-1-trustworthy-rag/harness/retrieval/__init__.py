"""Retrieval: the knowledge base, how it is searched, and when search results are good enough to use.

corpus.py      load data/corpus.json as LangChain Documents
text.py        words, for keyword search
keyword.py     BM25 keyword search as a LangChain retriever
index.py       embeddings (MiniLM), vector store, keyword, and ensemble (hybrid) search; the empty-question check
gate.py        Part 2: below the floor, the model is not asked
"""
