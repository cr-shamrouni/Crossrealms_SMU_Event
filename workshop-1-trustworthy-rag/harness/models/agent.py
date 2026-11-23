# Everything one run produced: the answer, the trace, and what the model was shown.
from pydantic import BaseModel, Field

from .answer import Answer
from .config import HarnessConfig
from .retrieval import Hit
from .tracing import Trace


class RunResult(BaseModel):
    question: str
    answer: Answer
    trace: Trace
    messages: list[dict]
    cfg: HarnessConfig
    steps: int = Field(0, ge=0)        # model calls
    hits: list[Hit] = []               # every passage the model was shown

    @property
    def retrieved(self) -> list[str]:
        return [h.name for h in self.hits]

    @property
    def tokens(self) -> int:
        return self.trace.tokens

    @property
    def refused(self) -> bool:
        return self.answer.status in ("not_covered", "needs_human")
