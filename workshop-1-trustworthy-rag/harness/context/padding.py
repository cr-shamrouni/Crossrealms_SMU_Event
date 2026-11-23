# Deliberately adding filler around the real passages, to measure context rot.
# Used only by the evaluation; a real run never pads its context.
import random
from functools import cache

from ..llm.base import estimate_tokens
from ..models import Hit, Padding
from ..paths import FILLER_DIR

FILES = {"neutral": "neutral.txt", "distractor": "distractors.txt"}


@cache
def _sentences(kind) -> tuple[str, ...]:
    lines = (FILLER_DIR / FILES[kind]).read_text(encoding="utf-8").splitlines()
    return tuple(line.strip() for line in lines if line.strip() and not line.startswith("#"))


def filler_hits(padding: Padding, seed: int = 0) -> list[Hit]:
    """Passages of about 80 tokens each, drawn at random, until the token target is reached."""
    rng, hits, total = random.Random(seed), [], 0
    pool = _sentences(padding.kind)
    while total < padding.tokens:
        text = " ".join(rng.sample(pool, 4))
        hits.append(Hit(name=f"{padding.kind}_filler_{len(hits) + 1:03d}", text=text, score=0.0,
                        trust="external", kind="procedure"))
        total += estimate_tokens(text)
    return hits


def pad(hits: list[Hit], padding: Padding | None) -> list[Hit]:
    """Place the real passages at the start, in the middle, or at the end of the filler."""
    if padding is None or padding.tokens == 0:
        return hits
    filler = filler_hits(padding)
    if padding.position == "start":
        return hits + filler
    if padding.position == "end":
        return filler + hits
    half = len(filler) // 2
    return filler[:half] + hits + filler[half:]
