# The one interface every model client implements, so the agent never depends on a vendor SDK.
import json
from typing import Protocol

from ..models import Reply


class LLM(Protocol):
    name: str

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> Reply: ...


def estimate_tokens(obj) -> int:
    # Roughly four characters per token for English. Good enough for budgets and charts;
    # in production, count with the model's own tokenizer.
    text = obj if isinstance(obj, str) else json.dumps(obj, default=str)
    return max(1, len(text) // 4)
