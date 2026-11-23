# Runs the tools the model asks for: validates arguments, catches failures, refuses repeated
# calls, and records everything. One registry per run, so it also holds that run's state.
import json

from pydantic import ValidationError

from ..models import ToolResult
from .catalogue import TOOLS, tool_schemas


class ToolRegistry:
    def __init__(self, cfg, index, memory, session_id, trace, faults=(), padding=None):
        self.cfg, self.index, self.memory = cfg, index, memory
        self.session_id, self.trace, self.faults = session_id, trace, set(faults)
        self.padding = padding        # evaluation only: filler around the real passages
        self.low_info = index.low_information() if cfg.hybrid_retrieval else set()
        # State of this run, read by the rules after the model has answered.
        self.retrieved = {}           # every passage the model was shown, for the citation check
        self.calls, self.seen = [], set()
        self.searches_ok = self.searches_done = 0
        self.errors = []              # (tool, arguments, reason)
        self.blocked_docs = []

    def schemas(self):
        return tool_schemas()

    def execute(self, name, arguments) -> ToolResult:
        key = (name, json.dumps(arguments, sort_keys=True))
        self.calls.append(key)
        if self.cfg.step_budget and key in self.seen:
            self.trace.add("tool", f"{name} blocked: repeated call", flag="warn", args=arguments)
            return self._typed(ToolResult(status="error", reason="duplicate call: you already have "
                               "this result. Answer with what you have, or say what is missing."))
        self.seen.add(key)

        result = self._run(name, arguments)
        if result.status == "error":
            self.errors.append((name, arguments, result.reason))
        self.trace.add("tool", f"{name}({_short(arguments)}) -> {result.status}",
                       flag="fail" if result.status == "error" else "",
                       args=arguments, status=result.status, reason=result.reason,
                       preview=(json.dumps(result.data)[:300] if result.data else None))
        return self._typed(result)

    def _run(self, name, arguments) -> ToolResult:
        # Every failure becomes a typed error the model can read. Nothing is guessed.
        spec = TOOLS.get(name)
        if spec is None:
            return ToolResult(status="error", reason=f"unknown tool {name!r}")
        try:
            return spec.run(self, spec.args(**arguments))
        except ValidationError as e:
            return ToolResult(status="error", reason=f"invalid arguments: {e.errors()[0]['msg']}")
        except TimeoutError as e:
            return ToolResult(status="error", reason=str(e))

    def _typed(self, result):
        result.typed = self.cfg.typed_tool_results
        return result


def _short(arguments):
    s = ", ".join(f"{k}={v!r}" for k, v in arguments.items())
    return s if len(s) < 60 else s[:57] + "..."
