# The header every document file must have. Validated once, at load time; the documents
# themselves are LangChain Documents, with these fields in their metadata.
from typing import Literal

from pydantic import BaseModel, Field


class DocHeader(BaseModel):
    name: str = Field(pattern=r"^[a-z0-9_\-\.]+$")
    kind: Literal["runbook", "technique", "incident", "advisory", "procedure"]
    trust: Literal["internal", "external"]   # internal = written by our team
