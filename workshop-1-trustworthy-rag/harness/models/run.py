# The state of one run, handed to every tool and middleware through LangChain's runtime
# context. Each run gets a fresh one, so nothing leaks from one question to the next.
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from .config import HarnessConfig
from .tracing import Trace


class RunState(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    cfg: HarnessConfig
    index: Any                                  # retrieval.index.Index
    memory: Any                                 # memory.store.MemoryStore
    session_id: str
    question: str = ""                          # the analyst's own words
    trace: Trace = Field(default_factory=Trace)
    faults: set[str] = set()
    # What happened, read by the rules after the model has answered.
    retrieved: dict[str, Any] = {}              # every passage the model was shown, by name
    seen: set[str] = set()                      # tool calls already made (Part 1)
    errors: list[tuple[str, str]] = []           # (tool, reason): checks that could not run
    searches_done: int = 0
    searches_ok: int = 0
    steps: int = 0                              # model calls
