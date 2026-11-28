# Every step of a run, recorded as data. If you cannot see it, you cannot debug it or trust it.
from typing import Literal

from pydantic import BaseModel


class Event(BaseModel):
    kind: Literal["llm", "tool", "guardrail", "memory", "stop"]
    title: str
    detail: dict = {}
    flag: Literal["", "warn", "fail"] = ""     # warn = a guardrail fired, fail = something broke


class Trace(BaseModel):
    events: list[Event] = []

    def add(self, kind, title, flag="", **detail):
        self.events.append(Event(kind=kind, title=title, detail=detail, flag=flag))

    def of(self, kind) -> list[Event]:
        return [e for e in self.events if e.kind == kind]

    @property
    def tokens(self) -> int:
        return sum(e.detail.get("tokens_in", 0) + e.detail.get("tokens_out", 0)
                   for e in self.of("llm"))
