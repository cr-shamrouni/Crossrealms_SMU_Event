# remember: the model asks to store a fact; the write policy decides how it is stored.
import time

from langchain.tools import ToolRuntime, tool

from .. import parts
from ..memory.policy import naive_write
from ..models import RememberArgs, ToolResult
from .common import finish


@tool(args_schema=RememberArgs, response_format="content_and_artifact")
def remember(fact: str, runtime: ToolRuntime):
    """Save a fact to long-term memory for future conversations."""
    run = runtime.context
    if run.cfg.memory_policy:
        write = parts.get("memory_write_policy")
    else:
        write = naive_write

    item = write(fact, "user", run.session_id, time.time())
    run.memory.add(item)
    run.trace.add("memory", f"stored: {fact[:60]} (verified={item.verified}, scope={item.scope})")

    result = ToolResult(status="ok", data={"stored": fact, "verified": item.verified, "scope": item.scope})
    return finish(run, "remember", result)
