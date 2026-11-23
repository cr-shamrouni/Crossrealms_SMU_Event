# One agent, one switchboard. Naive and harnessed share the model, the documents, the tools,
# and the core prompt. Only the HarnessConfig differs, so any difference is the harness's doing.
import uuid

from .. import parts
from ..context.prompts import build_system_prompt, feedback_message
from ..memory.render import render
from ..memory.store import MemoryStore
from ..models import HarnessConfig, RunResult, Trace
from ..tools.registry import ToolRegistry
from ..tracing.observed import ObservedLLM
from .parsing import parse_answer
from .rules import finalise

NAIVE_MAX_STEPS = 15   # without a budget a loop can run forever; 15 is a safety cap for the room


class Agent:
    def __init__(self, llm, index, cfg: HarnessConfig, memory: MemoryStore | None = None):
        self.llm, self.index, self.cfg = llm, index, cfg
        self.memory = memory if memory is not None else MemoryStore()

    def system_prompt(self, session_id) -> str:
        memory_section = render(self.memory.visible(session_id), self.cfg.memory_policy)
        return build_system_prompt(self.cfg, memory_section)

    def ask(self, question, session_id=None, faults=(), padding=None) -> RunResult:
        session_id = session_id or uuid.uuid4().hex[:8]
        trace = Trace()
        tools = ToolRegistry(self.cfg, self.index, self.memory, session_id, trace, faults, padding)
        llm = ObservedLLM(self.llm, self.cfg, trace)
        messages = [{"role": "system", "content": self.system_prompt(session_id)},
                    {"role": "user", "content": question}]
        budget = self.cfg.max_steps if self.cfg.step_budget else NAIVE_MAX_STEPS
        run_loop = parts.get("run_loop")

        # 1. The loop: the model reads, calls tools, and drafts an answer.
        content = run_loop(llm, messages, tools, budget, trace)
        answer, parsed = parse_answer(content)
        if content is None:
            trace.add("stop", f"stopped after {llm.step} model calls: step budget reached", flag="fail")

        # 2. One chance to fix citations that are not in the documents.
        if self.cfg.citation_verifier and content is not None and llm.step < budget:
            bad = parts.get("verify_citations")(answer, list(tools.retrieved.values()))
            if bad or not parsed:
                trace.add("guardrail", f"citation check failed for {len(bad)} quote(s); asking once "
                          "more", flag="warn", bad=[c.model_dump() for c in bad])
                messages.append(feedback_message(bad, parsed))
                content = run_loop(llm, messages, tools, budget - llm.step, trace)
                answer, parsed = parse_answer(content)

        # 3. The rules in code decide what is allowed out.
        answer = finalise(self.cfg, answer, parsed, content, tools, trace, budget)
        trace.add("stop", f"final: {answer.status}", flag="" if answer.status == "answered" else "warn")
        return RunResult(question=question, answer=answer, trace=trace, messages=messages,
                         cfg=self.cfg, steps=llm.step, hits=list(tools.retrieved.values()))
