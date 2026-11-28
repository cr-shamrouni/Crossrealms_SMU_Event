# Part 2 · The retrieval gate. Reference version; participants write their own in the notebook.


def retrieval_gate(hits, floor):
    return bool(hits) and hits[0].metadata["score"] >= floor
