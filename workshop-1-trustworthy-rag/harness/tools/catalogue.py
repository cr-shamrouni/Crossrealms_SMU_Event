# The tools the model may call. LangChain builds each tool's schema from its Pydantic arguments.
from langchain_core.utils.function_calling import convert_to_openai_tool

from .remember import remember
from .reputation import lookup_ip_reputation
from .search import search_runbooks

TOOLS = [search_runbooks, lookup_ip_reputation, remember]


def tool_schemas() -> list[dict]:
    """Everything the model ever sees of the tools: name, description, and argument schema."""
    return [convert_to_openai_tool(tool) for tool in TOOLS]
