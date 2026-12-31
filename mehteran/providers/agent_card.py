"""An agent that the user added with a card (mehteran/agents.py): any program that speaks the Agent Client Protocol (acp.py).

Nothing here is about one product. What the agent can do is what its trial found, and it stands in the provider's settings (spec, made by
agents.specs): the command, the version, the mode that a new session starts in, and the access levels.
- Every call goes over the protocol, a workflow call too: such a call has no folder and no tools, as a chat with access "chat".
- It gets no API key of a billed account, no connections (the protocol has no common mark for a call to Mehteran's own tools, so acp.py cannot
  tell them from others) and no choice of a model: the agent uses the model that it is set to.
- The mode is set before each prompt to the one of the trial, when the agent has modes: only that one was seen to ask first.
"""

from __future__ import annotations

from .base import Adapter


class AgentCard(Adapter):
    billing = "unknown"
    stream_json = True  # the messages of the protocol (toolstream.py)
    only_acp = True

    def __init__(self, spec: dict):
        self.id, self.spec = spec["card"], spec
        self.name, self.vendor, self.program = spec["label"], spec["label"], spec["agent"][0]
        self.chat_access = tuple(spec["access"])
        self.chat_commands, self.chat_manual = spec["commands"], "edit" in spec["access"]
        self.outdated = False  # a call met another version than the one that was tried

    def acp(self, chat: dict) -> dict:
        def other_version() -> None:
            self.outdated = True
        return {"argv": list(self.spec["agent"]), "mode": self.spec["mode"], "effort": "", "card": self.name, "version": self.spec["version"],
                "other_version": other_version, "resume": self.spec["resume"], "system": str(chat.get("system") or "")}
