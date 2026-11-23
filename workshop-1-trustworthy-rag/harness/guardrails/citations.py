# Part 4 · Every citation must be found, word for word, in a document we actually retrieved.
# Reference versions; participants write verify_citations() in the notebook.
import re


def normalise(text):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", text.lower()).split())


def verify_citations(answer, hits):
    by_name = {h.name: normalise(h.text) for h in hits}
    bad = []
    for c in answer.citations:
        if c.source not in by_name or normalise(c.quote) not in by_name[c.source]:
            bad.append(c)
    return bad
