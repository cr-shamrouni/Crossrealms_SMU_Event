# Keeping the context window within budget, deliberately, before the provider rejects it.
from ..llm.base import estimate_tokens

ELIDED = "[elided to stay within the context budget]"


def context_breakdown(messages, tools=None) -> dict[str, int]:
    """Tokens per kind of content: what the app's context bar shows."""
    parts = {role: sum(estimate_tokens(m.get("content") or "") for m in messages if m["role"] == role)
             for role in ("system", "user", "assistant", "tool")}
    parts["tool definitions"] = estimate_tokens(tools) if tools else 0
    return parts


def compact(messages, budget, trace):
    # Oldest tool results go first. The system prompt and the question are never dropped.
    total = sum(estimate_tokens(m.get("content") or "") for m in messages)
    for m in messages:
        if total <= budget:
            return
        if m["role"] == "tool" and m["content"] != ELIDED:
            saved = estimate_tokens(m["content"])
            m["content"] = ELIDED
            total -= saved
            trace.add("guardrail", f"context budget: elided an old tool result ({saved} tokens)", flag="warn")
