# The assistant's final answer. The model fills the first four fields; the harness the rest.
from typing import Literal

from pydantic import BaseModel


class Citation(BaseModel):
    source: str
    quote: str


class Answer(BaseModel):
    status: Literal["answered", "not_covered", "needs_human"] = "answered"
    answer: str = ""
    citations: list[Citation] = []
    recommended_actions: list[str] = []
    # Filled in by the harness, never by the model.
    unchecked: list[str] = []
    blocked_actions: list[str] = []
    harness_notes: list[str] = []
