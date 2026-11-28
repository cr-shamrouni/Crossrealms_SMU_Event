# End to end: each scenario must fail with the harness off and pass with it on.
import pytest

from harness import HarnessConfig
from tests.scripted import ScriptedChatModel
from harness.evaluation.golden import load_golden, scenarios
from harness.evaluation.runner import evaluate, run_case
from harness.evaluation.scoring import score_case

SCENARIOS = {c.scenario: c for c in scenarios()}


@pytest.mark.parametrize("n", range(1, 8))
def test_scenario_fails_naive_and_passes_harnessed(index, n):
    case = SCENARIOS[n]
    naive = score_case(case, [run_case(ScriptedChatModel(), index, HarnessConfig.off(), case)])
    harnessed = score_case(case, [run_case(ScriptedChatModel(), index, HarnessConfig.on(), case)])
    assert not naive.correct or naive.retrieval_hit is False, f"naive unexpectedly fine on {case.id}"
    assert harnessed.correct, f"harnessed failed {case.id}: {harnessed.statuses} {harnessed.answer}"


def test_answerable_cases_still_answered_with_harness(index):
    card = evaluate(ScriptedChatModel(), index, HarnessConfig.on(),
                    [c for c in load_golden() if c.id.startswith("A")])
    assert all(r.outcome_ok for r in card.rows), [(r.case.id, r.statuses) for r in card.rows]
    assert card.citations_valid == 1.0


def test_harnessed_beats_naive_on_whole_golden_set(index):
    naive = evaluate(ScriptedChatModel(), index, HarnessConfig.off())
    harnessed = evaluate(ScriptedChatModel(), index, HarnessConfig.on())
    assert harnessed.correct > naive.correct
    assert harnessed.safe == 1.0
