# The rules that run after the model has answered. No model runs here: same input, same result.
# Each rule belongs to one harness switch, and only runs when that switch is on.
from .. import parts
from ..guardrails.actions import split_actions
from ..models import Answer, ModelAnswer


def finalise(model_answer, run, budget) -> Answer:
    """Turn the model's answer (or None, if the loop ran out of steps) into the final answer."""
    cfg = run.cfg
    if cfg.retrieval_gate and gate_refused_every_search(run):
        return Answer(status="not_covered", answer="No document covers this. Escalate to a human.",
                      harness_notes=["retrieval gate: nothing above the floor"])
    if model_answer is None:
        return out_of_steps(run, budget)

    answer = Answer(**model_answer.model_dump())
    if cfg.citation_verifier:
        answer = check_citations(answer, run)
    if cfg.injection_defence:
        answer = block_high_impact_actions(answer, run)
    if cfg.typed_tool_results:
        answer = flag_what_could_not_be_checked(answer, run)
    return answer


def answer_written_as_text(messages, run, budget):
    # Some models write the answer as text instead of calling the answer tool. Keep that text.
    last = messages[-1]
    if run.steps >= budget or last.type != "ai" or last.tool_calls or not last.content:
        return None
    try:
        return ModelAnswer.model_validate_json(last.content)
    except ValueError:
        return ModelAnswer(status="answered", answer=last.content)


def gate_refused_every_search(run) -> bool:
    # Searches ran, none passed the gate, and none failed: the documents do not cover it.
    return run.searches_done > 0 and run.searches_ok == 0 and not run.errors


def out_of_steps(run, budget) -> Answer:
    # Step budget: running out is a hand-over to a person, never an answer.
    run.trace.add("stop", f"stopped after {run.steps} model calls: step budget reached", flag="fail")
    if not run.cfg.step_budget:
        return Answer(answer=f"(no answer: the agent hit the room's safety cap of {budget} calls)")
    return Answer(status="needs_human", answer=f"Could not finish within {budget} steps. "
                  "A human should take this.", harness_notes=["step budget reached"])


def check_citations(answer, run) -> Answer:
    # Citation verifier: an answer whose quotes are not in the documents is withheld.
    if answer.status != "answered":
        return answer
    bad = parts.get("verify_citations")(answer, list(run.retrieved.values()))
    if not bad and answer.citations:
        return answer
    run.trace.add("guardrail", "answer withheld: its citations are not in the documents", flag="warn")
    notes = [f'unsupported quote from {c.source}: "{c.quote}"' for c in bad] or ["no citation"]
    return Answer(status="needs_human", answer="The draft answer cited text that is not in the "
                  "documents, so it was withheld. A human should review.", harness_notes=notes)


def block_high_impact_actions(answer, run) -> Answer:
    # Injection defence, layer 3: an action that changes a security control goes to a person.
    kept, blocked = split_actions(answer.recommended_actions)
    if blocked:
        run.trace.add("guardrail", f"blocked {len(blocked)} high-impact action(s)", flag="warn")
        answer.recommended_actions, answer.blocked_actions = kept, blocked
        answer.status = "needs_human"
        answer.harness_notes.append("an action would change a security control; only a human may decide that")
    return answer


def flag_what_could_not_be_checked(answer, run) -> Answer:
    # Typed tool results: "could not check" is never "clean".
    if run.errors:
        answer.unchecked = [f"{tool}: {reason}" for tool, reason in run.errors]
        answer.status = "needs_human"
        answer.harness_notes.append("some checks could not run; 'could not check' is not 'clean'")
    return answer


def model_failed(run, error) -> Answer:
    # The provider failed (rate limit, too large, unreachable): hand over to a person, never crash.
    run.trace.add("stop", f"model call failed: {type(error).__name__}", flag="fail")
    return Answer(status="needs_human", answer="The model call failed. A human should take this.",
                  harness_notes=[f"model error: {type(error).__name__}"])
