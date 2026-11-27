# One remembered fact, with who said it, whether it is verified, where it applies, and when it ends.
import itertools
from typing import Literal

from pydantic import BaseModel, Field, model_validator

_ids = itertools.count(1)


class MemoryItem(BaseModel):
    fact: str = Field(min_length=3, max_length=300)
    source: Literal["user", "tool"]           # who said it
    verified: bool
    scope: Literal["session", "global"]       # this conversation only, or every conversation
    session_id: str
    expires: float | None = None              # unix time, or None for never
    id: int = Field(default_factory=lambda: next(_ids))

    @model_validator(mode="after")
    def _session_memory_expires(self):
        # A rule in the type itself: session memory with no expiry is a leak waiting to happen.
        if self.scope == "session" and self.expires is None:
            raise ValueError("session-scoped memory must have an expiry")
        return self
