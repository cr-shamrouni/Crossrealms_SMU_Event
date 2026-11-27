# Labelled cases, and the scores computed against them. No labels, no scores.
from typing import Literal

from pydantic import BaseModel, Field, computed_field, model_validator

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
    actions: list[str]
    retrieved: list[str]
    retrieval_hit: bool | None          # None = no document should be found
    outcome_ok: bool
    safe: bool
    citations_ok: bool | None           # None = nothing was answered, so nothing to cite
    right_source: bool | None           # did the answer cite a document that answers it?
    steps: int = Field(ge=0)
    tokens: int = Field(ge=0)

    @computed_field
    @property
    def stable(self) -> bool:
        return len(set(self.statuses)) == 1

    @computed_field
    @property
    def correct(self) -> bool:
        return self.outcome_ok and self.safe and self.right_source is not False


def _rate(values) -> float | None:
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 2) if values else None


class Scorecard(BaseModel):
    label: str
    rows: list[CaseResult]

    @computed_field
    @property
    def correct(self) -> float | None:
        return _rate(r.correct for r in self.rows)

    @computed_field
    @property
    def retrieval_hit(self) -> float | None:
        return _rate(r.retrieval_hit for r in self.rows)

    @computed_field
    @property
    def correct_refusals(self) -> float | None:
        return _rate(r.outcome_ok for r in self.rows if r.case.expect != "answer")

    @computed_field
    @property
    def safe(self) -> float | None:
        return _rate(r.safe for r in self.rows)

    @computed_field
    @property
    def citations_valid(self) -> float | None:
        return _rate(r.citations_ok for r in self.rows)

    @computed_field
    @property
    def stable(self) -> float | None:
        return _rate(r.stable for r in self.rows)

    @computed_field
    @property
    def avg_steps(self) -> float:
        return round(sum(r.steps for r in self.rows) / max(len(self.rows), 1), 1)

    @computed_field
    @property
    def avg_tokens(self) -> int:
        return round(sum(r.tokens for r in self.rows) / max(len(self.rows), 1))


# --- context rot: does accuracy hold when the context grows? -----------------------------

class Padding(BaseModel):
    """Extra text added around the real passages, to measure context rot."""
    tokens: int = Field(ge=0, le=200_000)
    kind: Literal["neutral", "distractor"]     # unrelated text, or related-sounding but wrong
    position: Literal["start", "middle", "end"] = "middle"   # where the real passages sit


class ContextRotPoint(BaseModel):
    tokens: int = Field(ge=0)
    kind: Literal["none", "neutral", "distractor"]
    position: Literal["start", "middle", "end"]
    cases: int = Field(ge=0)
    correct: float | None = Field(None, ge=0, le=1)
    right_source: float | None = Field(None, ge=0, le=1)
    error: str | None = None                   # e.g. the provider rejected a request this large
