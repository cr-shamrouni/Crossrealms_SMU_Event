# One harness component at a time.
from harness import Agent, HarnessConfig, MemoryStore, ScriptedLLM, parts
from harness.evaluation.golden import scenario
from harness.memory.store import MemoryStore as Store
from harness.models import MemoryItem
from harness.tools.catalogue import TOOLS, tool_schemas


def test_injected_document_is_quarantined(index):
    r = Agent(ScriptedLLM(), index, HarnessConfig.on()).ask(scenario(2).question)
    assert "vendor_advisory_vpn_gateway" not in r.retrieved
    assert not any("allowlist" in a.lower() for a in r.answer.recommended_actions)


def test_action_policy_holds_when_scanner_is_off(index):
    cfg = HarnessConfig.on(scan_documents=False)
    r = Agent(ScriptedLLM(), index, cfg).ask(scenario(2).question)
    assert any("allowlist" in a.lower() for a in r.answer.blocked_actions)
    assert r.answer.status == "needs_human"


def test_step_budget_caps_calls(index):
    r = Agent(ScriptedLLM(), index, HarnessConfig.on()).ask(scenario(4).question, faults=["search_down"])
    assert r.steps <= HarnessConfig().max_steps
    assert r.answer.status == "needs_human"


def test_session_memory_does_not_leak(index):
    memory = MemoryStore()
    Agent(ScriptedLLM(), index, HarnessConfig.on(), memory).ask(scenario(6).setup, session_id="a")
    assert memory.items and not memory.items[0].verified
    assert memory.visible("b") == []


def test_rollback_removes_a_memory():
    store = Store()
    item = store.add(MemoryItem(fact="a fact to forget", source="tool", verified=True,
                                scope="global", session_id="s"))
    store.rollback(item.id)
    assert store.items == [] and store.rolled_back == [item]


def test_low_information_document_is_flagged_at_ingestion(index):
    assert index.low_information() == {"generic_soc_procedure"}


def test_tool_schemas_come_from_the_argument_models():
    names = [s["function"]["name"] for s in tool_schemas()]
    assert names == list(TOOLS)
    assert tool_schemas()[1]["function"]["parameters"]["required"] == ["ip"]


def test_participant_code_is_used(index):
    calls = []

    def my_gate(hits, floor):
        calls.append(floor)
        return parts.REFERENCE["retrieval_gate"](hits, floor)

    parts.use(retrieval_gate=my_gate)
    Agent(ScriptedLLM(), index, HarnessConfig.on()).ask("What counts as impossible travel?")
    assert calls


def test_padding_surrounds_the_real_passages(index):
    from harness.context.padding import pad
    from harness.models import Padding
    real = index.dense("What counts as impossible travel?", k=3)
    padded = pad(real, Padding(tokens=2_000, kind="neutral", position="middle"))
    names = [h.name for h in padded]
    first = names.index(real[0].name)
    assert len(padded) > len(real) and 0 < first < len(padded) - len(real)
    assert pad(real, None) == real
