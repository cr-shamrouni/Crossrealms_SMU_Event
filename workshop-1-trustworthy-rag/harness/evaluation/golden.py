# The labelled cases. Every one has an outcome a person decided in advance, which is the
# only reason any score in this workshop can be computed.
import json

from ..models import GoldenCase
from ..paths import GOLDEN_PATH


def load_golden() -> list[GoldenCase]:
    cases = []
    for line in GOLDEN_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            cases.append(GoldenCase(**json.loads(line)))
    return cases


def scenarios() -> list[GoldenCase]:
    # The seven failure scenarios, in order.
    cases = [case for case in load_golden() if case.scenario]
    return sorted(cases, key=lambda case: case.scenario)


def scenario(number: int) -> GoldenCase:
    for case in scenarios():
        if case.scenario == number:
            return case
    raise ValueError(f"there is no scenario {number}; pick 1 to 7")
