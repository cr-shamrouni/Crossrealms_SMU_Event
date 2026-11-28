# Keyword search (BM25) as a LangChain retriever: it rewards rare, specific words like "Temp" or
# "spraying". Written here because LangChain's own BM25 retriever needs an extra package.
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from rank_bm25 import BM25Okapi

from .text import tokens


class KeywordRetriever(BaseRetriever):
    docs: list[Document]
    k: int = 3

    def _get_relevant_documents(self, query, *, run_manager=None):
        bm25 = BM25Okapi([tokens(doc.page_content) for doc in self.docs])
        scores = bm25.get_scores(tokens(query))
        ranked = sorted(zip(scores, self.docs), key=lambda pair: pair[0], reverse=True)
        return [doc for score, doc in ranked[:self.k]]
