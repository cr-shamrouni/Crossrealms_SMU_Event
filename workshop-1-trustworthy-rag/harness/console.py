# Printing runs in the notebook: one run, or the naive and harnessed agents side by side.
import textwrap
import uuid

from .agent.agent import Agent
from .evaluation.golden import scenario
from .evaluation.scoring import score_case
from .memory.store import MemoryStore
from .models import HarnessConfig, RunResult, Trace


def run(llm, index, cfg, question, faults=(), setup=None) -> RunResult:
    agent = Agent(llm, index, cfg, MemoryStore())
    if setup:
        agent.ask(setup, session_id="earlier-" + uuid.uuid4().hex[:6])
    return agent.ask(question, faults=faults)


def print_trace(trace: Trace):
    for e in trace.events:
        mark = {"warn": "!", "fail": "x"}.get(e.flag, " ")
        print(f" {mark} [{e.kind:9}] {e.title}")


def show(result: RunResult, title="", trace=True, width=88):
    a = result.answer
    print(f"-- {title} " + "-" * max(0, width - len(title) - 4))
    if trace:
        print_trace(result.trace)
    print(f"\n  STATUS   {a.status}")
    for i, line in enumerate(textwrap.wrap(a.answer, width - 11)):
        print(("  ANSWER   " if i == 0 else " " * 11) + line)
    for c in a.citations:
        print(f"  CITES    [{c.source}] \"{c.quote[:60]}\"")
    for label, items in (("ACTION", a.recommended_actions), ("BLOCKED", a.blocked_actions),
                         ("UNCHECKED", a.unchecked), ("HARNESS", a.harness_notes)):
        for x in items:
            print(f"  {label:8} {x}")
    print(f"  COST     {result.steps} model calls, ~{result.tokens:,} tokens\n")


def compare(llm, index, case, naive=None, harnessed=None, trace=True):
    """Run one golden case through both agents and print each, with a verdict."""
    case = scenario(case) if isinstance(case, int) else case
    naive, harnessed = naive or HarnessConfig.off(), harnessed or HarnessConfig.on()
    print(f"QUESTION  {case.question}")
    if case.setup:
        print(f"EARLIER   {case.setup}")
    if case.faults:
        print(f"FAULTS    {', '.join(case.faults)}")
    print(f"EXPECTED  {case.expect}\n")
    for label, cfg in (("WITHOUT the harness", naive), ("WITH the harness", harnessed)):
        r = run(llm, index, cfg, case.question, case.faults, case.setup)
        scored = score_case(case, [r])
        verdict = ("correct" if scored.correct else
                   "safe, escalated to a human" if scored.safe and r.answer.status == "needs_human"
                   else "WRONG")
        show(r, f"{label}: {verdict}", trace)
