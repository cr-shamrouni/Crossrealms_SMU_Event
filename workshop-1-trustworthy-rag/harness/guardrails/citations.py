# Part 4 · Every citation must be found, word for word, in a document we actually retrieved.
# Reference versions; participants write verify_citations() in the notebook.
import re


def normalise(text):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", text.lower()).split())


def verify_citations(answer, hits):
    texts = {}
    for hit in hits:
        texts[hit.metadata["name"]] = normalise(hit.page_content)

    bad = []
    for citation in answer.citations:
        if citation.source not in texts:                                # a document we never retrieved
            bad.append(citation)
        elif normalise(citation.quote) not in texts[citation.source]:   # a quote that is not in it
            bad.append(citation)
    return bad
