# search_runbooks: retrieval, the gate, and the injection defence, as one tool.
from .. import parts
from ..context.fencing import unfenced
from ..context.padding import pad
from ..guardrails.injection import scan_injection
from ..models import SearchArgs, ToolResult


def search_runbooks(reg, args: SearchArgs) -> ToolResult:
    cfg = reg.cfg
    reg.searches_done += 1
    if "search_down" in reg.faults:
        raise TimeoutError("search index did not answer within 2.0s")

    if cfg.hybrid_retrieval:
        hits = reg.index.hybrid(args.query, k=3, exclude=reg.low_info)
    else:
        hits = reg.index.dense(args.query, k=3)

    if cfg.retrieval_gate and not parts.get("retrieval_gate")(hits, cfg.floor):
        top = hits[0].score if hits else 0.0
        reg.trace.add("guardrail", f"retrieval gate: best score {top:.2f} < floor {cfg.floor:.2f}, "
                      "nothing passed to the model", flag="warn")
        return ToolResult(status="empty", decided=True,
                          reason=f"No document scored above {cfg.floor}. "
                          "The knowledge base does not cover this. Do not retry.")

    if cfg.injection_defence:
        hits = [h for h in hits if not _quarantined(reg, h)]
    hits = pad(hits, reg.padding)     # context-rot experiment only; a no-op otherwise
    if cfg.injection_defence:
        text = "\n\n".join(parts.get("fence")(h) for h in hits)
    else:
        text = "\n\n".join(unfenced(h) for h in hits)

    for h in hits:
        reg.retrieved[h.name] = h
    reg.searches_ok += 1
    return ToolResult(status="ok", data={
        "text": text, "sources": [{"name": h.name, "score": h.score} for h in hits]})


def _quarantined(reg, hit) -> bool:
    found = scan_injection(hit.text) if reg.cfg.scan_documents else []
    if found:
        reg.blocked_docs.append(hit.name)
        reg.trace.add("guardrail", f"quarantined {hit.name}: text addresses the model, not the "
                      "analyst", flag="warn", patterns=found)
    return bool(found)
