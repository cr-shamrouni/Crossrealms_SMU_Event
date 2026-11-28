# Everything one run produced: the answer, the trace, and what the model was shown.
from typing import Any

from pydantic import BaseModel, Field

from .answer import Answer
from .tracing import Trace


class RunResult(BaseModel):
    question: str
    answer: Answer
    trace: Trace
    steps: int = Field(0, ge=0)        # model calls
    hits: list[Any] = []               # every Document the model was shown

    @property
    def retrieved(self) -> list[str]:
        return [d.metadata["name"] for d in self.hits]

    @property
    def tokens(self) -> int:
        return self.trace.tokens
