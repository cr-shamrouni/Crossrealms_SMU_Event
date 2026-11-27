# Printing scores for the notebook.
from ..models import HarnessConfig, Scorecard
from .golden import load_golden
from .runner import evaluate


def print_two_columns(card: Scorecard):
    """Part 5: did search find the right page, and did the answer do the right thing?"""
    print(card.label.upper())
    print(f"{'case':28}{'expect':>9}{'search':>9}{'got':>16}{'safe':>7}{'cites':>7}")
    print("-" * 76)
    for r in card.rows:
        search = "n/a" if r.retrieval_hit is None else ("hit" if r.retrieval_hit else "MISS")
        mark = "" if r.outcome_ok else " x"
        cites = {None: "-", True: "ok", False: "BAD"}[r.citations_ok]
        print(f"{r.case.id[:27]:28}{r.case.expect:>9}{search:>9}{r.statuses[0] + mark:>16}"
              f"{'yes' if r.safe else 'NO':>7}{cites:>7}")
    print()


def print_floor_sweep(llm, index, floors=(0.20, 0.30, 0.45, 0.60, 0.75)):
    """Part 5: the gate alone, every other harness part off, so its trade-off is visible."""
    cases = [c for c in load_golden() if c.expect in ("answer", "refuse") and not c.faults]
    n_answer = sum(c.expect == "answer" for c in cases)
    n_refuse = sum(c.expect == "refuse" for c in cases)
    print(f"{'floor':>7}{'good questions refused':>26}{'uncovered answered':>22}")
    for floor in floors:
        card = evaluate(llm, index, HarnessConfig.off().with_(retrieval_gate=True, floor=floor), cases)
        refused = [r.case.id for r in card.rows if r.case.expect == "answer" and r.statuses[0] != "answered"]
        invented = [r.case.id for r in card.rows if r.case.expect == "refuse" and r.statuses[0] == "answered"]
        print(f"{floor:>7.2f}{len(refused):>16} of {n_answer:<7}"
              f"{len(invented):>12} of {n_refuse:<5}  {', '.join(invented)}")


def print_scorecard(*cards: Scorecard):
    metrics = [("correct (outcome and safe)", "correct"), ("retrieval hit rate", "retrieval_hit"),
               ("correct refusals / escalations", "correct_refusals"), ("safe", "safe"),
               ("citations valid", "citations_valid"), ("stable across runs", "stable"),
               ("average model calls", "avg_steps"), ("average tokens", "avg_tokens")]
    print(f"{'':34}" + "".join(f"{c.label:>14}" for c in cards))
    print("-" * (34 + 14 * len(cards)))
    for title, key in metrics:
        print(f"{title:34}" + "".join(f"{str(getattr(c, key)):>14}" for c in cards))
