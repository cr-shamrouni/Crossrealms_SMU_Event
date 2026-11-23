# Wraps the model so every call is recorded, and the context is compacted before it overflows.
# The agent loop does not log anything itself; it just calls chat().
from ..context.budget import compact, context_breakdown


class ObservedLLM:
    def __init__(self, inner, cfg, trace):
        self.inner, self.cfg, self.trace, self.step = inner, cfg, trace, 0

    @property
    def name(self):
        return self.inner.name

    def chat(self, messages, tools=None):
        self.step += 1
        if self.cfg.step_budget:
            compact(messages, self.cfg.context_budget, self.trace)
        reply = self.inner.chat(messages, tools)
        what = ", ".join(c.name for c in reply.tool_calls) if reply.tool_calls else "final answer"
        self.trace.add("llm", f"step {self.step}: model -> {what}", tokens_in=reply.tokens_in,
                       tokens_out=reply.tokens_out, seconds=reply.seconds,
                       context=context_breakdown(messages, tools))
        return reply
