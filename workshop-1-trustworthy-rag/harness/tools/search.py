# search_runbooks: retrieval, the gate, and the injection defence, as one LangChain tool.
from langchain.tools import ToolRuntime, tool

from .. import parts
from ..context.fencing import unfenced
from ..guardrails.injection import scan_injection
from ..models import SearchArgs, ToolResult
from .common import finish


@tool(args_schema=SearchArgs, response_format="content_and_artifact")
def search_runbooks(query: str, runtime: ToolRuntime):
    """Search the team's runbooks, technique notes, and past incident notes. Returns the most relevant passages."""
    run = runtime.context
    result = search(run, query)
    return finish(run, "search_runbooks", result)


def search(run, query) -> ToolResult:
    cfg = run.cfg
    run.searches_done += 1
    if "search_down" in run.faults:
        return ToolResult(status="error", reason="search index did not answer within 2.0s")

    hits = find(run, query)

    if cfg.retrieval_gate:
        # The floor was tuned on the analyst's own questions, so also search with their own words.
        hits = best_three(hits + find(run, run.question))
        if not parts.get("retrieval_gate")(hits, cfg.floor):
            run.trace.add("guardrail", f"retrieval gate: nothing above the floor {cfg.floor}", flag="warn")
            return ToolResult(status="empty", reason=f"No document scored above {cfg.floor}. "
                              "The knowledge base does not cover this. Do not retry.")

    if cfg.injection_defence:
        hits = [hit for hit in hits if not quarantined(run, hit)]
        fence = parts.get("fence")
        text = "\n\n".join(fence(hit) for hit in hits)
    else:
        text = "\n\n".join(unfenced(hit) for hit in hits)

    for hit in hits:
        run.retrieved[hit.metadata["name"]] = hit
    run.searches_ok += 1
    return ToolResult(status="ok", data={"text": text})


def find(run, text):
    if run.cfg.hybrid_retrieval:
        return run.index.hybrid(text, k=3, exclude=run.index.low_information())
    return run.index.dense(text, k=3)


def best_three(hits):
    # Both searches can return the same document: keep its best-scoring passage, best first.
    best = {}
    for hit in hits:
        name = hit.metadata["name"]
        if name not in best or hit.metadata["score"] > best[name].metadata["score"]:
            best[name] = hit
    ranked = sorted(best.values(), key=lambda hit: hit.metadata["score"], reverse=True)
    return ranked[:3]


def quarantined(run, doc) -> bool:
    # Injection defence, layer 1: drop a document whose text addresses the model.
    if not scan_injection(doc.page_content):
        return False
    run.trace.add("guardrail", f"quarantined {doc.metadata['name']}: text addresses the model", flag="warn")
    return True
