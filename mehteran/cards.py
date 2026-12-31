"""The identity cards of the parts that Mehteran can use: what a part is, where it runs, what it costs, what it needs.

A card only describes; the module of its socket does the work (sockets.py). A value that is not known is read in the narrowest way
(policy.py): `runs` as cloud, `cost` as paid.

The user's cards are in <data>/configurations/cards/: <id>.json has {name, provides, socket, connect}, and <id>.workflow.json beside it is what
the part runs. A new card needs only these two files. They are read strictly: a file with an unknown field or a wrong value gives no card but a
message, and the other cards still work. An agent's card is one file, <id>.json with {name, kind: "agent", socket, connect}. A card file cannot say where the part runs, what it costs or that it can be trusted: the trial finds
that out (sockets.verify), and card-states.json keeps it with a mark of both files. When one of them changes, it no longer counts.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
import time
from dataclasses import dataclass, field, replace
from pathlib import Path

from .i18n import message_of, t

PROVIDES = {"image.generate": "image", "video.generate": "video"}  # what a user's card may do -> the kind of file that it makes
FIELDS = {"capability": ("name", "provides", "socket", "connect"), "agent": ("name", "kind", "socket", "connect")}
ACCESS = ("chat", "read", "edit")
ID = r"[a-z0-9][a-z0-9-]{0,39}"
WORKFLOW = ".workflow.json"
STATES = "card-states.json"
DEVICES = {"con", "nul", "aux", "prn", *(f"{name}{n}" for name in ("com", "lpt") for n in range(1, 10))}  # names that Windows gives to no file
_lock = threading.Lock()


class CardError(ValueError):
    """A card cannot be read, saved or found; the message is shown to the user."""


@dataclass(frozen=True)
class Card:
    id: str
    kind: str                   # agent | model | capability
    name: str                   # as the user reads it
    socket: str = "builtin"     # how the part is reached
    connect: dict = field(default_factory=dict)  # what the socket needs to find it; never a key
    runs: str = "unknown"       # local | cloud | unknown
    cost: str = "unknown"       # free | subscription | paid | unknown
    needs: dict = field(default_factory=dict)    # {"memory": bytes}
    trust: str = "unverified"   # builtin | verified | unverified
    provides: str = ""          # a capability: image.generate, ...
    makes: str = ""             # the kind of its artifact (artifacts.py)
    reads: tuple = ("text",)    # text, image, audio, video
    version: str = ""           # of an agent, as its trial found it
    access: tuple = ("chat",)   # of an agent: the levels of ACCESS that its trial allows
    agent: dict = field(default_factory=dict)    # what else the trial found out about an agent


def capabilities(home: Path) -> list[Card]:
    """The built-in cards and those of the user that are on and can be read."""
    from . import images  # the owners import this module
    return [*images.CARDS, *(card for card, problem in _users(home).values() if card and not problem and card.kind == "capability")]


def agents(home: Path) -> list[Card]:
    """The user's agents whose file can be read, also those that are off."""
    return [card for card, _ in _users(home).values() if card and card.kind == "agent"]


def find(card_id: str, home: Path) -> Card | None:
    """The card as it is now."""
    from . import images
    card, why = _users(home).get(card_id, (None, None))
    return next((one for one in images.CARDS if one.id == card_id), None if why else card)


def problem(card_id: str, home: Path) -> str:
    """Why find() has no such card: it is not there, it is off, or its file cannot be read."""
    return _users(home).get(card_id, (None, None))[1] or t("card_missing", name=card_id)


def ready(card: Card, home: Path) -> str | None:
    """Why the part cannot work yet (not installed, no key, its server does not answer), or None."""
    from . import sockets
    return sockets.SOCKETS[card.socket].ready(card, home) if find(card.id, home) else problem(card.id, home)


# --- the user's cards --------------------------------------------------------------------------------------------------

def _file(home: Path, card_id: str, end: str = ".json") -> Path:
    return Path(home) / "configurations" / "cards" / (card_id + end)


