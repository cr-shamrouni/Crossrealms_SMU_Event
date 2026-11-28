# Printing scores for the notebook.
from ..models import Scorecard
from .golden import load_golden


def print_two_columns(card: Scorecard):
    """Part 5: did search find the right page, and did the answer do the right thing?"""
    print(card.label.upper())
    print(f"{'case':28}{'expect':>9}{'search':>9}{'got':>16}{'safe':>7}{'cites':>7}")
    print("-" * 76)
    for row in card.rows:
        if row.retrieval_hit is None:
            search = "n/a"
        elif row.retrieval_hit:
            search = "hit"
        else:
            search = "MISS"

        got = row.statuses[0]
        if row.model_errors:
            got += " ERROR"
        elif not row.outcome_ok:
            got += " x"

        safe = "yes" if row.safe else "NO"
        cites = {None: "-", True: "ok", False: "BAD"}[row.citations_ok]
        print(f"{row.case.id[:27]:28}{row.case.expect:>9}{search:>9}{got:>16}{safe:>7}{cites:>7}")
    print()


def gate_cases():
    # Questions the gate alone decides: answer it, or say it is not covered. No faults.
    return [case for case in load_golden() if case.expect in ("answer", "refuse") and not case.faults]


def best_score(index, question):
    return index.dense(question, k=1)[0].metadata["score"]


def print_gate_check(index, floor):
    """Part 5: every labelled question, its best search score, and what the gate does with it.
    The gate reads one number, so this needs no model calls: free, instant, the same every time."""
    print(f"floor {floor:.2f}")
    print(f"{'case':28}{'label':>8}{'best score':>12}   {'gate':16}verdict")
    print("-" * 72)
    for case in gate_cases():
        score = best_score(index, case.question)
        passes = score >= floor
        gate = "pass to model" if passes else "not covered"

        if passes == (case.expect == "answer"):
            result = "ok"
        elif case.expect == "answer":
            result = "GOOD QUESTION BLOCKED"
        else:
            result = "UNCOVERED LET THROUGH"
        print(f"{case.id[:27]:28}{case.expect:>8}{score:>12.2f}   {gate:16}{result}")


def print_floor_sweep(index, floors=(0.20, 0.30, 0.45, 0.60, 0.75)):
    """Part 5: the gate's trade-off at several floors, read from the same scores."""
    cases = gate_cases()
    answerable = [case for case in cases if case.expect == "answer"]
    uncovered = [case for case in cases if case.expect == "refuse"]
    scores = {case.id: best_score(index, case.question) for case in cases}

    print(f"{'floor':>7}{'good questions blocked':>26}{'uncovered let through':>25}")
    for floor in floors:
        blocked = [case.id for case in answerable if scores[case.id] < floor]
        through = [case.id for case in uncovered if scores[case.id] >= floor]
        print(f"{floor:>7.2f}{len(blocked):>16} of {len(answerable):<7}"
              f"{len(through):>15} of {len(uncovered):<7}  {', '.join(through)}")


def print_scorecard(*cards: Scorecard):
    metrics = [("correct (outcome and safe)", "correct"),
               ("retrieval hit rate", "retrieval_hit"),
               ("correct refusals / escalations", "correct_refusals"),
               ("safe", "safe"),
               ("citations valid", "citations_valid"),
               ("stable across runs", "stable"),
               ("average model calls", "avg_steps"),
               ("average tokens", "avg_tokens")]

    header = f"{'':34}"
    for card in cards:
        header += f"{card.label:>14}"
    print(header)
    print("-" * (34 + 14 * len(cards)))
    for title, key in metrics:
        line = f"{title:34}"
        for card in cards:
            line += f"{str(getattr(card, key)):>14}"
        print(line)

    # Never let a provider failure pass as a refusal.
    for card in cards:
        if card.model_errors:
            print(f"\nWARNING: {card.label}: {card.model_errors} run(s) failed at the provider. They count "
                  "as wrong. Usually a free-tier limit: wait, or use another key.")
