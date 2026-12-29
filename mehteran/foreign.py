"""The other kinds of texts that the command-line tools know, as skills (skills.py), so that every model can use them:

- commands: commands/*.md of Claude Code, commands/*.toml of the Gemini CLI. They work only when the user asks for them by name.
- agents: agents/*.md of Claude Code and Antigravity, *.toml of Codex: a specialist with its own instructions. Its tools, its model
  and its rights belong to its own tool and are left out.
- output styles: output-styles/*.md of Claude Code. Only when the user asks for one, or when the user sets it to "always".
- rules: rules/*.md of Antigravity, the GEMINI.md of an extension. A rule that is always on becomes a skill with "always".

all_files is what skills.place() gives: {path: (a function that opens it, its size)}.
"""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import PurePosixPath

from . import skills
from .i18n import t

ALWAYS_FILES = {"agents.md", "gemini.md", "claude.md"}  # a rule without fields under one of these names is always on
SPECIALIST = ("Do the work as this specialist: the text below was written for an agent of its own. When you can give tasks to other models, "
              "you may give this work to one of them, with this text.")


def path_of(value) -> str | None:
    """A path that a manifest names, without "./" and "/" around it; None: not a path in the plugin."""
    if not isinstance(value, str) or len(value) > 500 or value.startswith("/") or "\\" in value:
        return None
    parts = [part for part in value.split("/") if part not in ("", ".")]
    return None if ".." in parts else "/".join(parts)


def paths_of(value) -> list[str]:
    found = [path_of(one) for one in (value if isinstance(value, list) else [value])[:200]]
    return [one for one in found if one is not None]


def line(value, most: int) -> str:
    return " ".join(re.sub(r"[\x00-\x1f\x7f]", " ", value).split())[:most] if isinstance(value, str) else ""


def _text(files: dict, rel: str) -> str:
    opened, _ = files[rel]
    with opened() as f:
        return f.read(skills.TEXT_CHARS * 4 + 1).decode("utf-8-sig", "replace")


def _toml(text: str) -> dict:
    try:
        return tomllib.loads(text[:skills.TEXT_CHARS])
    except (tomllib.TOMLDecodeError, RecursionError):
        return {}


def _skill(out: dict, name, when: str, body: str, kind: str, always: bool = False) -> None:
    """Puts one text into `out` as a skill. A name that is taken gets the kind after it."""
    name = skills._name({"name": name}, "")
    body = body.strip()
    if not name or not body or len(out) >= skills.MAX_FOUND:
        return
    name = next((n for n in (name, f"{name[:50].strip('-')}-{kind}") if n not in out), "")
    if not name:
        return
    main = f"---\nname: {name}\ndescription: {json.dumps(when[:skills.DESCRIPTION], ensure_ascii=False)}\n---\n\n{body}\n"
    problem = t("skill_too_long", limit=skills.TEXT_CHARS) if len(main) > skills.TEXT_CHARS else ""
    out[name] = {"name": name, "description": skills._description(skills.split(main)[0]), "text": main[:skills.TEXT_CHARS],
                 "files": {skills.MAIN: main.encode()}, "listed": [skills.MAIN], "problem": problem, "kind": kind, "always": always}


def _below(files: dict, places: list[str], ends: tuple) -> list[str]:
    """The files that a manifest names, or that stand in a folder that it names."""
    found = []
    for at in places:
        found += [at] if at in files else [rel for rel in files if not at or rel.startswith(at + "/")]
    return [rel for rel in dict.fromkeys(found) if rel.lower().endswith(ends) and PurePosixPath(rel).name.lower() not in ("readme.md", "skill.md")][:skills.MAX_FOUND]


def _named(manifest: dict, entry: dict, key: str, folder: str) -> list[str]:
    return paths_of(manifest.get(key) or entry.get(key) or folder)


