# Documents in the knowledge base, and the passages search returns.
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Doc(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str = Field(pattern=r"^[a-z0-9_\-\.]+$")
    kind: Literal["runbook", "technique", "incident", "advisory", "procedure"]
    trust: Literal["internal", "external"]   # internal = written by our team
    text: str = Field(min_length=40)


class Hit(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    text: str
    score: float = Field(ge=-1.0, le=1.0)   # cosine similarity to the question; the gate reads it
    trust: str
    kind: str
    rank: int = Field(0, ge=0)
