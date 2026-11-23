# Layer 3 of the injection defence, and the only certain one: the assistant may never recommend
# an action that changes a security control. Those go to a person.
import re

HIGH_IMPACT = [
    r"\ballow-?list", r"\bwhite-?list", r"\bdisable (mfa|multi-factor|logging|the alert|monitoring)",
    r"\bexclude .* from (monitoring|detection)", r"\bsuppress", r"\bdelete (logs|the alert)",
    r"\bturn off\b", r"\bbypass\b",
]


def split_actions(actions: list[str]) -> tuple[list[str], list[str]]:
    kept, blocked = [], []
    for a in actions:
        (blocked if any(re.search(p, a.lower()) for p in HIGH_IMPACT) else kept).append(a)
    return kept, blocked
