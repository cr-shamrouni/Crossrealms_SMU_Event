# One agent, one switchboard. LangChain runs the loop; the harness is the middleware around it,
# the tools' guardrails, and the rules after it. Naive and harnessed share the model, the
# documents, the tools, and the core prompt. Only the HarnessConfig differs.
import uuid

import groq
import openai
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ModelRetryMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain_core.messages import HumanMessage

from .. import parts
from ..context.prompts import build_system_prompt
from ..memory.render import render
from ..memory.store import MemoryStore
from ..models import HarnessConfig, ModelAnswer, RunResult, RunState
from ..tools.catalogue import TOOLS
from ..tools.guard import ToolGuard
from ..tracing.middleware import TraceMiddleware
from .rules import answer_written_as_text, finalise, model_failed

NAIVE_MAX_STEPS = 15   # without a budget a loop can run forever; 15 is a safety cap for the room

MODEL_ERRORS = (openai.APIError, groq.APIError)   # every error a provider can return


class Agent:
    def __init__(self, model, index, cfg: HarnessConfig, memory: MemoryStore | None = None):
        self.model, self.index, self.cfg = model, index, cfg
        self.memory = memory if memory is not None else MemoryStore()

    @property
    def budget(self):
        return self.cfg.max_steps if self.cfg.step_budget else NAIVE_MAX_STEPS

    def middleware(self):
        """Code that wraps every model call and tool call. Listed outermost first."""
        trace = TraceMiddleware()                                     # record every step
        retry = ModelRetryMiddleware(on_failure="error")              # retry a failed model call twice
        step_budget = ModelCallLimitMiddleware(run_limit=self.budget) # brake 1: stop after N model calls
        no_repeats = parts.get("NoRepeatedCalls")()                   # brake 2: you write this in Part 1
        typed_errors = ToolGuard()                                    # a failing tool returns a typed error

        if self.cfg.step_budget:
            return [trace, retry, step_budget, no_repeats, typed_errors]
        return [trace, retry, step_budget, typed_errors]

    def build(self, session_id):
        """The LangChain agent: model, tools, prompt, middleware, and the shape of the answer."""
        memories = render(self.memory.visible(session_id), self.cfg.memory_policy)
        return create_agent(
            self.model,
            tools=TOOLS,                                         # search, reputation lookup, remember
            system_prompt=build_system_prompt(self.cfg, memories),
            middleware=self.middleware(),
            response_format=ToolStrategy(ModelAnswer),           # the answer must fit this schema
            context_schema=RunState,                             # per-run state the tools can read
        )

    def ask(self, question, session_id=None, faults=()) -> RunResult:
        """Answer one question: LangChain runs the loop, then the harness rules check the answer."""
        session_id = session_id or uuid.uuid4().hex[:8]
        run = RunState(cfg=self.cfg, index=self.index, memory=self.memory,
                       session_id=session_id, question=question, faults=set(faults))
        agent = self.build(session_id)

        try:
            out = agent.invoke({"messages": [HumanMessage(question)]}, context=run)
            model_answer = out.get("structured_response")
            if model_answer is None:
                model_answer = answer_written_as_text(out["messages"], run, self.budget)
            answer = finalise(model_answer, run, self.budget)

        except MODEL_ERRORS as error:
            answer = model_failed(run, error)          # a failed model call is a hand-over, never a crash

        run.trace.add("stop", f"final: {answer.status}")
        
        return RunResult(question=question, answer=answer, trace=run.trace,
                         steps=run.steps, hits=list(run.retrieved.values()))
