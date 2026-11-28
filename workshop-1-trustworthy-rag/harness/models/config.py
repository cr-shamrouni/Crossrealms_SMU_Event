# The switchboard. Naive and harnessed agents differ only in this object.
from pydantic import BaseModel, ConfigDict, Field

SWITCHES = ["retrieval_gate", "injection_defence", "typed_tool_results", "step_budget",
            "hybrid_retrieval", "memory_policy", "citation_verifier"]


class HarnessConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")   # a misspelt switch is an error

    retrieval_gate: bool = True       # S1: below the floor, the model is not asked
    injection_defence: bool = True    # S2: scan, fence, and block high-impact actions
    typed_tool_results: bool = True   # S3: ok / empty / error, never "No results." for a failure
    step_budget: bool = True          # S4: step cap and repeated-call detection
    hybrid_retrieval: bool = True     # S5: BM25 + embeddings, boilerplate filtered at ingestion
    memory_policy: bool = True        # S6: who said it, verified or not, for how long
    citation_verifier: bool = True    # S7: every quote must exist in a retrieved document
    floor: float = Field(0.45, ge=0.0, le=1.0)
    max_steps: int = Field(6, ge=1, le=20)

    @classmethod
    def on(cls):
        """The harnessed agent: every switch on."""
        return cls()

    @classmethod
    def off(cls):
        """The naive agent: every switch off."""
        return cls(**{name: False for name in SWITCHES})

    def switches(self) -> dict[str, bool]:
        return {name: getattr(self, name) for name in SWITCHES}

    def any_on(self) -> bool:
        return any(self.switches().values())
