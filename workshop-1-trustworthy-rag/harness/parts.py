# The five pieces written in the workshop. Each reference version lives in its own component;
# this file lets the notebook plug in the participant's version, so their runs use it.
import inspect

from .agent.middleware import NoRepeatedCalls
from .context.fencing import fence
from .guardrails.citations import verify_citations
from .memory.policy import memory_write_policy
from .retrieval.gate import retrieval_gate

REFERENCE = {
    "NoRepeatedCalls": NoRepeatedCalls,          # Part 1 · agent/middleware.py
    "retrieval_gate": retrieval_gate,            # Part 2 · retrieval/gate.py
    "fence": fence,                              # Part 3 · context/fencing.py
    "verify_citations": verify_citations,        # Part 4 · guardrails/citations.py
    "memory_write_policy": memory_write_policy,  # live-coded · memory/policy.py
}
ACTIVE = dict(REFERENCE)


def use(**implementations):
    """Plug in your own code for a part, e.g. use(fence=fence)."""
    for name, code in implementations.items():
        if name not in REFERENCE:
            raise KeyError(f"unknown part {name!r}; expected one of {list(REFERENCE)}")
        if is_written(code):
            ACTIVE[name] = code
        else:
            # A participant who is behind on one part still gets working demos for the rest.
            ACTIVE[name] = REFERENCE[name]
            print(f"   ({name} is not written yet, so the reference version runs. Come back to it.)")


def get(name):
    return ACTIVE[name]


def reset():
    ACTIVE.update(REFERENCE)


def is_written(code) -> bool:
    # An unwritten part still has its "raise NotImplementedError" line.
    if inspect.isclass(code):                    # a middleware class (Part 1)
        code = code.wrap_tool_call
    try:
        return "NotImplementedError" not in inspect.getsource(code)
    except OSError:                              # source not available: assume it is written
        return True
