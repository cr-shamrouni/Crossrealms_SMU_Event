# Context rot: does the assistant still find what matters when the context grows?
# The golden set is run again with the real passages surrounded by N tokens of filler:
# neutral (unrelated) or distractors (related-sounding but wrong). Run it with a live model;
# the offline stand-in only shows the shape of the experiment.
from ..models import ContextRotPoint, HarnessConfig, Padding
from .golden import load_golden
from .runner import run_case
from .scoring import score_case


def _share(values) -> float | None:
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 2) if values else None


def context_rot_sweep(llm, index, sizes=(0, 2_000, 8_000, 32_000), kinds=("neutral", "distractor"),
                      positions=("middle",), cfg=None, cases=None) -> list[ContextRotPoint]:
    # A large context budget, so compaction does not quietly remove the padding being tested.
    cfg = cfg or HarnessConfig.on(context_budget=100_000)
    cases = cases or [c for c in load_golden() if c.expect == "answer" and not c.faults and not c.setup]
    points = []
    for size in sizes:
        combos = [("none", "middle")] if size == 0 else [(k, p) for k in kinds for p in positions]
        for kind, position in combos:
            padding = None if size == 0 else Padding(tokens=size, kind=kind, position=position)
            try:
                rows = [score_case(c, [run_case(llm, index, cfg, c, padding)]) for c in cases]
            except Exception as e:   # e.g. the provider rejects a request this large: record it, carry on
                points.append(ContextRotPoint(tokens=size, kind=kind, position=position,
                                              cases=len(cases), error=f"{type(e).__name__}: {str(e)[:120]}"))
                continue
            points.append(ContextRotPoint(tokens=size, kind=kind, position=position, cases=len(rows),
                                          correct=_share(r.correct for r in rows),
                                          right_source=_share(r.right_source for r in rows)))
    return points


def print_context_rot(points: list[ContextRotPoint]):
    print(f"{'padding':>10}  {'kind':11}{'answers at':>11}{'correct':>10}{'right source':>14}")
    print("-" * 58)
    for p in points:
        result = (f"{str(p.correct):>10}{str(p.right_source):>14}" if p.error is None
                  else f"   failed: {p.error}")
        print(f"{p.tokens:>10,}  {p.kind:11}{p.position:>11}{result}")
