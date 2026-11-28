# Search over the documents, built from LangChain parts: a text splitter, embeddings, an in-memory
# vector store (meaning), BM25 (keywords), and an ensemble retriever that combines the two.
# The harness adds two things: a similarity score on every hit, and a check at ingestion.
from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .keyword import KeywordRetriever

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"   # runs locally: no second key, no rate limit

# Questions with no content. A document that matches these well has no content of its own.
EMPTY_QUESTIONS = ["What should the analyst do?", "What are the steps for this alert?",
                   "What should I check?", "How do we handle this?"]


class Index:
    def __init__(self, docs):
        embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL,
                                           encode_kwargs={"normalize_embeddings": True})
        splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=80)
        self.chunks = splitter.split_documents(docs)

        self.store = InMemoryVectorStore(embeddings)
        self.store.add_documents(self.chunks)
        keyword = KeywordRetriever(docs=self.chunks, k=len(self.chunks))
        meaning = self.store.as_retriever(search_kwargs={"k": len(self.chunks)})
        self.hybrid_retriever = EnsembleRetriever(retrievers=[keyword, meaning], weights=[0.5, 0.5])

        self.emptiness = self.measure_emptiness()

    # --- the ingestion check ----------------------------------------------------------------

    def measure_emptiness(self):
        # For every document: how closely it matches a question that has no content.
        emptiness = {}
        for question in EMPTY_QUESTIONS:
            for doc, score in self.store.similarity_search_with_score(question, k=len(self.chunks)):
                name = doc.metadata["name"]
                emptiness[name] = max(emptiness.get(name, 0.0), round(score, 3))
        return emptiness

    def low_information(self, cut=0.5):
        # Documents that match empty questions too well: boilerplate that resembles everything.
        return {name for name, score in self.emptiness.items() if score >= cut}

    # --- search -------------------------------------------------------------------------------

    def scored(self, query):
        """Every chunk, best first, with its similarity to the query: the number the gate reads."""
        hits = []
        for doc, score in self.store.similarity_search_with_score(query, k=len(self.chunks)):
            hits.append(Document(page_content=doc.page_content,
                                 metadata={**doc.metadata, "score": round(score, 3)}))
        return hits

    def dense(self, query, k=3):
        # Meaning only.
        return self.scored(query)[:k]

    def hybrid(self, query, k=3, exclude=()):
        # Keywords and meaning together choose WHICH chunks. Each keeps its similarity score, and
        # they are listed best first, so hits[0] carries the number the gate reads.
        score_of = {hit.page_content: hit.metadata["score"] for hit in self.scored(query)}
        hits = []
        for doc in self.hybrid_retriever.invoke(query):
            if doc.metadata["name"] in exclude:
                continue
            hits.append(Document(page_content=doc.page_content,
                                 metadata={**doc.metadata, "score": score_of[doc.page_content]}))
            if len(hits) == k:
                break
        return sorted(hits, key=lambda hit: hit.metadata["score"], reverse=True)
