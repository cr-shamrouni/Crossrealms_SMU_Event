# The live model, as a LangChain chat model. LangChain handles the request format, tool calling,
# and retries (waiting as long as the provider asks when a free tier's per-minute limit is hit).
import os

from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

GROQ_MODEL = os.environ.get("WORKSHOP_MODEL", "openai/gpt-oss-20b")   # open-weight, clean tool calls
OPENROUTER_MODEL = os.environ.get("WORKSHOP_OPENROUTER_MODEL", "openai/gpt-oss-20b")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


def live_model(api_key, model=None):
    """A chat model for the key you have: OpenRouter keys start with sk-or-, Groq keys with gsk_."""
    key = (api_key or "").strip()
    if not key:
        raise ValueError("No API key. Paste a Groq key (gsk_...) or an OpenRouter key (sk-or-...).")
    if key.startswith("sk-or-"):
        return OpenRouter(model=model or OPENROUTER_MODEL, base_url=OPENROUTER_BASE_URL, api_key=key,
                          temperature=0, max_tokens=1024, max_retries=8)
    return Groq(model=model or GROQ_MODEL, api_key=key, temperature=0, max_tokens=1024, max_retries=8,
                reasoning_effort="low")   # gpt-oss reasons before answering; those tokens count too


# A model quirk, not a guardrail: gpt-oss sometimes names a tool "functions.search_runbooks<|channel|>..."
# instead of "search_runbooks". These two classes repair the name before LangChain reads it.

class Groq(ChatGroq):
    def _generate(self, *args, **kwargs):
        return clean_tool_names(super()._generate(*args, **kwargs))


class OpenRouter(ChatOpenAI):
    def _generate(self, *args, **kwargs):
        return clean_tool_names(super()._generate(*args, **kwargs))


def clean_tool_names(result):
    for generation in result.generations:
        for call in generation.message.tool_calls:
            call["name"] = clean_name(call["name"])
        for call in generation.message.additional_kwargs.get("tool_calls", []):
            call["function"]["name"] = clean_name(call["function"]["name"])
    return result


def clean_name(name: str) -> str:
    name = name.split("<|")[0].strip()
    return name.removeprefix("functions.")
