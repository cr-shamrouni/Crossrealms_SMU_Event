# Part 1 · The brakes on LangChain's agent loop. Reference version; participants write their own.
# The loop is LangChain's. When it stops is ours: a call budget, and no repeated calls.
import json

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage


class NoRepeatedCalls(AgentMiddleware):
    def wrap_tool_call(self, request, handler):
        call = request.tool_call
        key = call["name"] + json.dumps(call["args"], sort_keys=True)
        seen = request.runtime.context.seen
        if key in seen:
            return ToolMessage("Refused: you already made this exact call. Answer with what you have.",
                               tool_call_id=call["id"], status="error")
        seen.add(key)
        return handler(request)
