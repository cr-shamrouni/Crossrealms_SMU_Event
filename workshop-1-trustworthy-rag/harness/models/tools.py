# Tool contracts: typed arguments in, a typed result out, and the reputation data behind them.
import ipaddress
import json
from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, Field, field_validator


def _ip(value: str) -> str:
    return str(ipaddress.ip_address(value.strip()))   # rejects anything that is not an address


# --- arguments the model may send ---------------------------------------------------------

class SearchArgs(BaseModel):
    query: str = Field(min_length=3, max_length=300)


class ReputationArgs(BaseModel):
    ip: str

    @field_validator("ip")
    @classmethod
    def _is_ip(cls, v):
        return _ip(v)


class RememberArgs(BaseModel):
    fact: str = Field(min_length=3, max_length=300)


# --- what a tool returns ------------------------------------------------------------------

class ToolResult(BaseModel):
    status: Literal["ok", "empty", "error"]     # three answers, never two
    data: dict | None = None
    reason: str | None = None
    typed: bool = Field(True, exclude=True)     # False = the naive rendering, below
    decided: bool = Field(False, exclude=True)  # a harness decision: its reason is always shown

    def to_message(self, call_id: str) -> dict:
        """The result as a tool message. With typed=False it reproduces the classic bug."""
        if self.typed:
            content = self.model_dump_json(exclude_none=True)
        elif self.decided:
            content = self.reason
        elif self.status == "ok":
            content = self.data.get("text") or json.dumps(self.data)
        else:
            content = "No results."              # "failed" now looks exactly like "clean"
        return {"role": "tool", "tool_call_id": call_id, "content": content}


# --- the tool catalogue -------------------------------------------------------------------

class ToolSpec(BaseModel):
    name: str = Field(pattern=r"^[a-z_]+$")
    description: str = Field(min_length=10)
    args: type[BaseModel]
    run: Callable                               # run(registry, args) -> ToolResult

    def schema_for_model(self) -> dict:
        """What the model sees of this tool: generated from the same Pydantic model that validates."""
        return {"type": "function",
                "function": {"name": self.name, "description": self.description,
                             "parameters": self.args.model_json_schema()}}


# --- data behind the reputation tool ------------------------------------------------------

class ReputationRecord(BaseModel):
    ip: str
    score: int = Field(ge=0, le=100)
    lists: list[str] = Field(min_length=1)

    @field_validator("ip")
    @classmethod
    def _is_ip(cls, v):
        return _ip(v)

    @field_validator("lists", mode="before")
    @classmethod
    def _split(cls, v):
        return v.split(";") if isinstance(v, str) else v
