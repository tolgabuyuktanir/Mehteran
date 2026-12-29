"""Streaming user input for a Claude Code chat worker."""

import json
import threading
from pathlib import Path

from .claude import events


def message(text: str, uid: str) -> str:
    return json.dumps({"type": "user", "uuid": uid, "session_id": "", "parent_tool_use_id": None,
                       "message": {"role": "user", "content": text}, "client_composed": True,
                       "origin": {"kind": "human"}, "priority": "next"}, ensure_ascii=False) + "\n"


class LiveInput:
    """The server publishes user messages atomically in the call's private inbox."""

    def __init__(self, folder: Path):
        self.folder = folder
        self.ready = folder / "ready"
        self.finished = threading.Event()
        self.sent: set[str] = set()

    def lines(self):
        while True:
            finished = self.finished.is_set()
            for path in sorted(self.folder.glob("*.input")):
                if path.name in self.sent:
                    continue
                self.sent.add(path.name)
                yield path.read_text(encoding="utf-8")
            if finished:
                return
            self.finished.wait(.05)

    def observe(self, line: str) -> None:
        event = next(events(line), {})
        if event.get("type") == "system" and event.get("subtype") == "init" and not self.finished.is_set():
            self.ready.touch()
        if event.get("type") != "result":
            return
        self.close()
        ids = event.get("user_message_uuids")
        if not isinstance(ids, list):
            ids = [event.get("user_message_uuid")]
        for name in self.sent.copy():
            uid = Path(name).stem.partition("-")[2]
            if uid in ids and not event.get("is_error") and event.get("num_turns") != 0:
                (self.folder / f"{uid}.accepted").touch()

    def close(self) -> None:
        self.ready.unlink(missing_ok=True)
        self.finished.set()
