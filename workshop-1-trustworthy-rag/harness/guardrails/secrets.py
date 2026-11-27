# Mask credentials before text is logged or shown. Not wired into a scenario; here for completeness.
import re

SECRET = re.compile(r"(?i)\b(api[_-]?key|password|secret|token)\s*[:=]\s*\S+")


def redact_secrets(text: str) -> str:
    return SECRET.sub(lambda m: m.group(1) + "=[REDACTED]", text)
