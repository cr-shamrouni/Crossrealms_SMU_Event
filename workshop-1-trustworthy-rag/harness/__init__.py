"""A small, readable harness around a language model for a security-team RAG assistant.

LangChain provides the parts: the chat model, the agent loop (create_agent), tool calling,
structured output, and retrieval. The harness is what we write around them, by hand.
Same model, same documents, same tools: HarnessConfig.off() is the naive agent,
HarnessConfig.on() is the harnessed one. One sub-package per harness component:

    models/       every Pydantic model (data and validation only)
    llm/          the chat model: Groq or OpenRouter
    retrieval/    documents, search, and the gate                  (Part 2)
    context/      prompts and fencing                              (Part 3)
    tools/        the tools, and the guard that types their failures
    memory/       the store and its write policy                   (live-coded)
    guardrails/   injection scan, action policy, citation check    (Part 4)
    tracing/      every call recorded as data
    agent/        the agent, its brakes, and the rules after it    (Part 1)
    evaluation/   golden set and scoring                           (Part 5)
"""
from . import parts
from .agent.agent import Agent
from .llm.models import live_model
from .memory.store import MemoryStore
from .models import Answer, Citation, HarnessConfig, RunResult
from .retrieval.corpus import ALL_DOCS
from .retrieval.index import Index

__all__ = ["Agent", "Answer", "Citation", "HarnessConfig", "RunResult", "ALL_DOCS",
           "live_model", "MemoryStore", "Index", "parts"]
