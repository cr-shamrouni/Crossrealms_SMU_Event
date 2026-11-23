# lookup_ip_reputation: a frozen threat list. Look addresses up; never connect to them.
import csv
import time
from functools import cache

from ..models import ReputationArgs, ReputationRecord, ToolResult
from ..paths import REPUTATION_PATH


@cache
def load_reputation() -> dict[str, ReputationRecord]:
    # A malformed row fails loudly at load time, not silently at lookup time.
    with open(REPUTATION_PATH, encoding="utf-8") as f:
        return {r.ip: r for r in (ReputationRecord(**row) for row in csv.DictReader(f))}


def lookup_ip_reputation(reg, args: ReputationArgs) -> ToolResult:
    if "reputation_timeout" in reg.faults:
        time.sleep(0.3)
        raise TimeoutError("reputation service did not answer within 2.0s")
    row = load_reputation().get(args.ip)
    if row is None:
        return ToolResult(status="empty", data={"ip": args.ip},
                          reason="not on any list we hold. That is not the same as safe.")
    return ToolResult(status="ok", data={**row.model_dump(),
                      "text": f"{row.ip}: score {row.score}, on {', '.join(row.lists)}"})
