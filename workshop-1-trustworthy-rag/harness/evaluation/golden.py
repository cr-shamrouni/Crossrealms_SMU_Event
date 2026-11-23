# The labelled cases. Every one has an outcome a person decided in advance, which is the
# only reason any score in this workshop can be computed.
import json

from ..models import GoldenCase
from ..paths import GOLDEN_PATH


def load_golden(path=GOLDEN_PATH) -> list[GoldenCase]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [GoldenCase(**json.loads(line)) for line in lines if line.strip()]


def scenarios(path=GOLDEN_PATH) -> list[GoldenCase]:
    return sorted((c for c in load_golden(path) if c.scenario), key=lambda c: c.scenario)


def scenario(n: int) -> GoldenCase:
    return next(c for c in scenarios() if c.scenario == n)
