"""The limits that a piece of work carries: who started it, for whom, from where, and what it may use at most.

A Request does not change. Work that is given on (a subtask, a fallback) gets its request from narrow(), which may only
take rights away: it never builds a new one. policy.py says what a request may use.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

ORIGINS = ("chat", "run", "schedule", "batch")
PRIVACY = ("", "local")            # each list from the widest to the narrowest,
ACCESS = ("edit", "read", "chat")  # as narrow() reads it


@dataclass(frozen=True)
class Request:
    actor_id: str = "user"      # who started this part of the work
    owner_id: str = "local"     # whose data and permissions it uses
    origin: str = "chat"        # where the whole work began: a subtask of a scheduled run is still "schedule"
    workspace_id: str = ""      # the project
    memory_scopes: frozenset = frozenset({"personal", "project"})
    privacy: str = ""           # "local": nothing leaves this computer
    access: str = "chat"        # the folder: chat (none) < read < edit
    allow_paid: frozenset = frozenset()  # the ids of the paid cards that the user chose by name
    subscriptions: bool = False  # the user lets work that nobody watches use an account of a person
    timeout: float = 1200.0     # seconds for one execution, not for a whole run

    def __post_init__(self):
        # A value that nobody knows would pass every check as the widest one.
        if self.origin not in ORIGINS or self.privacy not in PRIVACY or self.access not in ACCESS or not self.timeout > 0:
            raise ValueError(f"Invalid request: {self}")
        for name in ("memory_scopes", "allow_paid"):  # a set of the caller could still change
            object.__setattr__(self, name, frozenset(getattr(self, name)))

    @property
    def unattended(self) -> bool:
        """Nobody is there to see a question."""
        return self.origin in ("schedule", "batch")

    def narrow(self, **changes) -> Request:
        """The request of a part of this work. ValueError when a change would allow more than this request does."""
        new = replace(self, **changes)
        wider = [name for name in ("owner_id", "origin", "workspace_id") if getattr(new, name) != getattr(self, name)]
        wider += [name for name in ("memory_scopes", "allow_paid") if not getattr(new, name) <= getattr(self, name)]
        wider += [name for name, order in (("privacy", PRIVACY), ("access", ACCESS))
                  if order.index(getattr(new, name)) < order.index(getattr(self, name))]
        wider += [name for name in ("timeout", "subscriptions") if getattr(new, name) > getattr(self, name)]
        if wider:
            raise ValueError("A request cannot be widened: " + ", ".join(wider))
        return new
