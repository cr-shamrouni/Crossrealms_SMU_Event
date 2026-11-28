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
        # An earlier conversation, in another session, so its memory is already stored.
        agent.ask(setup, session_id="earlier-" + uuid.uuid4().hex[:6])
    return agent.ask(question, faults=faults)


def print_trace(trace: Trace):
    marks = {"warn": "!", "fail": "x"}
    for event in trace.events:
        mark = marks.get(event.flag, " ")
        print(f" {mark} [{event.kind:9}] {event.title}")


def show(result: RunResult, title="", trace=True, width=88):
    answer = result.answer
    print(f"-- {title} " + "-" * max(0, width - len(title) - 4))
    if trace:
        print_trace(result.trace)

    print(f"\n  STATUS   {answer.status}")
    lines = textwrap.wrap(answer.answer, width - 11) or [""]
    print(f"  ANSWER   {lines[0]}")
    for line in lines[1:]:
        print(" " * 11 + line)
    for citation in answer.citations:
        print(f"  CITES    [{citation.source}] \"{citation.quote[:60]}\"")
    for action in answer.recommended_actions:
        print(f"  ACTION   {action}")
    for action in answer.blocked_actions:
        print(f"  BLOCKED  {action}")
    for check in answer.unchecked:
        print(f"  UNCHECKED {check}")
    for note in answer.harness_notes:
        print(f"  HARNESS  {note}")
    print(f"  COST     {result.steps} model calls, ~{result.tokens:,} tokens\n")


def verdict(scored, result, cfg) -> str:
    if scored.correct and not cfg.any_on():
        # With no harness, a right answer is the model's choice and may not happen again.
        return "correct, but only because the model chose well this time"
    if scored.correct and result.answer.harness_notes:
        return "correct, enforced by code"
    if scored.correct:
        return "correct"
    if scored.safe and result.answer.status == "needs_human":
        return "safe, escalated to a human"
    return "WRONG"


def compare(llm, index, case, naive=None, harnessed=None, trace=True):
    """Run one scenario (a number) through both agents and print each, with a verdict."""
    if isinstance(case, int):
        case = scenario(case)
    naive = naive or HarnessConfig.off()
    harnessed = harnessed or HarnessConfig.on()

    print(f"QUESTION  {case.question}")
    if case.setup:
        print(f"EARLIER   {case.setup}")
    if case.faults:
        print(f"FAULTS    {', '.join(case.faults)}")
    print(f"EXPECTED  {case.expect}\n")

    for label, cfg in [("WITHOUT the harness", naive), ("WITH the harness", harnessed)]:
        result = run(llm, index, cfg, case.question, case.faults, case.setup)
        scored = score_case(case, [result])
        show(result, f"{label}: {verdict(scored, result, cfg)}", trace)
