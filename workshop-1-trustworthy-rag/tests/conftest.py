# Offline tests: a test double stands in for the model. No key, no network.
# The workshop itself (notebooks, app) only ever uses a real model.
import itertools

import pytest
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from harness import ALL_DOCS, Index, parts


@pytest.fixture(scope="session")
def index():
    return Index(ALL_DOCS)


@pytest.fixture(autouse=True)
def reference_labs():
    parts.reset()
    yield
    parts.reset()


class Fake(BaseChatModel):
    """A chat model that replies from a fixed script: one AIMessage per call, the last repeated."""
    replies: list
    calls: int = 0

    @property
    def _llm_type(self):
        return "fake"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        reply = self.replies[min(self.calls, len(self.replies) - 1)]
        self.calls += 1
        if isinstance(reply, Exception):
            raise reply
        return ChatResult(generations=[ChatGeneration(message=reply.model_copy())])


_ids = itertools.count(1)


def tool_call(name, **args):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"c{next(_ids)}"}])


def final(status="answered", answer="An answer.", citations=(), actions=()):
    return tool_call("ModelAnswer", status=status, answer=answer, citations=list(citations),
                     recommended_actions=list(actions))
