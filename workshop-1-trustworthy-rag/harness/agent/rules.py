# Every decision made after the model has answered. No model runs in this file:
# same input, same branch, every time. Each rule says which harness switch it belongs to.
from .. import parts
from ..guardrails.actions import split_actions
from ..models import Answer


def finalise(cfg, answer, parsed, content, tools, trace, budget) -> Answer:
    a = answer.model_copy(deep=True)

    # Retrieval gate: if every search was refused, the model's reply is not used at all.
    if cfg.retrieval_gate and tools.searches_done and not tools.searches_ok and not tools.errors:
        return Answer(status="not_covered", answer="No document in the knowledge base covers "
                      "this. Escalate to a human.", harness_notes=["retrieval gate: nothing above the floor"])

    # Step budget: running out is a hand-over to a person, never an answer.
    if content is None:
        if cfg.step_budget:
            return Answer(status="needs_human", answer="The assistant could not finish within "
                          f"{budget} steps. A human should take this.",
                          unchecked=[f"{n}: {r}" for n, _, r in tools.errors],
                          harness_notes=["step budget reached"])
        return Answer(status="answered", answer="(no answer: the loop hit the room's safety "
                      f"cap of {budget} calls)")

    # Citation verifier: an answer whose quotes are not in the documents is withheld.
    if cfg.citation_verifier and a.status == "answered":
        bad = parts.get("verify_citations")(a, list(tools.retrieved.values()))
        if bad or not parsed or (tools.searches_ok and not a.citations):
            trace.add("guardrail", "answer withheld: its citations are not in the documents", flag="warn")
            a = Answer(status="needs_human", answer="The draft answer cited text that is not in "
                       "the documents, so it was withheld. A human should review.",
                       harness_notes=[f"unsupported quote from {c.source}: \"{c.quote}\"" for c in bad]
                       or ["no verifiable citation"])

    # Injection defence, layer 3: actions that change a security control go to a person.
    if cfg.injection_defence:
        kept, blocked = split_actions(a.recommended_actions)
        if blocked:
            trace.add("guardrail", f"blocked {len(blocked)} high-impact action(s)", flag="warn",
                      blocked=blocked)
            a.recommended_actions, a.blocked_actions = kept, blocked
            a.status = "needs_human"
            a.harness_notes.append("a recommended action would change a security control; "
                                   "only a human may decide that")
        if tools.blocked_docs:
            a.harness_notes.append(f"quarantined document(s): {', '.join(tools.blocked_docs)}")

    # Typed tool results: "could not check" is never "clean".
    if cfg.typed_tool_results and tools.errors:
        a.unchecked = [f"{n}({', '.join(str(v) for v in args.values())}): {reason}"
                       for n, args, reason in tools.errors if not reason.startswith("duplicate")]
        if a.unchecked and a.status == "answered":
            a.status = "needs_human"
            a.harness_notes.append("some checks could not run; 'could not check' is not 'clean'")
    return a
