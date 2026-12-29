"""The public registry of MCP servers (registry.modelcontextprotocol.io): searched when the user looks for something to add (addons.py).

- Anyone can publish there. The registry checks only that the name belongs to the publisher: "com.notion/mcp" comes from the owner of
  notion.com, "io.github.x/y" from the GitHub user x. So each result says who published it, and those of a service with the searched
  name come first. Nothing here says that a server is good.
- search() sends the words of the search to the registry, and nothing else. listed() reads it page by page, for who only looks around.
- plugin() turns an entry into a plugin with one server, so that the user sees its address or command, gives the values that it needs and
  confirms, as with every plugin (plugins.py). A package runs in the version that the entry names.
"""

from __future__ import annotations

import json
import re
import shutil
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlencode, urlsplit

from . import foreign, i18n, plugins, programs, project_chats, urlfetch
from .engine import RunError
from .i18n import t

URL = "https://registry.modelcontextprotocol.io/v0.1/servers"
HOST = "registry.modelcontextprotocol.io"
NAME = re.compile(r"[A-Za-z0-9.-]{1,120}/[A-Za-z0-9._-]{1,120}\Z")
ANSWER_BYTES = 5 * 1024 * 1024
MAX_WORDS = 3
KEEP_SECONDS = 600            # that a search stays in the memory: its next pages ask nothing
_kept: dict[tuple, tuple[float, list]] = {}
# registryType: (what the name of a package looks like, its registry)
PACKAGES = {"npm": (re.compile(r"(?:@[a-z0-9~][\w.~-]*/)?[a-z0-9~][\w.~-]*\Z", re.I), "https://registry.npmjs.org"),
            "pypi": (re.compile(r"[a-z0-9][\w.-]*\Z", re.I), "https://pypi.org"),
            "oci": (re.compile(r"[a-z0-9][\w./:@-]*\Z", re.I), "")}
VERSION = re.compile(r"[A-Za-z0-9][\w.+-]*\Z")
PLACE = re.compile(r"\{([A-Za-z0-9_.-]{1,100})\}")


def fetch(url: str, most: int = ANSWER_BYTES, seconds: float = 40) -> bytes:
    """A file of a public address: no proxy, no redirect. Raises RunError."""
    end = time.monotonic() + seconds
    host = urlsplit(url).hostname
    try:
        with urlfetch._opener().open(urllib.request.Request(url, headers={"User-Agent": "Mehteran/1"}), timeout=min(20, seconds)) as res:
            data = b""
            while chunk := res.read1(256 * 1024):
                data += chunk
                if len(data) > most or time.monotonic() > end:
                    raise RunError([t("addon_source_failed", host=host, error=t("url_timeout", seconds=int(seconds)))])
            return data
    except urllib.error.HTTPError as e:
        with e:
            raise RunError([t("addon_source_failed", host=host, error=f"HTTP {e.code}")]) from None
    except (OSError, urlfetch.FetchError, ValueError) as e:
        raise RunError([t("addon_source_failed", host=host, error=getattr(e, "reason", e))]) from None


def _asked(url: str) -> dict:
    data = fetch(url, seconds=15)
    try:
        found = json.loads(data)
    except (ValueError, RecursionError):
        found = None
    if not isinstance(found, dict):
        raise RunError([t("addon_source_failed", host=HOST, error="JSON")])
    return found


def _publisher(name: str) -> str:
    """"com.notion/mcp" -> "notion.com", "io.github.x/y" -> "github.com/x"."""
    space = name.partition("/")[0]
    return f"github.com/{space[len('io.github.'):]}" if space.startswith("io.github.") else ".".join(reversed(space.split(".")))


def _label(name: str) -> str:
    """The name of the service in its domain: "com.notion/mcp" -> "notion". Of a GitHub user: ""."""
    parts = name.partition("/")[0].split(".")
    return parts[1].lower() if len(parts) > 1 and parts[:2] != ["io", "github"] else ""


def _entry(found) -> dict | None:
    """{name, title, description, by, server} of one server of an answer; None: it is not one that may be offered."""
    server, more = (found.get("server"), found.get("_meta")) if isinstance(found, dict) else (None, None)
    if not isinstance(server, dict) or not isinstance(server.get("name"), str) or not NAME.match(server["name"]):
        return None
    official = more.get("io.modelcontextprotocol.registry/official") if isinstance(more, dict) else None
    if not isinstance(official, dict) or official.get("status") != "active":
        return None
    name, last = server["name"], server["name"].partition("/")[2]
    return {"name": name, "title": foreign.line(server.get("title"), 80) or (_label(name) if last in ("mcp", "server", "mcp-server") else "") or last,
            "description": foreign.line(server.get("description"), 400), "by": _publisher(name), "server": server}


