# Tool contracts: typed arguments in, a typed result out.
import ipaddress
import json
from typing import Literal

from pydantic import BaseModel, Field, field_validator


def _ip(value: str) -> str:
    return str(ipaddress.ip_address(value.strip()))   # rejects anything that is not an address


# --- arguments the model may send (LangChain turns these into the tool's schema) ---------

class SearchArgs(BaseModel):
    query: str = Field(min_length=3, max_length=300, description="What to search for.")


class ReputationArgs(BaseModel):
    ip: str = Field(description="One IPv4 or IPv6 address.")

    @field_validator("ip")
    @classmethod
    def _is_ip(cls, v):
        return _ip(v)


class RememberArgs(BaseModel):
    fact: str = Field(min_length=3, max_length=300, description="The fact to remember.")


# --- what a tool returns ------------------------------------------------------------------

class ToolResult(BaseModel):
    status: Literal["ok", "empty", "error"]     # three answers, never two
    data: dict | None = None
    reason: str | None = None

    def render(self, typed: bool) -> str:
        """What the model reads. With typed=False it reproduces the classic bug."""
        if typed:
            return self.model_dump_json(exclude_none=True)
        if self.status == "ok":
            return self.data.get("text") or json.dumps(self.data)
        return "No results."                     # "failed" now looks exactly like "clean"

