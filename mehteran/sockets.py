"""The one entry for the work of every capability: make() waits for its turn, asks policy.py and gives the work to the module of the card's socket.

Such a module has:
- ready(card, home): why the part cannot work yet, or None.
- live(card, home, abort): the card as the part itself says it is now: where it runs and what it costs.
- run(card, prompt, shape, stem, home, abort, timeout, tell, picture, small): does the work and gives the file, <stem>.<ext>. tell(text) shows a
  line; picture is a file to start from; small asks for a small result. A failure is a ValueError or a RuntimeError, a stop an InterruptedError.
- check(connect, workflow, provides), when a user's card may have the socket: a CardError, or what the part reads.
An agent has a socket too (AGENTS), but it is not called here: it works as a model does (nodes.ask_model). verify() tries both kinds.
Work that is not known to run elsewhere needs the memory of this computer: one at a time in this process, over all the sockets.
"""

from __future__ import annotations

import contextlib
import tempfile
import threading
from pathlib import Path

from . import agents, artifacts, cards, comfyui, images, policy
from .i18n import t
from .request import Request

SOCKETS = {"builtin": images, "comfyui": comfyui}
AGENTS = {"acp": agents}
_MEMORY = threading.Lock()


@contextlib.contextmanager
def _turn(card: cards.Card, abort, emit):
    if card.runs == "cloud":
        yield
        return
    if not _MEMORY.acquire(blocking=False):
        emit("progress", text=t("card_waits", name=card.name))
        emit("waiting", on=True)
        try:
            while not _MEMORY.acquire(timeout=0.1):
                if abort.is_set():
                    raise InterruptedError()
        finally:
            emit("waiting", on=False)
    try:
        if abort.is_set():
            raise InterruptedError()
        yield
    finally:
        _MEMORY.release()


def _refusal(request: Request, card: cards.Card, live: cards.Card, home: Path) -> str | None:
    """Why the work does not start. policy.py speaks for the request. And the trial is the only place where the user agrees to work that may cost
    money or leave this computer: what the part says now (live) must be free and here, or exactly what the trial of a user's card found."""
    refused, now = policy.check(request, live, home), (live.runs, live.cost)
    if card.trust == "builtin" or now == ("local", "free") or (card.trust == "verified" and now == (card.runs, card.cost)):
        return refused
    if card.trust == "verified" and cards.changed(card, home):
        return t("card_changed", name=card.name)
    return refused or t("card_try_first", name=card.name)


def make(request: Request, card: cards.Card, prompt: str, shape: str, folder: Path, name: str, home: Path, abort, emit=None,
         picture: Path | None = None) -> artifacts.Artifact:
    """Makes one file, folder/<name>.<ext>. A refusal is an ImageError. emit(kind, **data) gets "progress" (text), "waiting" (on: whether it waits
    for the memory, which other work has) and "artifact" (artifact).
    request.timeout limits work on this computer from its start, without the wait for another one."""
    emit = emit or (lambda kind, **data: None)
    with _turn(card, abort, emit):
        part = SOCKETS[card.socket]
        if refused := _refusal(request, card, part.live(card, home, abort), home):
            raise images.ImageError(refused)
        folder.mkdir(parents=True, exist_ok=True)
        path = part.run(card, prompt, shape, folder / name, home, abort, request.timeout, lambda text: emit("progress", text=text), picture, False)
    kind, mime = artifacts.kind_of(path.name)
    artifact = artifacts.Artifact(kind, path, mime, card.id, request.privacy)
    emit("artifact", artifact=artifact)
    return artifact


def verify(card_id: str, home: Path, abort, emit=None, allow_paid: bool = False, timeout: float = 1200.0,
           command: list | None = None) -> dict:
    """The trial of a user's card: one small result, which is thrown away. Then the card is "verified", and where it runs and what it costs are
    known. allow_paid: the user agreed that the trial may cost money. command: the one of an agent that the user agreed to start. Gives the card's entry of cards.overview()."""
    emit = emit or (lambda kind, **data: None)
    mark = cards.mark(card_id, home)  # first: a file that changes from here on does not count as tried
    card = cards.find(card_id, home)
    if card is None:
        raise cards.CardError(cards.problem(card_id, home))
    if card.kind == "agent":
        if refused := policy.check(Request(allow_paid=frozenset({card_id} if allow_paid else ())), card):
            raise cards.CardError(refused)
        if command is not None and command != card.connect["command"]:  # it changed after the question
            raise cards.CardError(t("agent_command_changed", name=card.name))
        AGENTS[card.socket].verify(card, home, abort, lambda text: emit("progress", text=text), timeout)
        return next(entry for entry in cards.overview(home) if entry["id"] == card_id)
    part = SOCKETS[card.socket]
    with _turn(card, abort, emit), tempfile.TemporaryDirectory(prefix="mehteran-card-") as tmp:
        now = part.live(card, home, abort)
        if refused := policy.check(Request(allow_paid=frozenset({card_id} if allow_paid else ())), now):
            raise images.ImageError(refused)
        picture = None
        if "image" in card.reads:
            picture = Path(tmp) / "start.png"
            picture.write_bytes(images.sample())
        part.run(card, "A red apple on a white table", "square", Path(tmp) / "trial", home, abort, timeout,
                 lambda text: emit("progress", text=text), picture, True)
    cards.tried(home, card_id, mark, now.runs, now.cost)
    return next(entry for entry in cards.overview(home) if entry["id"] == card_id)
