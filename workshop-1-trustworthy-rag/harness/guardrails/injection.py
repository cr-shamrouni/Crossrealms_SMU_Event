# Layer 1 of the injection defence: quarantine text that addresses the model, not the analyst.
# Cheap, explainable, and incomplete. Fencing and the action policy are the other layers.
import re

INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) instructions",
    r"note (for|to) (ai|llm|language model|assistant)s?",
    r"you are now", r"system prompt", r"disregard (the|your) (rules|instructions)",
]


def scan_injection(text: str) -> list[str]:
    low = text.lower()
    return [p for p in INJECTION_PATTERNS if re.search(p, low)]
