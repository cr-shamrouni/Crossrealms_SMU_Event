# What the model sends back: text, or requests to call tools.
import json

from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    arguments: dict


class Reply(BaseModel):
    content: str | None = None
    tool_calls: list[ToolCall] = []
    tokens_in: int = Field(0, ge=0)
    tokens_out: int = Field(0, ge=0)
    seconds: float = Field(0.0, ge=0)

    def to_message(self) -> dict:
        """The reply as an assistant message, in the OpenAI-compatible format."""
        msg = {"role": "assistant", "content": self.content or ""}
        if self.tool_calls:
            msg["tool_calls"] = [
                {"id": c.id, "type": "function",
                 "function": {"name": c.name, "arguments": json.dumps(c.arguments)}}
                for c in self.tool_calls]
        return msg
