# The five functions written in the workshop. Each reference version lives in its own component;
# this file only lets the notebook swap in the participant's version, so their runs use it.
from .agent.loop import run_loop
from .context.fencing import fence
from .guardrails.citations import verify_citations
from .memory.policy import memory_write_policy
from .retrieval.gate import retrieval_gate

REFERENCE = {
    "run_loop": run_loop,                        # Part 1 · agent/loop.py
    "retrieval_gate": retrieval_gate,            # Part 2 · retrieval/gate.py
    "fence": fence,                              # Part 3 · context/fencing.py
    "verify_citations": verify_citations,        # Part 4 · guardrails/citations.py
    "memory_write_policy": memory_write_policy,  # live-coded · memory/policy.py
}
ACTIVE = dict(REFERENCE)


def use(**implementations):
    """Plug in your own code for a part, e.g. use(run_loop=my_run_loop)."""
    for name, fn in implementations.items():
        if name not in REFERENCE:
            raise KeyError(f"unknown part function {name!r}; expected one of {list(REFERENCE)}")
        ACTIVE[name] = fn


def reset():
    ACTIVE.update(REFERENCE)


def get(name):
    return ACTIVE[name]