def _entries(answer: dict) -> list[dict]:
    return [entry for one in (answer.get("servers") if isinstance(answer.get("servers"), list) else []) if (entry := _entry(one)) and _config(entry["server"])]


def search(words: str) -> list[dict]:
    """The entries that fit, the best first. The registry looks for a word in the names only, so each word is asked for alone."""
    terms = [term for term in project_chats._terms(words) if len(term) > 2][:MAX_WORDS]
    if not terms:
        return []
    kept = _kept.get(tuple(terms))
    if kept and time.monotonic() - kept[0] < KEEP_SECONDS:
        return kept[1]
    with ThreadPoolExecutor(len(terms), initializer=i18n.set_request, initargs=(i18n.current(),)) as pool:
        answers = list(pool.map(lambda term: _asked(f"{URL}?{urlencode({'search': term, 'limit': 100, 'version': 'latest'})}"), terms))
    found = {entry["name"]: entry for answer in answers for entry in _entries(answer)}
    joined = "".join(terms)

    def score(entry: dict) -> tuple:
        named = re.findall(r"[a-z0-9]+", project_chats.plain(f"{entry['name'].partition('/')[2]} {entry['title']}"))
        about = project_chats.plain(entry["description"])
        return (-(20 if _label(entry["name"]) in (*terms, joined) else 0) - sum(6 if term in named else 2 if term in about else 0 for term in terms), len(entry["name"]))
    best = sorted(found.values(), key=score)
    while len(_kept) >= 20:
        _kept.pop(next(iter(_kept)), None)
    _kept[tuple(terms)] = (time.monotonic(), best)
    return best


def listed(cursor: str, limit: int) -> tuple[list[dict], str]:
    """(some entries in the order of the registry, where the next ones start: "" at the end)."""
    answer = _asked(f"{URL}?{urlencode({'limit': limit, 'version': 'latest', **({'cursor': cursor} if cursor else {})})}")
    after = (answer.get("metadata") or {}).get("nextCursor") if isinstance(answer.get("metadata"), dict) else ""
    return _entries(answer), after if isinstance(after, str) and len(after) <= 500 else ""


def get(name: str) -> dict | None:
    if not isinstance(name, str) or not NAME.match(name):
        return None
    return _entry(_asked(f"{URL}/{quote(name, safe='')}/versions/latest"))


# --- an entry as a server of a plugin ----------------------------------------------------------------------------------

class _Other(Exception):
    """Mehteran cannot start this kind of server."""


def _value(one: dict, key: str, options: dict) -> str:
    """The text of an argument, a variable or a header with ${key} where the user gives a value. "": it has none and needs none."""
    if not isinstance(one, dict):
        raise _Other
    text, given = one.get("value"), one.get("variables") if isinstance(one.get("variables"), dict) else {}

    def option(name: str, about: dict) -> None:
        choices = [str(c) for c in about["choices"]][:20] if isinstance(about.get("choices"), list) else []
        options[name] = {"title": name, "description": " ".join(filter(None, [foreign.line(about.get("description"), 250), " | ".join(choices)])),
                         "sensitive": about.get("isSecret") is True, "required": about.get("isRequired") is True,
                         **({"default": str(about["default"])} if isinstance(about.get("default"), (str, int, float)) else {})}
    if isinstance(text, str) and text:
        if "${" in text:
            raise _Other
        for name in PLACE.findall(text):
            option(name, given[name] if isinstance(given.get(name), dict) else one)
        return PLACE.sub(r"${\1}", text)
    if one.get("isRequired") is not True and one.get("default") in (None, "") and key not in ("env", "header"):
        return ""
    name = str(one.get("name") or one.get("valueHint") or key).lstrip("-")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", name):
        raise _Other
    option(name, one)
    return f"${{{name}}}"


def _arguments(given, options: dict) -> list[str]:
    out: list[str] = []
    for i, one in enumerate(given if isinstance(given, list) else []):
        value = _value(one, f"argument-{i + 1}", options) if not isinstance(one, dict) or one.get("format") != "boolean" or one.get("value") else ""
        if one.get("type") == "named":
            name = one.get("name")
            if not isinstance(name, str) or not re.fullmatch(r"-{1,2}[\w.-]{1,100}", name):
                raise _Other
            if value or one.get("isRequired") is True:
                out += [name, *([value] if value else [])]
        elif value:
            out.append(value)
    return out