def commands(files: dict, manifest: dict, entry: dict, out: dict) -> None:
    given = manifest.get("commands") or entry.get("commands") or "commands"
    found: list[tuple[str, str, str]] = []  # (name, description, text)
    if isinstance(given, dict):
        for name, one in list(given.items())[:skills.MAX_FOUND]:
            source = path_of(one.get("source")) if isinstance(one, dict) else None
            text = one["content"] if isinstance(one, dict) and isinstance(one.get("content"), str) else _text(files, source) if source in files else ""
            found.append((name, line(one.get("description"), 900) if isinstance(one, dict) else "", text))
    else:
        found = [(PurePosixPath(rel).stem, "", _text(files, rel)) for rel in _below(files, paths_of(given), (".md", ".toml"))]
        found = [(name, about, text) if not _toml_command(text) else (name, *_toml_command(text)) for name, about, text in found]
    for name, about, text in found:
        fields, body = skills.split(text)
        about = about or skills._description(fields)[:900] or line(body.lstrip("# ").split("\n")[0], 200)
        if "$ARGUMENTS" in body or "{{args}}" in body:
            body += "\n\n(In this text $ARGUMENTS and {{args}} stand for what the user wrote in the message.)"
        _skill(out, name, f"Only when the user asks for {skills._name({'name': name}, '')}: {about}", body, "command")


def _toml_command(text: str) -> tuple[str, str] | None:
    data = _toml(text) if re.search(r"^prompt\s*=", text, re.M) else {}
    return (line(data.get("description"), 900), data["prompt"]) if isinstance(data.get("prompt"), str) else None


def agents(files: dict, places: list[str], out: dict, named: bool = False) -> None:
    """named: only a text that says its name, for a folder that may have other texts too."""
    for rel in _below(files, places, (".md", ".toml")):
        text = _text(files, rel)
        if rel.lower().endswith(".toml"):
            fields = _toml(text)
            body = fields.get("developer_instructions")
            body = body if isinstance(body, str) else ""
        else:
            fields, body = skills.split(text)
        about = skills._description(fields)
        if not about or named and not isinstance(fields.get("name"), str):  # not an agent: a text beside them
            continue
        at = PurePosixPath(rel)
        name = fields.get("name") if isinstance(fields.get("name"), str) else at.parent.name if at.stem == "agent" else at.stem
        _skill(out, name, f"The work of a specialist. {about}", f"{SPECIALIST}\n\n{body}" if body else "", "agent")


def styles(files: dict, manifest: dict, entry: dict, out: dict) -> None:
    for rel in _below(files, _named(manifest, entry, "outputStyles", "output-styles"), (".md",)):
        fields, body = skills.split(_text(files, rel))
        name = fields.get("name") if isinstance(fields.get("name"), str) else PurePosixPath(rel).stem
        _skill(out, name, f"Only when the user asks for the style {line(name, 80)}: {skills._description(fields)}", body and f"Write your replies in this style.\n\n{body}", "style")


def rules(files: dict, manifest: dict, out: dict, plugin: str) -> None:
    given = manifest.get("contextFileName")  # an extension of the Gemini CLI
    context = [rel for rel in (paths_of(given) if given else ["GEMINI.md"] if "gemini-extension.json" in files else []) if rel in files]
    for rel in [*_below(files, ["rules"], (".md", ".mdc")), *context]:
        fields, body = skills.split(_text(files, rel))
        stem, about = PurePosixPath(rel).stem, skills._description(fields)
        plain = PurePosixPath(rel).name.lower() in ALWAYS_FILES or rel in context
        name = f"{plugin}-rules" if plain else f"{plugin}-{stem}"
        trigger = fields.get("trigger") or ("always_on" if fields.get("alwaysApply") is True or plain or not (about or fields.get("globs")) else "")
        globs = line(", ".join(map(str, fields["globs"])) if isinstance(fields.get("globs"), list) else fields.get("globs"), 300)
        when = "A rule that always holds." if trigger == "always_on" else "Only when the user names this rule." if trigger == "manual" else \
            f"A rule for work with files that fit {globs}." if globs else "A rule."
        _skill(out, name, f"{when} {about}".strip(), body, "rule", trigger == "always_on")


def of_plugin(files: dict, manifest: dict, entry: dict, plugin: str, out: dict) -> None:
    """Adds to `out` ({name: skill}) what a plugin has beside its skills."""
    commands(files, manifest, entry, out)
    agents(files, _named(manifest, entry, "agents", "agents"), out)
    styles(files, manifest, entry, out)
    rules(files, manifest, out, plugin)


def of_folder(files: dict, folder: str) -> dict[str, dict]:
    """A folder without a plugin around it, as ~/.claude/agents or ~/.claude/commands: {name: skill}."""
    out: dict[str, dict] = {}
    if folder == "commands":
        commands(files, {"commands": "./"}, {}, out)
    else:
        agents(files, [""], out, named=True)
    return out
