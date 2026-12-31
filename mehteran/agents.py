"""The cards of the agents and the models. card() makes that of a tool of Mehteran's own and of a command of the settings file. The rest is about
the agents that the user adds with a card (cards.py): programs that speak the Agent Client Protocol, started by their command.

A card file is {"name", "kind": "agent", "socket": "acp", "connect": {"command": ["program", "argument", ...]}}. A new agent needs only that file.
Where an agent sends the text and what it costs, no protocol tells: `runs` and `cost` stay "unknown", so it works only where the user named it,
never for a local-only request, `auto` or a task that another model gives.

The trial (verify) is the one place where the user agrees to start the program, and refusal() is asked before each use:
- An agent that was not tried works nowhere. Another command or another version of the agent counts as not tried.
- It gets a folder only when the trial saw it ask before it changed a file, keep to the refusal, and run no command without a question;
  commands only when it also asked before a command. Else it only chats.
The program itself runs with the user's rights: a trial shows how the agent behaves, it does not lock it in.
"""

from __future__ import annotations

import os
import shlex
import subprocess
import tempfile
import threading
from dataclasses import replace
from pathlib import Path

from . import cards, livelog, policy, providers
from .i18n import t
from .providers import acp
from .providers.base import guarded_env, without_secrets
from .request import Request

ARGUMENTS, ARGUMENT_CHARS = 40, 1000
CONTEXT = 128_000  # tokens; the protocol does not tell
CONCURRENCY = 2
COST = {"local": "free", "free": "subscription", "subscription": "subscription", "api_key": "paid"}  # an adapter's billing; "free": an account of a person too


def access(spec: dict) -> tuple:
    """The access levels that a provider offers in a chat. A model that is no tool of its own works with Mehteran's agent."""
    from . import local_agent  # it imports the chat's modules
    adapter = providers.adapter_of(spec)
    return ("chat",) if adapter is None else tuple(adapter.chat_access) if adapter.cli else local_agent.CARD.access


def calls_tools(name: str, spec: dict) -> bool:
    """False for a local model that cannot call tools: it only chats, without a folder and without connections."""
    if spec.get("api") != "ollama":
        return True
    from . import ollama
    return ollama.can_use_tools(providers.split(name)[1] or spec.get("model") or "")


def card(name: str, spec: dict, local: bool, billing: str = "", folder: bool = False) -> cards.Card:
    """The card of a model as a workflow or a chat names it ("tool/model@effort"), which is no agent of the user. local: it runs on this computer and
    sends nothing on. billing: what a call uses now, where that matters. folder: the work has one, so the model must call tools."""
    provider, adapter = providers.split(name)[0], providers.adapter_of(spec)
    runs = "local" if local else "cloud"
    if adapter is None:  # a command of config.toml: nobody but the user knows its account
        return cards.Card(provider, "agent", provider, runs=runs, trust="builtin", access=access(spec))
    found = cards.Card(provider, "agent" if adapter.cli else "model", f"{adapter.name} ({name})", runs=runs,
                       cost=COST[billing or adapter.billing], trust="builtin", access=access(spec))
    return replace(found, access=("chat",)) if folder and not calls_tools(name, spec) else found


def check(connect: dict, workflow, provides) -> tuple:
    """The `connect` of a card's file: a CardError when it is not a command."""
    command = connect.get("command")
    if [*connect] != ["command"] or not isinstance(command, list) or not 0 < len(command) <= ARGUMENTS or not all(
            isinstance(part, str) and len(part) <= ARGUMENT_CHARS and part.isprintable() for part in command) or not command[0].strip():
        raise cards.CardError(t("agent_bad_command"))
    if any(livelog.SECRET.search(part) for part in command):
        raise cards.CardError(t("agent_command_secret"))
    return ("text",)


def line(connect: dict) -> str:
    """The command as the user writes it (web.App._command reads it)."""
    return subprocess.list2cmdline(connect["command"]) if os.name == "nt" else shlex.join(connect["command"])


def spec(card: cards.Card) -> dict:
    """The settings of an agent as a provider (settings.provider_config)."""
    return {"adapter": "agent-card", "card": card.id, "label": card.name, "agent": list(card.connect["command"]), "version": card.version,
            "tried": card.trust == "verified", "access": list(card.access), "commands": card.agent.get("commands") is True,
            "mode": str(card.agent.get("mode") or ""), "resume": card.agent.get("resume") is True,
            "models": [], "efforts": [], "model": "", "concurrency": CONCURRENCY, "context": CONTEXT}


def specs(home: Path) -> dict[str, dict]:
    """Also those that are off or not tried: refusal() says so when a workflow names one."""
    return {card.id: spec(card) for card in cards.agents(home)}


def stamp(home: Path) -> tuple:
    """Changes when a card or the result of a trial does."""
    folder, out = Path(home) / "configurations", []
    for path in (folder / cards.STATES, *sorted((folder / "cards").glob("*.json"))):
        try:
            found = path.stat()
        except OSError:
            continue
        out.append((path.name, found.st_mtime_ns, found.st_size))
    return tuple(out)


def current(name: str, home: Path) -> dict:
    """Right before a call: the settings of the agent as its card is now. ValueError with the reason when it cannot work any more."""
    card = cards.find(name, home)
    if problem := _untried(name, card, home):
        raise ValueError(problem)
    return spec(card)


def refusal(name: str, request: Request, home: Path) -> str | None:
    """Why this agent of the user may not do the work of the request, by its card as it is now, or None."""
    card = cards.find(name, home)
    return _untried(name, card, home) or policy.check(request, card)


def _untried(name: str, card: cards.Card | None, home: Path) -> str | None:
    if card is None:
        return cards.problem(name, home)
    return None if card.trust == "verified" else t("agent_try_first", name=card.name)


def outdated(name: str, home: Path) -> None:
    """The agent has another version than the one that was tried, or it did not ask as it did then."""
    card = cards.find(name, home)
    if card is not None:
        cards.changed(card, home)


def verify(card: cards.Card, home: Path, abort: threading.Event, tell, timeout: float) -> None:
    """The trial: starts the agent in an empty folder of its own. Raises RuntimeError when it does not answer."""
    from . import paths
    from .common import tools
    from .common.system import resolve
    tools.extend_path(paths.REPO)
    mark = cards.mark(card.id, home)  # first: a file that changes from here on does not count as tried
    if cards.find(card.id, home) != card:
        raise cards.CardError(t("card_missing", name=card.id))
    # ignore_cleanup_errors: on Windows a folder still in use cannot be removed; that must not hide the result
    with tempfile.TemporaryDirectory(prefix="mehteran-agent-", ignore_cleanup_errors=True) as tmp:
        try:
            found = acp.probe(resolve(list(card.connect["command"])), without_secrets(guarded_env((), False)), Path(tmp).resolve(), card.name, abort, tell, timeout)
        except InterruptedError:  # an OSError too: the user stopped it
            raise
        except OSError as e:
            raise RuntimeError(t("command_not_found", command=card.connect["command"][0]) if isinstance(e, FileNotFoundError)
                               else f"{card.connect['command'][0]}: {e.strerror or type(e).__name__}") from None
    version = found.pop("version")
    cards.tried(home, card.id, mark, "unknown", "unknown", version=version, agent=found)
