# lookup_ip_reputation: a frozen threat list. Look addresses up; never connect to them.
import csv

from langchain.tools import ToolRuntime, tool

from ..models import ReputationArgs, ToolResult
from ..paths import REPUTATION_PATH
from .common import finish

# The threat list, loaded once: {ip: {"ip": ..., "score": ..., "lists": ...}}
with open(REPUTATION_PATH, encoding="utf-8") as f:
    REPUTATION = {row["ip"]: row for row in csv.DictReader(f)}


@tool(args_schema=ReputationArgs, response_format="content_and_artifact")
def lookup_ip_reputation(ip: str, runtime: ToolRuntime):
    """Look up an IP address on the threat-intelligence lists we hold. Look it up only: never connect to it."""
    run = runtime.context
    result = lookup(run, ip)
    return finish(run, "lookup_ip_reputation", result)


def lookup(run, ip) -> ToolResult:
    if "reputation_timeout" in run.faults:
        return ToolResult(status="error", reason="reputation service did not answer within 2.0s")

    row = REPUTATION.get(ip)
    if row is None:
        return ToolResult(status="empty", data={"ip": ip},
                          reason="not on any list we hold. That is not the same as safe.")

    lists = row["lists"].replace(";", ", ")
    return ToolResult(status="ok", data={**row, "text": f"{ip}: score {row['score']}, on {lists}"})
