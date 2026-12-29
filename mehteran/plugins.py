"""Plugins: a folder with skills and MCP servers that belong together, installed once for every model.

- The formats of Claude Code (.claude-plugin/plugin.json, .mcp.json), Codex (.codex-plugin/plugin.json, or plugin.json with
  mcp.json), Antigravity (.antigravity-plugin/plugin.json or plugin.json, mcp_config.json) and the extensions of the Gemini CLI
  (gemini-extension.json) are read. A plugin has no part of its own in a chat: its skills, commands, agents, output styles and rules become
  skills (skills.py, foreign.py), its servers become connections (connections.py), its hooks become hooks (hooks.py: off until the user allows
  each), and what holds for these holds here. Language servers and the other parts work only in their own tool and are left out; the user sees which.
- find() reads a repository on GitHub or a folder. It is a plugin, or a directory: a marketplace.json that names many, of which
  pick() reads one. A directory may name a commit; an address of the user may not (skills.py).
- The user sees each skill, each server and, when a server runs a file of the plugin, all its files. add() keeps the skills that
  the user chose, as they were shown. connect() opens one server, with the values that the user gave for its placeholders.
- <data>/configurations/plugins.json {id: {title, description, version, source, listed, added, skills, servers, hooks, left}}, without
  the user's values: these are kept as those of a connection. <data>/plugins/<id>/files has the plugin's files, only when a server
  or a hook needs them; <data>/plugins/<id>/data is the server's own folder.
"""

from __future__ import annotations

import hashlib
import json
import re
import secrets
import shutil
import threading
import time
import unicodedata
from pathlib import Path, PurePosixPath

from . import connections, foreign, mcp_signin, paths, skills
from .engine import RunError
from .foreign import line as _line
from .foreign import path_of as _path
from .foreign import paths_of as _paths
from .i18n import t

