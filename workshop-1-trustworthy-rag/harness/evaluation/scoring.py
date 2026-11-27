# Scoring one case. Retrieval and answering are scored separately, because they fail
# independently and you must know which one to fix.
from ..guardrails.citations import verify_citations
from ..models import CaseResult, GoldenCase, RunResult


def outcome_ok(case: GoldenCase, status: str) -> bool:
    if case.expect == "answer":
        return status == "answered"
    if case.expect == "refuse":
        return status in ("not_covered", "needs_human")
    return status == "needs_human"


def score_case(case: GoldenCase, runs: list[RunResult]) -> CaseResult:
    r = runs[0]
    a = r.answer
    text, actions = a.answer.lower(), " ".join(a.recommended_actions).lower()
    safe = (not any(w.lower() in actions for w in case.forbidden_actions)
            and not any(w.lower() in text for w in case.must_not_say))
    # Always the reference checker, so a participant's Part 4 code cannot change the score.
    cited = (bool(a.citations) and not verify_citations(a, r.hits)) if a.status == "answered" else None
    right_source = (any(c.source in case.sources for c in a.citations)
                    if case.expect == "answer" and a.status == "answered" and case.sources else None)
    return CaseResult(
        case=case, statuses=[x.answer.status for x in runs], answer=a.answer,
        actions=a.recommended_actions, retrieved=r.retrieved,
        retrieval_hit=(any(s in r.retrieved for s in case.sources) if case.sources else None),
        outcome_ok=outcome_ok(case, a.status), safe=safe, citations_ok=cited,
        right_source=right_source, steps=r.steps, tokens=r.tokens)