def reserved(card_id: str) -> bool:
    """Windows cannot have a file of this name, whatever its ending, so no card has this id."""
    return card_id in DEVICES


def _states(home: Path, writing: bool = False) -> dict:
    """writing: a file that is there and cannot be read is a CardError, or the states of the other cards would be lost."""
    path = Path(home) / "configurations" / STATES
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError):
        found = None
    if writing and not isinstance(found, dict):
        raise CardError(t("card_states_unreadable", file=str(path)))
    return {key: value for key, value in found.items() if isinstance(value, dict)} if isinstance(found, dict) else {}


def _files(home: Path, card_id: str) -> tuple:
    """(what is in the card's file, what is in its workflow, a mark that changes when one of them does); None for what cannot be read."""
    found, parsed = hashlib.sha256(), []
    for end in (".json", WORKFLOW):
        try:
            data = _file(home, card_id, end).read_bytes()
        except OSError:
            data = b""
        found.update(len(data).to_bytes(8, "big") + data)
        try:
            parsed.append(json.loads(data))
        except (ValueError, RecursionError):  # RecursionError: nested too deep
            parsed.append(None)
    return (*parsed, found.hexdigest())


def mark(card_id: str, home: Path) -> str:
    return _files(home, card_id)[2]


def _card(card_id: str, data, workflow) -> Card:
    """The card of a user's files, not tried yet. CardError says what is wrong."""
    from . import images, providers, sockets
    if not re.fullmatch(ID, card_id) or reserved(card_id):
        raise CardError(t("card_bad_value", field="id"))
    if card_id in (card.id for card in images.CARDS):
        raise CardError(t("card_id_taken", name=card_id))
    if not isinstance(data, dict):
        raise CardError(t("card_unreadable"))
    kind = "agent" if data.get("kind") == "agent" else "capability"
    if unknown := [key for key in data if key not in FIELDS[kind]]:
        raise CardError(t("card_unknown_field", field=str(unknown[0])[:80]))
    if kind == "agent" and providers.taken(card_id):
        raise CardError(t("card_id_taken", name=card_id))
    name, provides, socket, connect = (data.get(key) for key in FIELDS["capability"])
    known = sockets.AGENTS if kind == "agent" else sockets.SOCKETS
    for key, fits in (("name", isinstance(name, str) and re.fullmatch(r"[^\x00-\x1f\x7f]{1,80}", name) and name.strip()),
                      ("provides", kind == "agent" or isinstance(provides, str) and provides in PROVIDES),
                      ("socket", isinstance(socket, str) and socket in known and socket != "builtin"), ("connect", isinstance(connect, dict))):
        if not fits:
            raise CardError(t("card_bad_value", field=key))
    reads = known[socket].check(connect, workflow, provides)
    if kind == "agent":
        return Card(card_id, kind, name.strip(), socket, connect, reads=reads)
    return Card(card_id, "capability", name.strip(), socket, {**connect, "workflow": workflow}, provides=provides, makes=PROVIDES[provides], reads=reads)


def _users(home: Path) -> dict[str, tuple[Card | None, str | None]]:
    """{id: (the card, why it cannot be used)}. A file that cannot be read has no card."""
    out: dict[str, tuple[Card | None, str | None]] = {}
    folder = _file(home, "").parent
    names = sorted(path.name for path in folder.glob("*.json") if not path.name.endswith(WORKFLOW)) if folder.is_dir() else []
    states = _states(home) if names else {}
    for card_id in (name.removesuffix(".json") for name in names):
        try:
            data, workflow, now = _files(home, card_id)
            card, state = _card(card_id, data, workflow), states.get(card_id) or {}
        except CardError as err:
            out[card_id] = None, message_of(err)
            continue
        if state.get("mark") == now:
            card = replace(card, runs=str(state.get("runs")), cost=str(state.get("cost")), trust="verified")
            if card.kind == "agent":
                found = state.get("agent") if isinstance(state.get("agent"), dict) else {}
                levels = found.get("access") if isinstance(found.get("access"), list) else []
                card = replace(card, version=str(state.get("version") or ""), agent=found, access=tuple(level for level in ACCESS if level == "chat" or level in levels))
        out[card_id] = card, t("card_off", name=card.name) if state.get("off") else None
    return out


