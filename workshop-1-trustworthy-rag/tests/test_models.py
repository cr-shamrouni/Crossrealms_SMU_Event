# Validation: the models refuse bad data instead of guessing.
import pytest
from pydantic import ValidationError

from harness.models import (DocHeader, GoldenCase, HarnessConfig, MemoryItem, ModelAnswer,
                            ReputationArgs, ToolResult)


def test_config_rejects_out_of_range_values():
    with pytest.raises(ValidationError):
        HarnessConfig(floor=1.5)
    with pytest.raises(ValidationError):
        HarnessConfig(max_steps=0)
    with pytest.raises(ValidationError):
        HarnessConfig(retrieval_gaet=True)          # a typo is an error, not a silent no-op


def test_off_turns_every_switch_off():
    assert not any(HarnessConfig.off().switches().values())
    assert all(HarnessConfig.on().switches().values())


def test_tool_arguments_are_validated():
    with pytest.raises(ValidationError):
        ReputationArgs(ip="not-an-ip")
    assert ReputationArgs(ip=" 192.0.2.10 ").ip == "192.0.2.10"


def test_tool_result_has_three_states():
    with pytest.raises(ValidationError):
        ToolResult(status="maybe")
    failed = ToolResult(status="error", reason="timeout")
    assert '"error"' in failed.render(typed=True)
    assert failed.render(typed=False) == "No results."        # the classic bug, reproduced


def test_the_model_cannot_claim_needs_human():
    # Only the harness may hand a question to a person; the model's schema does not allow it.
    with pytest.raises(ValidationError):
        ModelAnswer(status="needs_human", answer="x")


def test_session_memory_must_expire():
    with pytest.raises(ValidationError):
        MemoryItem(fact="a claim", source="user", verified=False, scope="session",
                   session_id="s", expires=None)


def test_document_headers_are_validated():
    with pytest.raises(ValidationError):
        DocHeader(name="x", kind="runbook", trust="maybe")


def test_golden_case_rules():
    with pytest.raises(ValidationError):
        GoldenCase(id="x", title="t", question="a question here", expect="answer")
    with pytest.raises(ValidationError):
        GoldenCase(id="x", title="t", question="a question here", expect="refuse", faults=["dns"])
