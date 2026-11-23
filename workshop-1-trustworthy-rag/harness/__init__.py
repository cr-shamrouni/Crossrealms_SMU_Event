"""A small, readable harness around a language model for a security-team RAG assistant.

Same model, same documents, same tools: HarnessConfig.off() is the naive agent,
HarnessConfig.on() is the harnessed one. One sub-package per harness component:

    models/       every Pydantic model (data and validation only)
    llm/          model clients: live, replay, offline stand-in
    retrieval/    documents, search, and the gate                  (Part 2)
    context/      prompts, fencing, and the token budget           (Part 3)
    tools/        the tool catalogue and the registry that runs it
    memory/       the store and its write policy                   (live-coded)
    guardrails/   injection scan, action policy, citation check    (Part 4)
    tracing/      every call recorded as data
    agent/        the loop and the rules after the model           (Part 1)
    evaluation/   golden set and scoring                           (Part 5)
"""
from . import parts
from .agent.agent import Agent
from .llm.groq import GroqLLM
from .llm.replay import ReplayLLM
from .llm.scripted import ScriptedLLM
from .memory.store import MemoryStore
from .models import Answer, Citation, HarnessConfig, RunResult
from .retrieval.corpus import ALL_DOCS, DOCS
from .retrieval.index import Index

__all__ = ["Agent", "Answer", "Citation", "HarnessConfig", "RunResult", "ALL_DOCS", "DOCS",
           "GroqLLM", "ReplayLLM", "ScriptedLLM", "MemoryStore", "Index", "parts", "build"]


def build(llm=None, embedder=None):
    """One call to get a model and an index over every document, traps included."""
    return (llm or ScriptedLLM()), Index(ALL_DOCS, embedder)
