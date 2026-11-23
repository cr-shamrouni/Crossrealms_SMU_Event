# Records live replies to disk, then plays them back, so the demo survives bad Wi-Fi.
import hashlib
import json
from pathlib import Path

from ..models import Reply
from ..paths import REPLAY_DIR


class ReplayMiss(RuntimeError):
    pass


class ReplayLLM:
    def __init__(self, inner=None, mode="auto", folder=REPLAY_DIR):
        self.inner, self.mode, self.folder = inner, mode, Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.name = f"replay ({mode})"

    def _path(self, messages, tools):
        # The key is the whole conversation, so a recording replays only the exact same run.
        key = json.dumps({"m": messages, "t": tools}, sort_keys=True, default=str)
        return self.folder / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".json")

    def chat(self, messages, tools=None) -> Reply:
        path = self._path(messages, tools)
        if self.mode in ("replay", "auto") and path.exists():
            return Reply.model_validate_json(path.read_text(encoding="utf-8"))
        if self.mode == "replay" or self.inner is None:
            raise ReplayMiss("No recording for this exact conversation. Record it first.")
        reply = self.inner.chat(messages, tools)
        path.write_text(reply.model_dump_json(indent=1), encoding="utf-8")
        return reply
