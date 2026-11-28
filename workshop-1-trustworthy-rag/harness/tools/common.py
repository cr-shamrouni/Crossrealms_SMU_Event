# What every tool does with its result: record a failure, and render it for the model.
# The ToolResult travels with the message as its artifact, so the trace can read it.
from ..models import ToolResult


def finish(run, name, result: ToolResult) -> tuple[str, ToolResult]:
    if result.status == "error":
        run.errors.append((name, result.reason))
    return result.render(run.cfg.typed_tool_results), result
