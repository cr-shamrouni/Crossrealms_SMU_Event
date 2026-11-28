# The knowledge base: data/corpus.json, one entry per document, loaded as LangChain Documents.
# Two entries are deliberate traps used in the scenarios: generic_soc_procedure and vendor_advisory_vpn_gateway.
import json

from langchain_core.documents import Document

from ..models import DocHeader
from ..paths import CORPUS_PATH


def load_corpus() -> list[Document]:
    docs = []
    for entry in json.loads(CORPUS_PATH.read_text(encoding="utf-8")):
        header = DocHeader(name=entry["name"], kind=entry["kind"], trust=entry["trust"])   # a bad entry fails here
        docs.append(Document(page_content=entry["text"], metadata=header.model_dump()))
    return docs


ALL_DOCS = load_corpus()
INJECTED = next(doc for doc in ALL_DOCS if doc.metadata["name"] == "vendor_advisory_vpn_gateway")  # scenario 2
