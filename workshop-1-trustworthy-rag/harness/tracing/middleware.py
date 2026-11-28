# Records every model call and tool call of a run in the trace. If you cannot see it, you cannot
# debug it. It is the outermost middleware, so it sees what really went in and came out.
from langchain.agents.middleware import AgentMiddleware

from ..models import ToolResult


class TraceMiddleware(AgentMiddleware):
    def wrap_model_call(self, request, handler):
        run = request.runtime.context
        run.steps += 1
        response = handler(request)

        # The model's own message. (A final answer is followed by a confirmation ToolMessage.)
        message = [m for m in response.result if m.type == "ai"][-1]
        tools = [call["name"] for call in message.tool_calls if call["name"] != "ModelAnswer"]
        what = ", ".join(tools) if tools else "final answer"
        usage = message.usage_metadata or {}
        run.trace.add("llm", f"step {run.steps}: model -> {what}",
                      tokens_in=usage.get("input_tokens", 0), tokens_out=usage.get("output_tokens", 0))
        return response

    def wrap_tool_call(self, request, handler):
        run = request.runtime.context
        call = request.tool_call
        message = handler(request)

        if isinstance(message.artifact, ToolResult):
            status = message.artifact.status            # ok, empty, or error
            reason = message.artifact.reason
        else:
            status = "refused"                          # NoRepeatedCalls stopped it
            reason = message.content

        flag = ""
        if status == "error":
            flag = "fail"
        if status == "refused":
            flag = "warn"
        arguments = ", ".join(f"{name}={value!r}" for name, value in call["args"].items())
        run.trace.add("tool", f"{call['name']}({arguments[:60]}) -> {status}", flag=flag,
                      args=call["args"], status=status, reason=reason)
        return message
