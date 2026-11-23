# A live model on any OpenAI-compatible endpoint. Groq by default: its free tier needs no card.
import json
import os
import time

from ..models import Reply, ToolCall
from .base import estimate_tokens

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = os.environ.get("WORKSHOP_MODEL", "llama-3.3-70b-versatile")


class GroqLLM:
    def __init__(self, api_key=None, model=DEFAULT_MODEL, base_url=GROQ_BASE_URL,
                 temperature=0.0, timeout=60):
        from openai import OpenAI
        self.model, self.temperature = model, temperature
        self.client = OpenAI(api_key=api_key or os.environ.get("GROQ_API_KEY"),
                             base_url=base_url, timeout=timeout, max_retries=3)
        self.name = f"{model} (live)"

    def chat(self, messages, tools=None) -> Reply:
        t0 = time.time()
        kwargs = {"model": self.model, "messages": messages, "temperature": self.temperature}
        if tools:
            kwargs["tools"] = tools
        r = self.client.chat.completions.create(**kwargs)
        m = r.choices[0].message
        calls = []
        for c in m.tool_calls or []:
            try:
                args = json.loads(c.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"_unparseable": c.function.arguments}
            calls.append(ToolCall(id=c.id, name=c.function.name, arguments=args))
        usage = r.usage
        return Reply(content=m.content, tool_calls=calls,
                     tokens_in=usage.prompt_tokens if usage else estimate_tokens(messages),
                     tokens_out=usage.completion_tokens if usage else estimate_tokens(m.content or ""),
                     seconds=round(time.time() - t0, 2))
