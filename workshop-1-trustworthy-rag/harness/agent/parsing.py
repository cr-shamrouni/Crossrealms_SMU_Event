# Turning the model's final text into an Answer. Malformed output is reported, never guessed at.
import json
import re

from pydantic import ValidationError

from ..models import Answer


def parse_answer(content) -> tuple[Answer, bool]:
    """Returns (answer, parsed). parsed=False means the reply was not the JSON object requested."""
    if not content:
        return Answer(status="answered", answer=""), False
    match = re.search(r"\{.*\}", content, re.S)
    if match:
        try:
            return Answer(**json.loads(match.group(0))), True
        except (json.JSONDecodeError, ValidationError, TypeError):
            pass
    return Answer(status="answered", answer=content.strip()), False
