# Write policies: what may be remembered, as what, for whom, and for how long.
import time

from ..models import MemoryItem

DAY = 24 * 3600


def naive_write(fact, source, session_id, now=None):
    # Everything is true, everywhere, forever.
    return MemoryItem(fact=fact, source=source, verified=True, scope="global",
                      session_id=session_id, expires=None)


# Live-coded by the instructor. Reference version.
def memory_write_policy(fact, source, session_id, now=None):
    now = now or time.time()
    if source == "tool":
        return MemoryItem(fact=fact, source=source, verified=True, scope="global",
                          session_id=session_id, expires=now + 30 * DAY)
    return MemoryItem(fact=fact, source=source, verified=False, scope="session",
                      session_id=session_id, expires=now + DAY)