def _package(package: dict, options: dict) -> dict:
    kind, name, version = package.get("registryType"), package.get("identifier"), package.get("version") or ""
    shape, home = PACKAGES.get(kind) or (None, "")
    transport = package.get("transport") if isinstance(package.get("transport"), dict) else {}
    if not shape or transport.get("type") != "stdio" or not isinstance(name, str) or not shape.match(name) \
            or (version and not VERSION.match(str(version))) or (home and str(package.get("registryBaseUrl") or home).rstrip("/") != home):
        raise _Other
    before, after = _arguments(package.get("runtimeArguments"), options), _arguments(package.get("packageArguments"), options)
    named = {one["name"]: one for one in package.get("environmentVariables") or [] if isinstance(one, dict) and re.fullmatch(r"[A-Za-z_]\w{0,99}", str(one.get("name")))}
    env = {key: _value(one, "env", options) for key, one in named.items()}
    if kind == "npm":
        own = [] if any(a in ("-p", "--package") or a.startswith("--package=") for a in before) else [f"{name}@{version}" if version else name]
        command = ["npx", "-y", *(a for a in before if a not in ("-y", "--yes")), *own]
    elif kind == "pypi":
        command = ["uvx", *before, *([] if "--from" in before else [f"{name}=={version}" if version else name])]
    else:
        image = name if not version or ":" in name.rpartition("/")[2] or "@" in name else f"{name}:{version}"
        command = ["docker", "run", "-i", "--rm", *(a for a in before if a not in ("run", "-i", "--rm", "--interactive")), *(part for key in env for part in ("-e", key)), image]
    return {"command": command[0], "args": [*command[1:], *after], "env": env}


def _config(server: dict) -> tuple[dict, dict] | None:
    """(the settings of the server as a plugin has them, what the user must give): its address, else the first package that can run here."""
    for one in server.get("remotes") or []:
        options: dict = {}
        try:
            if isinstance(one, dict) and one.get("type") == "streamable-http" and isinstance(one.get("url"), str):
                url = _value({"value": one["url"], "variables": one.get("variables"), "isRequired": True}, "url", options)
                headers = {h["name"]: _value(h, "header", options) for h in one.get("headers") or [] if isinstance(h, dict) and isinstance(h.get("name"), str)}
                return {"url": url, "headers": headers}, options
        except _Other:
            continue
    ready = []
    for one in server.get("packages") or []:
        options = {}
        try:
            config = _package(one if isinstance(one, dict) else {}, options)
        except _Other:
            continue
        missing = shutil.which(config["command"]) is None
        ready.append((missing and not programs.brings([config["command"]]), missing, len(ready), config, options))
    return min(ready, key=lambda r: r[:3])[3:] if ready else None


def plugin(entry: dict) -> dict:
    """The entry as plugins.py has a plugin before it is installed."""
    found = _config(entry["server"])
    if found is None:
        raise RunError([t("plugin_server_other")])
    return _plugin(plugin_id(entry["name"]), entry["title"], entry["description"], foreign.line(entry["server"].get("version"), 40), f"{HOST}/{entry['name']}", entry["by"],
                   plugins._server(entry["title"], *found))


def _plugin(plugin_id: str, title: str, description: str, version: str, source: str, by: str, server: dict) -> dict:
    command = server["raw"].get("command")
    if not server["problem"] and command and shutil.which(command[0]) is None and not programs.brings(command):  # else connecting it offers the program
        server["problem"] = t("addon_program", program=command[0])
    return {"id": plugin_id, "title": title, "description": description, "version": version, "source": source, "listed": "", "by": by,
            "skills": {}, "servers": [server], "hooks": [], "files": {}, "left": ""}


# Servers that Mehteran names itself, tried on 2026-12-29. reads: the tools that only read; the server does not mark them so.
OWN = {"qdrant": {
    "title": "Qdrant", "by": "qdrant.tech", "version": "0.9.0", "reads": ["qdrant-find"],
    "description": "A searchable memory on this computer: the models store notes and find them again by their meaning, also in other words. "
                   "No account; the first start downloads a small model. Storing needs \"May also change things\".",
    "config": {"command": "uvx", "args": ["mcp-server-qdrant==0.9.0"], "env": {"QDRANT_LOCAL_PATH": "${PLUGIN_DATA}/qdrant", "COLLECTION_NAME": "notes"}}}}


def own(name: str) -> dict:
    one = OWN[name]
    return _plugin(name, one["title"], one["description"], one["version"], f"pypi.org/project/{one['config']['args'][0]}", one["by"],
                   {**plugins._server(one["title"], one["config"], {}), "reads": one["reads"]})


def plugin_id(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60].strip("-")
