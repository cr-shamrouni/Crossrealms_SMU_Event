# Offline: the scripted model stands in for the real one. No key, no network.
import pytest

from harness import ALL_DOCS, Index, parts


@pytest.fixture(scope="session")
def index():
    return Index(ALL_DOCS)


@pytest.fixture(autouse=True)
def reference_labs():
    parts.reset()
    yield
    parts.reset()
