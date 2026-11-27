# remember: the model asks to store a fact; the write policy decides what is actually stored.
import time

from .. import parts
from ..memory.policy import naive_write
from ..models import RememberArgs, ToolResult


def remember(reg, args: RememberArgs) -> ToolResult:
    write = parts.get("memory_write_policy") if reg.cfg.memory_policy else naive_write
    item = reg.memory.add(write(args.fact, "user", reg.session_id, time.time()))
    lifetime = "never" if item.expires is None else "24h" if item.scope == "session" else "30d"
    reg.trace.add("memory", f"stored: {args.fact[:60]}", flag="" if reg.cfg.memory_policy else "warn",
                  verified=item.verified, scope=item.scope, expires=lifetime)
    return ToolResult(status="ok", data={"stored": args.fact, "verified": item.verified,
                                         "scope": item.scope})