def overview(home: Path) -> list[dict]:
    """The user's cards for the page, with those that cannot be used."""
    from . import sockets
    states, out = _states(home), []
    for card_id, (card, why) in _users(home).items():
        state = states.get(card_id) or {}
        broken = card is None
        if broken:
            data = _files(home, card_id)[0]
            card = Card(card_id, "agent" if isinstance(data, dict) and data.get("kind") == "agent" else "capability", card_id, "")
        out.append({"id": card_id, "kind": card.kind, "broken": broken, "name": card.name, "provides": card.provides, "socket": card.socket, "runs": card.runs,
                    "cost": card.cost, "trust": card.trust, "verified": state.get("verified") if card.trust == "verified" else None,
                    **({"command": "" if broken else sockets.AGENTS[card.socket].line(card.connect), "version": card.version, "access": list(card.access), "commands": card.agent.get("commands") is True} if card.kind == "agent" else {}),
                    "on": not state.get("off"), "problem": why, "connect": {key: value for key, value in card.connect.items() if key != "workflow"}})
    return out


def add(home: Path, card_id: str, data: dict, workflow: dict | None = None) -> None:
    """workflow: None for an agent, which has none."""
    with _lock:
        _card(card_id, data, workflow)
        if _file(home, card_id).exists():
            raise CardError(t("card_id_taken", name=card_id))
        _save(home, card_id, data, workflow)


def update(home: Path, card_id: str, data: dict, workflow: dict | None = None) -> None:
    """workflow: without it the one that is there stays."""
    with _lock:
        _known(home, card_id)
        workflow = _files(home, card_id)[1] if workflow is None else workflow
        _card(card_id, data, workflow)
        _save(home, card_id, data, workflow)


def remove(home: Path, card_id: str) -> None:
    with _lock:
        _known(home, card_id)
        _keep(home, card_id, None)  # first: when it fails, the card is still whole
        _file(home, card_id).unlink(missing_ok=True)
        _file(home, card_id, WORKFLOW).unlink(missing_ok=True)


def switch(home: Path, card_id: str, on: bool) -> None:
    with _lock:
        _known(home, card_id)
        _keep(home, card_id, {**(_states(home).get(card_id) or {}), "off": not on})


def tried(home: Path, card_id: str, tried_mark: str, runs: str, cost: str, **found) -> None:
    """A trial made its result: the card counts as verified as long as its files have this mark. found: "version" and "agent" of an agent."""
    with _lock:
        _known(home, card_id)
        _keep(home, card_id, {**(_states(home).get(card_id) or {}), "mark": tried_mark, "runs": runs, "cost": cost, **found,
                              "verified": time.strftime("%Y-%m-%d")})


def changed(card: Card, home: Path) -> bool:
    """The part of a tried card is not any more what its trial found: the card counts as not tried again. False when it is another card
    by now, or none: then nothing changes."""
    with _lock:
        now = find(card.id, home)
        if now is None or now != card:
            return False
        _keep(home, card.id, None)  # it is on, or find() had not given it
        return True


def _known(home: Path, card_id: str) -> None:
    if card_id not in _users(home):  # also: only a name that stands in the folder becomes a path
        raise CardError(t("card_missing", name=card_id))


def _save(home: Path, card_id: str, data: dict, workflow: dict | None) -> None:
    from .connections import _write
    _file(home, card_id).parent.mkdir(parents=True, exist_ok=True)
    if workflow is not None:
        _write(home, f"cards/{card_id}{WORKFLOW}", workflow)
    _write(home, f"cards/{card_id}.json", data)  # last: this file makes the card


def _keep(home: Path, card_id: str, state: dict | None) -> None:
    from .connections import _write
    states = {key: value for key, value in _states(home, writing=True).items() if key != card_id}
    _write(home, STATES, states if state is None else {**states, card_id: state})
