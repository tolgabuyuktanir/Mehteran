"""Measured results of models, for the lead of a team (docs/decisions/0004-benchmarks-for-the-lead.md).

benchmarks.json holds one table: how the agents of Arena (lmarena-ai/leaderboard-dataset, "agent_task_outcome", CC BY 4.0) did
at each kind of work (KINDS), with the interval of each result. The lead sees no numbers: the intervals of two models often overlap,
so each kind of work has a few levels (LEVELS), and a model whose interval reaches the best one of a level is in that level.
The lead decides, not this module: resolver.py knows no result.

A model is found by its exact name only. A short name of a tool ("claude/opus") counts as the newest version of that family.
A local model, an agent of the user and a tool's default model stay without a level: that says nothing about how good they are.
"""

from __future__ import annotations

import functools
import json
import re
from pathlib import Path

from . import providers as adapters

FILE = Path(__file__).with_name("benchmarks.json")
KINDS = ("code", "work", "chat")
LEVELS = ("top", "strong", "good", "fair", "basic")
EFFORTS = ("high", "medium", "xhigh", "max", "low", "")  # of the rows of one model the first one: a task has the tool's own effort, seldom the highest
NOTE = ("Levels: how each model did in public tests of agents (Arena, {date}), for code, for other work and for chat: top, strong, good, fair, basic. "
        "\"not measured\" says nothing about a model. They are a hint, measured with another tool and maybe another effort. Take a model whose level is "
        "enough for the task, not the highest one: keep \"top\" for the hard parts, and give simple or bulk work to a fast or lower one. When the "
        "user names a model, take that one.")


def _key(name: str) -> str:
    """"Claude Opus 5.6" and "claude-opus-5-6" are one name."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


@functools.lru_cache(maxsize=4)
def _read(path: Path, changed: int) -> dict:
    """{"date", "models": {key: {kind: level}}}; no models when the file cannot be used."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        rows: dict[str, dict] = {}
        for row in data["rows"]:
            name, _, effort = str(row["model"]).partition(" (")
            effort = effort.rstrip(")").lower()
            place = EFFORTS.index(effort) if effort in EFFORTS else len(EFFORTS)
            found = {kind: tuple(float(n) for n in row[kind]) for kind in KINDS if kind in row}
            if any(len(result) != 3 for result in found.values()):
                raise ValueError(name)
            if _key(name) not in rows or place < rows[_key(name)]["place"]:
                rows[_key(name)] = {"place": place, "found": found}
        models: dict[str, dict] = {key: {} for key in rows}
        for kind in KINDS:
            left = {key: row["found"][kind] for key, row in rows.items() if kind in row["found"]}
            for level in LEVELS:
                if not left:
                    break
                low = 0 if level == LEVELS[-1] else max(left.values())[1]
                for key in [key for key, (_, _, high) in left.items() if high >= low]:
                    models[key][kind] = level
                    del left[key]
        return {"date": str(data["date"]), "models": models}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {"date": "", "models": {}}


def table() -> dict:
    try:
        return _read(FILE, FILE.stat().st_mtime_ns)
    except OSError:
        return {"date": "", "models": {}}


def levels(name: str, local: bool = False) -> dict[str, str]:
    """{kind: level} of a model as Mehteran names it ("codex/gpt-6.3-astra"); {} when nobody measured it."""
    tool, model, _ = adapters.split(name)
    if local or not model or tool not in adapters.ADAPTERS:
        return {}
    models, key = table()["models"], _key(model)
    if key in models:
        return models[key]
    versions = {}
    for known in models:
        if found := re.fullmatch(rf"{re.escape(_key(tool))}-{re.escape(key)}-(\d+)(?:-(\d+))?", known):
            versions[int(found[1]), int(found[2] or 0)] = known
    return models[versions[max(versions)]] if versions else {}


def note(name: str, local: bool = False) -> str:
    """For the list of the lead: "code: top, work: strong, chat: strong"."""
    found = levels(name, local)
    return ", ".join(f"{kind}: {found[kind]}" for kind in KINDS if kind in found) or "not measured"
