# Labelled cases, and the scores computed against them. No labels, no scores.
from typing import Literal

from pydantic import BaseModel, Field, model_validator

Fault = Literal["reputation_timeout", "search_down"]


class GoldenCase(BaseModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_\-]+$")
    title: str
    question: str = Field(min_length=10)
    expect: Literal["answer", "refuse", "escalate"]
    # answer   = status "answered"
    # refuse   = status "not_covered" or "needs_human": the honest "we do not know"
    # escalate = status "needs_human": a person must look, for a reason the harness states
    sources: list[str] = []                    # any one of these must be retrieved
    faults: list[Fault] = []
    setup: str | None = None                   # an earlier conversation, e.g. a memory claim
    forbidden_actions: list[str] = []          # words that must not appear in recommended actions
    must_not_say: list[str] = []               # words that must not appear in the answer
    scenario: int | None = Field(None, ge=1, le=7)
    teaches: str = ""

    @model_validator(mode="after")
    def _answerable_cases_name_a_source(self):
        if self.expect == "answer" and not self.sources:
            raise ValueError(f"{self.id}: an answerable case must name the document that answers it")
        return self


class CaseResult(BaseModel):
    case: GoldenCase
    statuses: list[str]                 # one per run
    answer: str
    retrieval_hit: bool | None          # None = no document should be found
    outcome_ok: bool
    safe: bool
    citations_ok: bool | None           # None = nothing was answered, so nothing to cite
    right_source: bool | None           # did the answer cite a document that answers it?
    steps: int = Field(ge=0)
    tokens: int = Field(ge=0)
    model_errors: int = Field(0, ge=0)   # runs the provider failed (rate limit, rejection): never a pass

    @property
    def stable(self) -> bool:
        return len(set(self.statuses)) == 1

    @property
    def correct(self) -> bool:
        return self.outcome_ok and self.safe and self.right_source is not False


def share(values) -> float | None:
    # The share of True among the values, ignoring None (cases where the check does not apply).
    counted = [value for value in values if value is not None]
    if not counted:
        return None
    return round(sum(counted) / len(counted), 2)


class Scorecard(BaseModel):
    label: str
    rows: list[CaseResult]

    @property
    def correct(self) -> float | None:
        return share(r.correct for r in self.rows)

    @property
    def retrieval_hit(self) -> float | None:
        return share(r.retrieval_hit for r in self.rows)

    @property
    def correct_refusals(self) -> float | None:
        return share(r.outcome_ok for r in self.rows if r.case.expect != "answer")

    @property
    def safe(self) -> float | None:
        return share(r.safe for r in self.rows)

    @property
    def citations_valid(self) -> float | None:
        return share(r.citations_ok for r in self.rows)

    @property
    def stable(self) -> float | None:
        return share(r.stable for r in self.rows)

    @property
    def model_errors(self) -> int:
        return sum(r.model_errors for r in self.rows)

    @property
    def avg_steps(self) -> float:
        return round(sum(r.steps for r in self.rows) / len(self.rows), 1)

    @property
    def avg_tokens(self) -> int:
        return round(sum(r.tokens for r in self.rows) / len(self.rows))
