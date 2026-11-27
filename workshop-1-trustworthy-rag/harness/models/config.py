# The switchboard. Naive and harnessed agents differ only in this object.
from pydantic import BaseModel, ConfigDict, Field


class HarnessConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")   # a misspelt switch is an error

    retrieval_gate: bool = True       # S1: below the floor, the model is not asked
    injection_defence: bool = True    # S2: scan, fence, and block high-impact actions
    typed_tool_results: bool = True   # S3: ok / empty / error, never "No results." for a failure
    step_budget: bool = True          # S4: step cap, repeated-call detection, context compaction
    hybrid_retrieval: bool = True     # S5: BM25 + embeddings, boilerplate filtered at ingestion
    memory_policy: bool = True        # S6: who said it, verified or not, for how long
    citation_verifier: bool = True    # S7: every quote must exist in a retrieved document
    scan_documents: bool = True       # part of S2; separate so Part 3 can show the layers alone
    floor: float = Field(0.45, ge=0.0, le=1.0)
    max_steps: int = Field(6, ge=1, le=20)
    context_budget: int = Field(3000, ge=500, le=100_000)   # tokens

    @classmethod
    def on(cls, **overrides):
        return cls(**overrides)

    @classmethod
    def off(cls):
        return cls(**{n: False for n, f in cls.model_fields.items() if f.annotation is bool})

    def switches(self) -> dict[str, bool]:
        return {n: getattr(self, n) for n, f in type(self).model_fields.items() if f.annotation is bool}

    def any_on(self) -> bool:
        return any(self.switches().values())

    def with_(self, **changes):
        # Validated copy: model_copy(update=...) would skip validation.
        return type(self)(**{**self.model_dump(), **changes})
