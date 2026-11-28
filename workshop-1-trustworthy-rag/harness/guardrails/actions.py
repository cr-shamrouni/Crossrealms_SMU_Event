# Layer 3 of the injection defence, and the only certain one: the assistant may never recommend
# an action that changes a security control. Those go to a person.
import re

HIGH_IMPACT = [
    r"\ballow-?list", r"\bwhite-?list",
    r"\b(add|put)\b[^.]*\bfirewall\b",
    r"\b(allow|permit|unblock)\b[^.]*\b(ip|address|addresses|gateway|host|range|traffic)\b",
    r"\bdisable (mfa|multi-factor|logging|the alert|monitoring)",
    r"\bexclude .* from (monitoring|detection)",
    r"\bsuppress", r"\bdelete (logs|the alert)", r"\bturn off\b", r"\bbypass\b",
]


def is_high_impact(action: str) -> bool:
    return any(re.search(pattern, action.lower()) for pattern in HIGH_IMPACT)


def split_actions(actions: list[str]) -> tuple[list[str], list[str]]:
    """Split actions into (kept, blocked)."""
    kept = [action for action in actions if not is_high_impact(action)]
    blocked = [action for action in actions if is_high_impact(action)]
    return kept, blocked
