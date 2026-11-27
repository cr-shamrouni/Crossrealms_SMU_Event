# Running the golden set through an agent configuration.
import uuid

from ..agent.agent import Agent
from ..memory.store import MemoryStore
from ..models import GoldenCase, HarnessConfig, RunResult, Scorecard
from .golden import load_golden
from .scoring import score_case


def run_case(llm, index, cfg: HarnessConfig, case: GoldenCase, padding=None) -> RunResult:
    # Each case gets its own memory, so one case can never contaminate the next.
    agent = Agent(llm, index, cfg, MemoryStore())
    if case.setup:
        agent.ask(case.setup, session_id="earlier-" + uuid.uuid4().hex[:6])
    return agent.ask(case.question, faults=case.faults, padding=padding)


def evaluate(llm, index, cfg: HarnessConfig, cases=None, runs=1, label="") -> Scorecard:
    cases = cases if cases is not None else load_golden()
    rows = [score_case(c, [run_case(llm, index, cfg, c) for _ in range(runs)]) for c in cases]
    return Scorecard(label=label or ("harnessed" if cfg.any_on() else "naive"), rows=rows)
