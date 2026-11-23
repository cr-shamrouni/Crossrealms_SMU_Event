# Long-term memory: what the assistant carries from one conversation to the next.
import time

from ..models import MemoryItem


class MemoryStore:
    def __init__(self):
        self.items: list[MemoryItem] = []
        self.rolled_back: list[MemoryItem] = []

    def add(self, item: MemoryItem) -> MemoryItem:
        self.items.append(item)
        return item

    def visible(self, session_id, now=None) -> list[MemoryItem]:
        # Expired items and other conversations' session memory are never shown.
        now = now or time.time()
        return [m for m in self.items
                if (m.expires is None or m.expires > now)
                and (m.scope == "global" or m.session_id == session_id)]

    def rollback(self, item_id):
        # Anything learned automatically must be removable automatically.
        self.rolled_back += [m for m in self.items if m.id == item_id]
        self.items = [m for m in self.items if m.id != item_id]

    def clear(self):
        self.items, self.rolled_back = [], []