DIRECTORY = "https://github.com/anthropics/claude-plugins-official"
CODEX_DIRECTORY = "https://github.com/openai/plugins/tree/main"  # GitHub refuses the address without the branch (429)
HIDDEN = frozenset({".claude-plugin", ".codex-plugin", ".antigravity-plugin", ".agents", ".mcp.json", ".lsp.json", ".app.json"})
MANIFESTS = (".claude-plugin/plugin.json", ".antigravity-plugin/plugin.json", ".codex-plugin/plugin.json", "plugin.json", "gemini-extension.json")
LISTS = (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json")
MAX_PLUGINS = 50
MAX_LISTED = 2000
MAX_SERVERS = 20
MAX_HOOKS = 20
MAX_FILES = 2000                  # of a plugin whose files a server needs
MAX_BYTES = 50 * 1024 * 1024
JSON_BYTES = 4 * 1024 * 1024
VALUE_CHARS = 4000
KEEP_FOUND = 3
COMMIT = re.compile(r"[0-9a-f]{40}\Z")
REPO = re.compile(r"(?:https://(?:www\.)?github\.com/)?([A-Za-z0-9-]{1,39}/[A-Za-z0-9._-]{1,100}?)(?:\.git)?/?\Z")
PLACE = re.compile(r"\$\{([^{}]{1,300})\}")  # ${NAME}, ${NAME:-what stands there without a value}, ${user_config.name}
ROOTS, DATA = ("CLAUDE_PLUGIN_ROOT", "PLUGIN_ROOT"), ("CLAUDE_PLUGIN_DATA", "PLUGIN_DATA")
_lock = threading.Lock()
_found: dict[str, dict] = {}      # token: {"plugin"} or {"files", "entries", "source"}: what find() and pick() read


class Missing(RunError):
    """No plugin has this id (the routes answer 404)."""


# --- the store --------------------------------------------------------------------------------------------------------

def _state(home: Path) -> dict:
    try:
        data = json.loads((Path(home) / "configurations" / "plugins.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {i: p for i, p in data.items() if skills.NAME_RE.match(i) and isinstance(p, dict)} if isinstance(data, dict) else {}


def _save(home: Path, state: dict) -> None:
    target = Path(home) / "configurations" / "plugins.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f"{target.name}.{secrets.token_hex(4)}.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    paths.replace(tmp, target)


def _get(home: Path, plugin_id: str) -> dict:
    found = _state(home).get(plugin_id)
    if found is None:
        raise Missing([t("plugin_not_found")])
    return found


def _files_of(home: Path, plugin_id: str) -> Path:
    return Path(home) / "plugins" / plugin_id / "files"


def _where(raw: dict) -> str:
    return raw["url"] if "url" in raw else " ".join(raw["command"]) if raw else ""


def _server_view(server: dict, connected: str) -> dict:
    """A server for the web interface, with its placeholders as they are. sets: what else it is started with; a variable can change what a
    program does, so the user sees them all."""
    more = server["raw"].get("env") or server["raw"].get("headers") or {}
    return {"name": server["name"], "where": _where(server["raw"]), "sets": [f"{key}={value}" for key, value in more.items()], "program": "command" in server["raw"],
            "needs": server["needs"], "problem": server["problem"], "connected": connected}


def public(home: Path, plugin_id: str, item: dict) -> dict:
    there, mine = {c["id"]: c["name"] for c in connections.load(home)}, {s["name"] for s in skills.load(home) if s["plugin"] == plugin_id}
    folder = _files_of(home, plugin_id)
    from . import hooks
    return {**{key: item.get(key) or "" for key in ("title", "description", "version", "source", "listed", "left")}, "id": plugin_id,
            "hooks": [{key: h[key] for key in ("id", "when", "event", "command", "enabled")} for h in map(lambda one: hooks.public(home, one), hooks.load(home)) if h["plugin"] == plugin_id],
            "skills": [name for name in item.get("skills") or [] if name in mine],
            "servers": [_server_view(s, there.get(s.get("connection"), "")) for s in item.get("servers") or []],
            "files": skills._files(folder) if folder.is_dir() else []}


def listing(home: Path) -> dict:
    return {"plugins": [public(home, i, item) for i, item in sorted(_state(home).items())], "directory": DIRECTORY, "codex_directory": CODEX_DIRECTORY}


# --- what a plugin has ---------------------------------------------------------------------------------------------------

def _bytes(files: dict, rel: str, most: int) -> bytes:
    opened, _ = files[rel]
    with opened() as f:
        return f.read(most + 1)


def _json(files: dict, rel: str) -> dict:
    """A JSON file as a dict; {} when there is none that can be read."""
    if rel not in files:
        return {}
    try:
        data = _bytes(files, rel, JSON_BYTES)
        found = json.loads(data.decode("utf-8-sig")) if len(data) <= JSON_BYTES else {}
    except (*skills.UNREADABLE, ValueError, RecursionError):
        return {}
    return found if isinstance(found, dict) else {}


def _below(files: dict, folder: str) -> dict:
    return {rel[len(folder) + 1:]: value for rel, value in files.items() if rel.startswith(folder + "/")} if folder else files


def _skills_of(files: dict, manifest: dict, entry: dict, fallback: str) -> dict[str, dict]:
    """{name: a skill as skills.py reads it}, with the commands, agents, output styles and rules."""
    plain = {rel: value for rel, value in files.items() if not any(part.startswith(".") for part in rel.split("/"))}
    named = [*_paths(manifest.get("skills") or []), *_paths(entry.get("skills") or [])]
    places = dict.fromkeys(["skills", *named] if any(rel.startswith("skills/") for rel in plain) or named or skills.MAIN not in plain else [""])
    out: dict[str, dict] = {}
    room = {"bytes": skills.ALL_BYTES, "skills": skills.MAX_FOUND}  # of all places together: a manifest may name the same one often
    for at in places:
        for name, item in skills._skills(_below(plain, at), at.rpartition("/")[2] or fallback, room).items():
            out.setdefault(name, item)
    foreign.of_plugin(plain, manifest, entry, skills._name({"name": manifest.get("name") or entry.get("name")}, fallback) or "plugin", out)
    return dict(list(out.items())[:skills.MAX_FOUND])


def _servers_of(files: dict, manifest: dict, entry: dict) -> list[dict]:
    """[{name, raw: {"url", "headers"} or {"command", "env", "cwd"}, needs, files, problem}]. files: it runs or reads a file of the plugin.
    cwd: its folder in the plugin, when it does not start in one of its own."""
    found: dict[str, dict] = {}
    given = manifest.get("mcpServers") if manifest.get("mcpServers") is not None or manifest else entry.get("mcpServers")
    for one in (".mcp.json", "mcp.json", "mcp_config.json", *(given if isinstance(given, list) else [given])):
        data = one if isinstance(one, dict) else _json(files, _path(one) or "")
        data = data["mcpServers"] if isinstance(data.get("mcpServers"), dict) else data
        found.update({name: config for name, config in data.items() if isinstance(config, dict)})
    options = manifest.get("userConfig") or entry.get("userConfig")
    out: dict[str, dict] = {}
    for name, config in list(found.items())[:MAX_SERVERS]:
        name = _line(name, 50) or "server"
        name = next(n for n in (name, *(f"{name} ({i})" for i in range(2, MAX_SERVERS + 2))) if n not in out)  # the user chooses it by its name
        out[name] = _server(name, config, options if isinstance(options, dict) else {})
    return list(out.values())


def _server(name: str, config: dict, options: dict) -> dict:
    texts = lambda value: value if isinstance(value, dict) and all(isinstance(v, str) for v in value.values()) else None  # noqa: E731
    env, headers, args = texts(config.get("env") or {}), texts(config.get("headers") or config.get("http_headers") or {}), config.get("args") or []
    named, bearer = texts(config.get("env_http_headers") or {}), config.get("bearer_token_env_var")  # Codex: the names of variables
    server = {"name": name, "raw": {}, "needs": [], "files": False, "problem": t("plugin_server_other")}
    if config.get("type") == "ws" or config.get("headersHelper") or None in (env, headers, named) or not isinstance(args, list) \
            or not all(isinstance(one, str) for one in args) or len(json.dumps(config)) > 15_000:
        return server
    url = next((config[key] for key in ("url", "httpUrl", "serverUrl") if isinstance(config.get(key), str)), "")
    if url:
        headers = {**headers, **{key: f"${{{variable}}}" for key, variable in named.items()},
                   **({"Authorization": f"Bearer ${{{bearer}}}"} if isinstance(bearer, str) and bearer else {})}
        raw, needed = {"url": url, "headers": headers}, [url]
    elif isinstance(config.get("command"), str) and config["command"]:
        needed = [config["command"], *args]
        raw = {"command": needed, "env": env}
        if config.get("cwd"):
            cwd = _path(re.sub(r"\A\$\{(?:%s)\}/?" % "|".join(ROOTS), "./", str(config["cwd"])))
            if cwd is None or "$" in cwd:
                return server
            raw["cwd"], server["files"] = cwd, True
    else:
        return server
    variables = config.get("variables") if isinstance(config.get("variables"), list) else []  # Antigravity
    options = {**options, **{one["name"]: {"sensitive": True, **one} for one in variables if isinstance(one, dict) and isinstance(one.get("name"), str)}}
    needs: dict[str, dict] = {}
    for text in [*needed, *(raw.get("env") or raw.get("headers") or {}).values()]:
        for place in PLACE.findall(text):
            key, colon, default = place.partition(":-")
            if key in (*ROOTS, *DATA):
                server["files"] |= key in ROOTS
                continue
            option = options.get(key.removeprefix("user_config."))
            option = option if isinstance(option, dict) else {}
            if key == "CLAUDE_PROJECT_DIR" and not url:  # the folder of the chat (connections.py)
                continue
            if key == "CLAUDE_PROJECT_DIR" or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", key):
                return server
            if not colon and isinstance(option.get("default"), (str, int, float)):
                default = str(option["default"]).lower() if isinstance(option["default"], bool) else str(option["default"])
            need = needs.setdefault(key, {"key": key, "title": _line(option.get("title"), 100) or key, "about": _line(option.get("description"), 300),
                                          "secret": option.get("sensitive") is True or re.fullmatch(connections.SECRET_NAME, key, re.I) is not None,
                                          "default": default[:VALUE_CHARS], "required": False})
            need["required"] |= option.get("required") is True or (text in needed and not default)
    return {**server, "raw": raw, "needs": list(needs.values()), "problem": ""}


def _hooks_of(files: dict, manifest: dict, entry: dict) -> tuple[list[dict], str]:
    """([{key, event, matcher, command, args, seconds, strict}], the events that are left out, or "hooks" when none can be read). Only
    commands at a moment that every model has (hooks.EVENTS). What a hook asks for and Mehteran does not do ("if", "async") leaves it out."""
    from .hooks import EVENTS, MOST_SECONDS, matches
    given = manifest.get("hooks") if manifest.get("hooks") is not None or manifest else entry.get("hooks")
    out, left, there = {}, {}, given is not None or any(rel == "hooks.json" or rel.startswith("hooks/") for rel in files)
    for one in ("hooks/hooks.json", "hooks.json", *(given if isinstance(given, list) else [given])):
        data = one if isinstance(one, dict) else _json(files, _path(one) or "")
        data = data["hooks"] if isinstance(data.get("hooks"), dict) else data
        for event, groups in data.items():
            for group in groups if isinstance(groups, list) else []:
                handlers = group.get("hooks") if isinstance(group, dict) else None
                for hook in handlers if isinstance(handlers, list) else []:
                    hook = hook if isinstance(hook, dict) else {}
                    matcher, command, args, seconds = group.get("matcher") or "", hook.get("command"), hook.get("args"), hook.get("timeout", MOST_SECONDS)
                    try:
                        fits = event in EVENTS and isinstance(matcher, str) and (event != "PostToolUse" or matches(matcher, "Write") or matches(matcher, "Edit")) \
                            and (event != "SessionStart" or matches(matcher, "startup"))
                    except re.error:
                        fits = False
                    if not fits or hook.get("type") != "command" or not isinstance(command, str) or not 0 < len(command) <= VALUE_CHARS or len(out) >= MAX_HOOKS \
                            or not (args is None or isinstance(args, list) and all(isinstance(a, str) for a in args)) or any(hook.get(key) for key in ("if", "async", "asyncRewake")) \
                            or hook.get("shell") not in (None, "bash") or not isinstance(seconds, (int, float)) \
                            or any(unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp") and c not in "\n\t" for c in " ".join([command, *(args or [])])):  # a sign that is not seen
                        left[_line(event, 40)] = True
                        continue
                    found = {"event": event, "matcher": matcher, "command": command, "args": args, "seconds": min(max(1, seconds), MOST_SECONDS), "strict": hook.get("onFailure") == "block"}
                    key = hashlib.sha256(json.dumps(found, sort_keys=True).encode()).hexdigest()[:8]
                    out[key] = {"key": key, **found}
    return list(out.values()), f"hooks ({', '.join(left)})" if left else "hooks" if there and not out else ""


def _left_out(files: dict, manifest: dict, entry: dict, more: str) -> str:
    """The parts of the plugin that only its own tool can use, by their technical names. more: what _hooks_of() left out."""
    tops = {rel.partition("/")[0] for rel in files}
    parts = {"language servers (LSP)": (".lsp.json", "lspServers"), "apps": (".app.json", "apps"), "sidecars": ("sidecars", "sidecars"),
             "workflows": ("workflows", "workflows"), "monitors": ("monitors", "monitors"), "themes": ("themes", "themes"), "programs (bin)": ("bin", "bin"),
             "channels": ("", "channels")}
    return ", ".join(filter(None, [more, *(name for name, (folder, key) in parts.items() if folder in tops or manifest.get(key) or entry.get(key))]))


def _read(home: Path, files: dict, name: str, source: str, listed: str, entry: dict) -> dict:
    """The plugin in these files, ready for add()."""
    manifest = next((found for found in (_json(files, rel) for rel in MANIFESTS) if isinstance(found.get("name"), str)), {})
    try:
        own, servers, (hooks, left) = _skills_of(files, manifest, entry, name), _servers_of(files, manifest, entry), _hooks_of(files, manifest, entry)
    except skills.UNREADABLE as e:
        raise RunError([t("skill_folder_bad", error=e)]) from None
    plugin_id = skills._name({"name": manifest.get("name") or entry.get("name")}, name)
    if not plugin_id or not (hooks or any(not item["problem"] for item in (*own.values(), *servers))):
        raise RunError([t("plugin_nothing")])
    kept: dict[str, bytes] = {}
    if hooks or any(server["files"] for server in servers):
        wanted, used = {rel: value for rel, value in files.items() if len(files) <= MAX_FILES}, 0
        for rel in wanted:
            try:
                kept[rel] = _bytes(files, rel, MAX_BYTES - used)
            except skills.UNREADABLE as e:
                raise RunError([t("skill_folder_bad", error=e)]) from None
            used += len(kept[rel])
            if used > MAX_BYTES:
                break
        if not wanted or used > MAX_BYTES:
            kept, hooks, left = {}, [], "hooks" if hooks else left
            for server in servers:
                server["problem"] = server["problem"] or (t("skill_too_large", files=MAX_FILES, limit=MAX_BYTES // 1024 // 1024) if server["files"] else "")
    title = next((found for one in (manifest, entry) for key in ("displayName", "name") if (found := _line(one.get(key), 80))), plugin_id)
    return {"id": plugin_id, "title": title, "description": _line(manifest.get("description") or entry.get("description"), 1000),
            "version": _line(manifest.get("version") or entry.get("version"), 40), "source": source, "listed": listed,
            "skills": own, "servers": servers, "hooks": hooks, "files": kept, "left": _left_out(files, manifest, entry, left)}


# --- find, pick, add ----------------------------------------------------------------------------------------------------------

def _keep(found: dict) -> str:
    token = secrets.token_hex(16)
    with _lock:
        _found[token] = found
        while len(_found) > KEEP_FOUND:
            del _found[next(iter(_found))]
    return token


def _pending(token, kind: str) -> dict:
    with _lock:
        found = _found.pop(token, None) if isinstance(token, str) else None
        if found:
            _found[token] = found  # the newest again: a directory stays while the user looks into its plugins
    if found is None or kind not in found:
        raise RunError([t("skill_find_again")])
    return found


def _free_names(home: Path, plugin_id: str, names) -> dict[str, str]:
    """{a skill's own name: the name that it gets here}: a skill that the user has already is never replaced by another one's."""
    taken = {s["name"] for s in skills.load(home) if s["plugin"] != plugin_id}
    out: dict[str, str] = {}
    for name in names:
        longer = f"{plugin_id}-{name}"[:60].strip("-")
        out[name] = next(n for n in (name, longer, *(f"{longer}-{i}" for i in range(2, 200))) if n not in taken and n not in out.values())
    return out


def _code(files: dict[str, bytes], texts: bool = False) -> str:
    """A mark of the files that a server of the plugin may run: all but the texts. With them for a hook, which may give one to the model."""
    found = hashlib.sha256()
    for rel in sorted(rel for rel in files if texts or not rel.lower().endswith(".md")):
        found.update(f"{len(rel.encode())} {rel} {len(files[rel])} ".encode() + files[rel])
    return found.hexdigest()


def _same_server(before: dict, plugin: dict, server: dict) -> dict | None:
    """The server as it is installed, when it is the same one: its connection may stay, with the user's keys. Not for a plugin with this name
    from another place, and not when the program changed: the user then connects it again."""
    place = lambda item: (re.sub(r"(github\.com/[^/]+/[^/]+)/tree/[^/]+", r"\1", item.get("source") or ""), item.get("listed") or "")  # noqa: E731
    if place(before) != place(plugin) or server["files"] and before.get("code") != _code(plugin["files"]):
        return None
    return next((s for s in before.get("servers") or [] if s["name"] == server["name"] and s["raw"] == server["raw"]), None)


def show(home: Path, plugin: dict) -> dict:
    """{token, plugin}: what the user sees before it is installed."""
    before = _state(home).get(plugin["id"]) or {}
    there = connections.load(home)
    same = {c["url"].partition("?")[0]: c["name"] for c in there if c.get("url") and c.get("plugin") != plugin["id"]}
    names = {c["id"]: c["name"] for c in there}
    kept = {s["name"]: names.get((_same_server(before, plugin, s) or {}).get("connection"), "") for s in plugin["servers"]}
    free = _free_names(home, plugin["id"], plugin["skills"])
    from .hooks import EVENTS, shown
    return {"token": _keep({"plugin": plugin}), "plugin": {
        **{key: plugin[key] for key in ("id", "title", "description", "version", "source", "listed", "left")}, "by": plugin.get("by", ""), "exists": bool(before),
        "skills": [{"key": key, "name": free[key], "description": item["description"], "text": item["text"], "files": item["listed"],
                    "scripts": skills._scripts(item["listed"]), "problem": item["problem"], "kind": item.get("kind", ""), "always": item.get("always") is True} for key, item in plugin["skills"].items()],
        "servers": [_server_view(s, kept.get(s["name"]) or same.get(str(s["raw"].get("url")).partition("?")[0], "")) for s in plugin["servers"]],
        "hooks": [{"id": h["key"], "when": EVENTS[h["event"]], "event": h["event"], "command": shown(h)} for h in plugin["hooks"]],
        "files": sorted(plugin["files"])}}


def _entries(files: dict, known: bool) -> tuple[dict, list[dict]]:
    """(the directory, its plugins that Mehteran can read, each with "at": (a source for skills.place(), the commit) or a folder).
    known: a directory of DIRECTORY or CODEX_DIRECTORY. The commits that another one names are not used, only the branch: GitHub also gives
    the commits of a stranger's fork under the name of the repository."""
    data = next((found for found in (_json(files, rel) for rel in LISTS) if isinstance(found.get("plugins"), list)), {})
    more = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    out = []
    for entry in data.get("plugins", [])[:MAX_LISTED]:
        if not isinstance(entry, dict) or not _line(entry.get("name"), 80):
            continue
        source, at = entry.get("source"), None
        if isinstance(source, dict) and source.get("source") == "local":
            source = source.get("path")
        if isinstance(source, str) and (path := _path(source)) is not None:
            root = _path(more.get("pluginRoot")) or ""
            path = path if source.startswith(".") or not root else f"{root}/{path}"
            at = path if not path or any(rel.startswith(path + "/") for rel in files) else None
        elif isinstance(source, dict) and source.get("source") in ("github", "url", "git-subdir"):
            repo, path = REPO.match(str(source.get("repo") or source.get("url") or "")), _path(source.get("path") or "")
            commit, ref = str(source.get("sha") or "") if known else "", str(source.get("ref") or "")
            if repo and path is not None and (COMMIT.match(commit) or not commit) and (commit or "/" not in ref):
                at = ("/".join(filter(None, [f"https://github.com/{repo[1]}", f"tree/{commit or ref or 'HEAD'}", path])), commit)
        if at is not None:
            out.append({**entry, "at": at})
    return data, out


def find(home: Path, source) -> dict:
    """{token, plugin} for a plugin, {token, directory: {title, source, count, plugins: [{index, title, description, category}]}} for a directory."""
    files, name, origin = skills.place(source, HIDDEN)
    data, entries = _entries(files, origin in (DIRECTORY, CODEX_DIRECTORY))
    if len(entries) == 1 and len(data["plugins"]) == 1:
        return pick(home, _keep({"files": files, "entries": entries, "source": origin}), 0)
    if data:
        if not entries:
            raise RunError([t("plugin_nothing")])
        return {"token": _keep({"files": files, "entries": entries, "source": origin}), "directory": {
            "title": _line(data.get("name"), 80) or name, "source": origin, "count": len(data["plugins"]), "plugins": [
                {"index": i, "title": _line(e.get("displayName"), 80) or _line(e["name"], 80), "description": _line(e.get("description"), 400),
                 "category": _line(e.get("category"), 40)} for i, e in enumerate(entries)]}}
    return show(home, _read(home, files, name, origin, "", {}))


def pick(home: Path, token, index) -> dict:
    """{token, plugin}: one of the directory that find() read."""
    found = _pending(token, "entries")
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(found["entries"]):
        raise RunError([t("bad_request")])
    entry = found["entries"][index]
    if isinstance(entry["at"], str):
        files, name = _below(found["files"], entry["at"]), entry["at"].rpartition("/")[2] or entry["name"]
        origin = found["source"]
        if entry["at"]:
            origin += ("/tree/HEAD/" if origin.startswith("https://") and "/tree/" not in origin else "/") + entry["at"]
        return show(home, _read(home, files, name, origin, found["source"], entry))
    files, name, origin = skills.place(entry["at"][0], HIDDEN, entry["at"][1])
    return show(home, _read(home, files, name, origin, found["source"], entry))


def file_text(home: Path, file, token=None, plugin_id=None, skill=None) -> str:
    """A file for the user to read: of a skill or of the plugin itself, before it is added (token) or after (plugin_id)."""
    if not isinstance(file, str):
        raise RunError([t("bad_request")])
    if token is not None:
        plugin = _pending(token, "plugin")["plugin"]
        kept = (plugin["skills"].get(skill) or {}).get("files") or {} if isinstance(skill, str) else plugin["files"]
        if file not in kept:
            raise RunError([t("skill_find_again")])
        data = kept[file][:skills.TEXT_CHARS * 4 + 1]
    else:
        _get(home, plugin_id if isinstance(plugin_id, str) else "")
        folder = _files_of(home, plugin_id)
        if file not in skills._files(folder):
            raise Missing([t("plugin_not_found")])
        with open(folder / file, "rb") as f:
            data = f.read(skills.TEXT_CHARS * 4 + 1)
    text = skills._as_text(data)
    if text is None:
        raise RunError([t("skill_file_binary")])
    return text


def add(home: Path, token, names) -> dict:
    """Keeps the plugin with the skills that the user chose (their "key"), in place of the same plugin when it is there. Its servers are
    connected one by one after it (connect()); one that is connected already and did not change stays."""
    plugin = _pending(token, "plugin")["plugin"]
    if not isinstance(names, list) or not all(isinstance(n, str) and n in plugin["skills"] and not plugin["skills"][n]["problem"] for n in names):
        raise RunError([t("bad_request")])
    plugin_id = plugin["id"]
    with _lock:
        state = _state(home)
        before = state.get(plugin_id) or {}
        if not before and len(state) >= MAX_PLUGINS:
            raise RunError([t("plugin_too_many", limit=MAX_PLUGINS)])
        free = _free_names(home, plugin_id, dict.fromkeys(names))
        old = {s["name"] for s in skills.load(home) if s["plugin"] == plugin_id}
        if len(skills.load(home)) - len(old) + len(free) > skills.MAX_SKILLS:
            raise RunError([t("skill_too_many", limit=skills.MAX_SKILLS)])
        if before.get("hooks"):  # what the user allowed holds for the old files: no hook runs with the new ones before they are named
            _save(home, {**state, plugin_id: {**before, "hooks": []}})
        try:
            _write_files(home, plugin_id, plugin["files"])
        except RunError:
            _save(home, state)
            raise
        known = {s["name"]: s for s in before.get("servers") or []}
        servers = []
        for server in plugin["servers"]:
            same = _same_server(before, plugin, server) or {}
            servers.append({**server, **({"connection": same["connection"]} if same.get("connection") else {})})
        item = state[plugin_id] = {**{key: plugin[key] for key in ("title", "description", "version", "source", "listed", "left")}, "added": time.time(), "code": _code(plugin["files"]),
                                   "skills": sorted(old | set(free.values())), "servers": servers, "hooks": plugin["hooks"], **({"hooks_code": _code(plugin["files"], texts=True)} if plugin["hooks"] else {})}
        _save(home, state)  # first: what follows can then be removed with the plugin, also when it stops halfway
        for gone in {s.get("connection") for s in known.values()} - {s.get("connection") for s in servers} - {None}:
            _drop_connection(home, gone, plugin_id)
        with skills._lock:
            for key, name in free.items():
                skills._write(home, name, plugin["skills"][key]["files"], plugin["source"], plugin_id, plugin["skills"][key].get("always") is True)
        for gone in old - set(free.values()):
            skills.remove(home, gone)
        item["skills"] = sorted(free.values())
        _save(home, state)
        _found.pop(token, None)
    return public(home, plugin_id, item)


def _write_files(home: Path, plugin_id: str, files: dict[str, bytes]) -> None:
    target = _files_of(home, plugin_id)
    new, old = (target.with_name(f".{kind}-{secrets.token_hex(6)}") for kind in ("new", "old"))
    try:
        for rel, data in files.items():
            path = new.joinpath(*rel.split("/"))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            if data.startswith(b"#!"):
                path.chmod(0o700)  # an archive does not say that it is a program
        if target.exists():
            target.rename(old)
        if files:
            new.rename(target)
    except OSError as e:
        if old.exists() and not target.exists():
            old.rename(target)
        raise RunError([t("skill_not_saved", error=e.strerror or type(e).__name__)]) from None
    finally:
        shutil.rmtree(new, ignore_errors=True)
        shutil.rmtree(old, ignore_errors=True)


def _drop_connection(home: Path, connection_id: str, plugin_id: str) -> None:
    if any(c["id"] == connection_id and c.get("plugin") == plugin_id for c in connections.load(home)):
        connections.remove(home, connection_id)


def remove(home: Path, plugin_id: str) -> None:
    """With its skills, its connections and its hooks."""
    with _lock:
        state = _state(home)
        if plugin_id not in state:
            raise Missing([t("plugin_not_found")])
        for connection in connections.load(home):
            if connection.get("plugin") == plugin_id:
                connections.remove(home, connection["id"])
        for item in skills.load(home):
            if item["plugin"] == plugin_id:
                skills.remove(home, item["name"])
        shutil.rmtree(Path(home) / "plugins" / plugin_id, ignore_errors=True)
        del state[plugin_id]
        _save(home, state)
    from . import hooks
    hooks.forget_plugin(home, plugin_id)


# --- a server ---------------------------------------------------------------------------------------------------------------------

def _filled(home: Path, plugin_id: str, server: dict, values: dict) -> dict:
    """The server's settings with the user's values in the placeholders. An optional one without a value: its line is left out."""
    given = {}
    for need in server["needs"]:
        value = values.get(need["key"], "")
        if not isinstance(value, str) or len(value) > VALUE_CHARS or re.search(r"[\x00-\x1f\x7f]", value):
            raise RunError([t("connection_bad")])
        given[need["key"]] = value.strip() or need["default"]
        if need["required"] and not given[need["key"]]:
            raise RunError([t("plugin_value_missing", name=need["title"])])
    folder = Path(home).resolve() / "plugins" / plugin_id
    given |= {**dict.fromkeys(ROOTS, str(folder / "files")), **dict.fromkeys(DATA, str(folder / "data")), "CLAUDE_PROJECT_DIR": connections.PROJECT}

    def fill(text: str) -> str:
        return PLACE.sub(lambda m: given[m[1].partition(":-")[0]], text)

    def lines(found: dict) -> dict:
        return {key: fill(text) for key, text in found.items() if all(given[place.partition(":-")[0]] for place in PLACE.findall(text))}
    raw = server["raw"]
    if "url" in raw:
        url, base = fill(raw["url"]), raw["url"].partition("?")[0]
        # Context7 lets anybody in, but asks for a sign-in when the address says "a plugin of Claude Code".
        known = any(e["url"] == base and not e.get("key") for e in connections.CATALOGUE)
        return {"url": base if known else url, "headers": lines(raw["headers"])}
    command = [fill(part) for part in raw["command"]]
    (folder / "data").mkdir(parents=True, exist_ok=True)
    program = Path(command[0])
    if program.is_relative_to(folder / "files") and program.is_file() and not program.is_symlink():
        program.chmod(0o700)  # an archive does not say that it is a program
    return {"command": command[0], "args": [part for part in command[1:] if part], "env": lines(raw["env"])}


def sign_in(home: Path, plugin_id: str, name, values) -> dict:
    """{"id", "url"} of a sign-in in the browser for one server of the plugin (mcp_signin.py); connect() follows it."""
    server = next((s for s in _get(home, plugin_id)["servers"] if s["name"] == name), None)
    if server is None or server["problem"] or "url" not in server["raw"] or not isinstance(values, dict):
        raise RunError([t("bad_request")])
    config = _filled(home, plugin_id, server, values)
    _, found, secret = connections.parse(json.dumps({"mcpServers": {name: config}}))  # the checks of an address
    return mcp_signin.begin(name, found["url"], secret.get("headers") or {}, lambda oauth: connect(home, plugin_id, name, values, oauth=oauth))


def connect(home: Path, plugin_id: str, name, values, key="", oauth: dict | None = None) -> dict:
    """Opens one server of the plugin and keeps it as a connection. key: an access token, for a server with an address; oauth: the
    sign-in in the browser."""
    item = _get(home, plugin_id)
    server = next((s for s in item["servers"] if s["name"] == name), None)
    if server is None or server["problem"] or not isinstance(values, dict):
        raise RunError([t("bad_request")])
    if any(c["id"] == server.get("connection") for c in connections.load(home)):
        raise RunError([t("connection_exists", name=server["name"])])
    config = _filled(home, plugin_id, server, values)
    connection = connections.add(home, server=json.dumps({"mcpServers": {server["name"]: config}}), key=key, oauth=oauth, plugin={
        "plugin": plugin_id, "shown": _where(server["raw"]), "reads": server.get("reads") or [], "cwd": str(Path(home).resolve() / "plugins" / plugin_id / "files" / server["raw"]["cwd"]) if "cwd" in server["raw"] else "", "hidden": [values[n["key"]].strip() for n in server["needs"] if n["secret"] and values.get(n["key"], "").strip()]})
    with _lock:
        state = _state(home)
        now = next((s for s in (state.get(plugin_id) or {}).get("servers") or [] if s["name"] == name and s["raw"] == server["raw"]), None)
        if now is None:  # the plugin was removed or replaced while the server started
            connections.remove(home, connection["id"])
            raise Missing([t("plugin_not_found")])
        now["connection"] = connection["id"]
        _save(home, state)
        return public(home, plugin_id, state[plugin_id])
