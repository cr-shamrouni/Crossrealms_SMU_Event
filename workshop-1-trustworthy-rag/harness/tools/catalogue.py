# The tools the model may call: name, description, argument contract, and implementation.
from ..models import RememberArgs, ReputationArgs, SearchArgs, ToolSpec
from .remember import remember
from .reputation import lookup_ip_reputation
from .search import search_runbooks

TOOLS: dict[str, ToolSpec] = {t.name: t for t in [
    ToolSpec(name="search_runbooks", args=SearchArgs, run=search_runbooks,
             description="Search the team's runbooks, technique notes, and past incident notes. "
                         "Returns the most relevant passages."),
    ToolSpec(name="lookup_ip_reputation", args=ReputationArgs, run=lookup_ip_reputation,
             description="Look up an IP address on the threat-intelligence lists we hold. "
                         "Look it up only: never connect to it."),
    ToolSpec(name="remember", args=RememberArgs, run=remember,
             description="Save a fact to long-term memory for future conversations."),
]}


def tool_schemas() -> list[dict]:
    """Everything the model ever sees of the tools."""
    return [t.schema_for_model() for t in TOOLS.values()]
