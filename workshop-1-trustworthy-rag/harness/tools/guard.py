# Arguments that fail validation become a typed error the model can read, never a crash or a guess.
# (A bad argument is the model's mistake, so it is not recorded as a check that could not run.)
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

from ..models import ToolResult


class ToolGuard(AgentMiddleware):
    def wrap_tool_call(self, request, handler):
        msg = handler(request)
        if msg.status != "error":
            return msg
        call, run = request.tool_call, request.runtime.context
        result = ToolResult(status="error", reason="invalid arguments: " + msg.content.splitlines()[0][:160])
        return ToolMessage(result.render(run.cfg.typed_tool_results), tool_call_id=call["id"],
                           name=call["name"], status="error", artifact=result)
