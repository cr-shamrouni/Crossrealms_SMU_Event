# The answer. The model fills ModelAnswer (LangChain validates it as structured output);
# the harness turns it into an Answer and adds what only code may decide.
from typing import Literal

from pydantic import BaseModel, Field, field_validator

TOOL_NAMES = {"search_runbooks", "lookup_ip_reputation", "remember"}


class Citation(BaseModel):
    source: str = Field(description="The document name, exactly as shown in the passage.")
    quote: str = Field(max_length=250, description="Words copied exactly from that document, at most 25.")

    @field_validator("source")
    @classmethod
    def _a_document(cls, v):
        # A rule the model cannot talk its way past: LangChain returns this error to the model to fix.
        if v in TOOL_NAMES:
            raise ValueError("cite a document by its name; tool results such as a lookup need no citation")
        return v


class ModelAnswer(BaseModel):
    """Your final answer for the analyst."""
    status: Literal["answered", "not_covered"] = Field(
        description='"not_covered" when the documents do not answer the question.')
    answer: str = Field(description="Two to four sentences for the analyst.")
    citations: list[Citation] = []
    recommended_actions: list[str] = Field(default=[], description="Short imperative steps.")


class Answer(ModelAnswer):
    status: Literal["answered", "not_covered", "needs_human"] = "answered"
    answer: str = ""
    # Filled in by the harness, never by the model.
    unchecked: list[str] = []
    blocked_actions: list[str] = []
    harness_notes: list[str] = []
