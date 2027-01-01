"""Skills, plugins, connections and hooks from the chat: the user writes what they want, a model looks for it or drafts it, and a card under
the reply lets the user look and confirm. A model installs nothing.

- Client gives a model five tools of the MCP server "mehteran". find_addons searches the lists of LISTS, the catalogue of connections and
  the public registry of MCP servers (registry.py); offer_addon names one of them, or an address or a command that the user wrote;
  offer_skill gives the draft of a skill, offer_hook that of a hook (hooks.py: the user sees the whole command twice, in the form and before it is
  switched on); offer_removal names one that the user has. Each offer is a file in the turn's folder; chat.py
  puts them into the reply (taken()).
- An address or a command that a model offers must stand in a message of the user: what a page or a file says cannot become a card.
- LIBRARY is what comes with Mehteran (mehteran/library/): skills, plugins and ready hooks. It is read from that folder each time and never
  downloaded; its entries come first in the list of Setup. A hook of it opens the window of a new hook, filled in: it runs only after the user
  saved and allowed it (hooks.py).
- The other lists are read from GitHub, at most once in KEEP_SECONDS, and searched here. The registry gets the few words that are searched for,
  and not those of a chat with "Only models on this computer". catalog.py is the list for the user, in Setup.
- command() reads the install commands of the command-line tools ("/plugin install x@y", "claude mcp add …", "npx skills add …"), so that a
  line from the page of a plugin works here as it is written.
- look() is what the card opens: the plugin or the skills as plugins.py and skills.py show them, or a server for the window of
  connections.
"""

from __future__ import annotations

import json
import re
import secrets
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

from . import connections, hooks, nodes, paths, plugins, project_chats, registry, skills
from .engine import RunError
from .i18n import t

FIND, OFFER, DRAFT, HOOK, REMOVE = "find_addons", "offer_addon", "offer_skill", "offer_hook", "offer_removal"
# raw: the marketplace.json, read alone; without it the whole repository is read once for its skills. local: a folder of LIBRARY, read each time.
LIBRARY = Path(__file__).resolve().parent / "library"
LISTS = {
    "mehteran-plugins": {"title": "Mehteran", "source": str(LIBRARY / "plugins"), "kind": "plugin", "local": True},
    "mehteran-skills": {"title": "Mehteran", "source": str(LIBRARY / "skills"), "kind": "skill", "local": True},
    "mehteran-hooks": {"title": "Mehteran", "source": str(LIBRARY / "hooks.json"), "kind": "hook", "local": True},
    "claude": {"title": "Claude Code", "source": plugins.DIRECTORY,
               "raw": "https://raw.githubusercontent.com/anthropics/claude-plugins-official/HEAD/.claude-plugin/marketplace.json"},
    "codex": {"title": "Codex", "source": plugins.CODEX_DIRECTORY,
              "raw": "https://raw.githubusercontent.com/openai/plugins/main/.agents/plugins/marketplace.json"},
    "anthropic-skills": {"title": "Anthropic", "source": "https://github.com/anthropics/skills"},
    "openai-skills": {"title": "OpenAI", "source": "https://github.com/openai/skills"},
}
MARKETS = {"claude-plugins-official": "claude", "openai-curated": "codex", "openai-plugins": "codex"}
KEEP_SECONDS = 24 * 3600
AGAIN_SECONDS = 600           # after a list could not be read
FOUND = 12
FOUND_REGISTRY = 8            # for a model
MAX_OFFERS = 3
SOURCE_CHARS = 4000
DRAFT_CHARS = 40_000
SAID_CHARS = 60_000           # of the user's messages, for the check of an address
BETWEEN = "\0"                # between two messages of the user
ID = re.compile(r"([a-z-]{1,20})/(\S{1,250})\Z")   # "claude/notion", "registry/com.notion/mcp"
# Words of a message that may ask for one of these, in the languages of the web interface. With them a chat that has no tools yet gets these.
WANTED = re.compile(r"\bhooks?\b|kanca|qarmaq|gancho|\bkuk|grep(?:in|om)|\bpengait|\bcangkuk|хук|هوک|خطاف|ہک|フック|钩子|\bautomat|otomatik|авто(?:мат|запуск)|自动|自動|skill|plug-?\s?in|\bmcp\b|add-?on|extension|marketplace|\bnpx\b|\buvx\b|connector|\bconnect|github\.com|sub-?agent|\bagents?\b"
                    r"|eklenti|beceri|bağlantı|yetenek|araç|ajan|bacarıq|əlavə|bağlantı|erweiterung|fähigkeit|verbind|werkzeug|habilidad|complemento|extensi|conector|conect"
                    r"|compétence|connecteur|connect|habilidade|estens|competenz|connett|conness|vještin|dodat|proširenj|pove[zž]|aftësi|shtojc|lidh"
                    r"|kemahiran|sambung|pemalam|keterampilan|ekstensi|koneksi|навык|плагин|расширен|подключ|коннектор|مهارة|مهارات|إضافة|ملحق|اتصال|موصل"
                    r"|مهارت|افزونه|اتصال|پلاگین|ہنر|پلگ|کنکشن|توسیع|スキル|プラグイン|拡張|接続|コネクタ|技能|插件|扩展|连接|連接", re.I)
SYSTEM = (f"The user can add skills (instructions for a kind of work), plugins and connections (MCP servers) to Mehteran from this chat. Use these "
          f'tools only when the user asks for that. To look for one, also for a ready hook: {FIND} {{"words": "a few English words"}}, then {OFFER} {{"id": "its id"}} for '
          f'the one that fits best. For an address or a command that the user wrote: {OFFER} {{"source": "exactly as the user wrote it"}}. To save '
          f'something as a skill, or to change a skill that the user wrote: {DRAFT} {{"name", "description", "text"}}. For a command that runs by itself '
          f'at each message, after each change of files or after each reply (a formatter, the tests): {HOOK} {{"name", "when", "command"}}. To remove one that the '
          f'user has: {REMOVE} {{"name"}}. Each offer becomes a card '
          "under your reply, where the user looks at it and confirms. Nothing is installed, saved or removed before that: never say that it is, and do "
          "not change the settings of a command-line tool instead. Tell the user in a sentence or two what you offer and why.")
TOOLS = [
    {"name": FIND, "description": "Searches the plugins, skills, connections and ready hooks that the user can add to Mehteran, also those that come with it.",
     "inputSchema": {"type": "object", "required": ["words"], "properties": {
         "words": {"type": "string", "description": "A few English words: a product, a service or a kind of work."}}},
     "annotations": {"readOnlyHint": True}},
    {"name": OFFER, "description": "Offers the user a plugin, a skill, a connection or a ready hook to add. The user sees a card and decides; nothing is installed by this.",
     "inputSchema": {"type": "object", "properties": {
         "id": {"type": "string", "description": f"The id that {FIND} gave."},
         "source": {"type": "string", "description": "Instead of an id: the GitHub address, the server address, the command or the JSON that the user wrote, unchanged."}}},
     "annotations": {"readOnlyHint": True}},
    {"name": REMOVE, "description": "Offers the user to remove a plugin, a skill, a connection or a hook that they have. The user sees a card and decides; nothing is removed by this.",
     "inputSchema": {"type": "object", "properties": {
         "name": {"type": "string", "description": "Its name. Without a name: the answer lists what the user has."}}},
     "annotations": {"readOnlyHint": True}},
    {"name": DRAFT, "description": "Gives the user the draft of a skill to save. The user reads, changes and saves it; nothing is saved by this.",
     "inputSchema": {"type": "object", "required": ["name", "description", "text"], "properties": {
         "name": {"type": "string", "description": "Lower-case letters a-z, digits and hyphens, for example weekly-report."},
         "description": {"type": "string", "description": "What it does and when to use it, in one or two sentences: a model decides by it."},
         "text": {"type": "string", "description": "The instructions, in Markdown: complete, so that a model that has not seen this chat can follow them."}}},
     "annotations": {"readOnlyHint": True}},
    {"name": HOOK, "description": "Gives the user the draft of a hook: a shell command that Mehteran runs by itself at a moment of a chat, in the chat's folder. "
     "The user reads it, saves it and allows it; nothing runs by this.",
     "inputSchema": {"type": "object", "required": ["name", "when", "command"], "properties": {
         "name": {"type": "string", "description": "A few words, in the user's language."},
         "when": {"type": "string", "enum": list(hooks.WHEN), "description": "start: before each message, and what it prints is given to the model. changed: after the model "
                  "changed files. end: after each reply."},
         "command": {"type": "string", "description": f'One line. With "changed", {hooks.FILES}, outside quotation marks, stands for the changed files, for example: npx prettier --write {hooks.FILES}'},
         "files": {"type": "string", "description": 'Only with "changed": the files that it is for, for example: *.py *.pyi'},
         "feedback": {"type": "boolean", "description": 'With "changed" or "end": when the command fails, the model gets its output and corrects its work. For tests and checks.'}}},
     "annotations": {"readOnlyHint": True}}]
_lock = threading.Lock()


# --- the lists --------------------------------------------------------------------------------------------------------

def library_hooks() -> list[dict]:
    """[{name, title, description, when, command, files, feedback}]: the ready hooks of LIBRARY."""
    try:
        found = json.loads((LIBRARY / "hooks.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [{"name": e["name"], "title": e["title"], "description": e["description"], "when": e["when"], "command": e["command"],
             "files": e.get("files") or "", "feedback": e.get("feedback") is True} for e in found if isinstance(e, dict) and e.get("when") in hooks.WHEN]


def _read(key: str) -> list[dict]:
    """[{name, title, description, category, at}] of one list as it is on GitHub or in LIBRARY. at: the address or the folder of a skill."""
    one = LISTS[key]
    if one.get("kind") == "hook":
        return library_hooks()
    if "raw" in one or one.get("kind") == "plugin":
        try:
            found = json.loads((Path(one["source"]) / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8") if one.get("local")
                               else registry.fetch(one["raw"]))["plugins"]
            found = [e for e in found if isinstance(e, dict) and plugins._line(e.get("name"), 80)][:plugins.MAX_LISTED]
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            raise RunError([t("plugin_nothing")]) from None
        return [{"name": plugins._line(e["name"], 80), "title": plugins._line(e.get("displayName"), 80) or plugins._line(e["name"], 80),
                 "description": plugins._line(e.get("description"), 400) or plugins._line(e.get("category"), 80), "category": plugins._line(e.get("category"), 80)} for e in found]
    files, _, origin = skills.place(one["source"])
    out = []
    for rel in sorted(rel for rel in files if rel.endswith("/" + skills.MAIN) and rel.count("/") <= skills.DEPTH):
        folder = str(PurePosixPath(rel).parent)
        fields, _ = skills.split(plugins._bytes(files, rel, skills.HEAD_CHARS).decode("utf-8", "replace"))
        name = skills._name(fields, folder.rpartition("/")[2])
        if name and skills._description(fields) and not folder.startswith("template"):
            out.append({"name": name, "title": name, "description": skills._description(fields)[:400],
                        "at": str(Path(origin, folder)) if one.get("local") else f"{origin}/tree/HEAD/{folder}"})
    return out


def index(home: Path) -> dict[str, list[dict]]:
    """{a list: its entries}, from <data>/plugins/lists.json when it is new enough. A list that cannot be read keeps what it had. Those of
    LIBRARY are read from their folder."""
    file, local = Path(home) / "plugins" / "lists.json", {}
    for key in (key for key in LISTS if LISTS[key].get("local")):
        try:
            local[key] = _read(key)
        except (RunError, *skills.UNREADABLE):
            local[key] = []
    with _lock:
        try:
            known = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            known = {}
        known = {key: value for key, value in known.items() if key in LISTS and key not in local and isinstance(value, dict)} if isinstance(known, dict) else {}
        now = time.time()
        old = [key for key in LISTS if key not in local and not now - KEEP_SECONDS < known.get(key, {}).get("read", 0) <= now]

        def read(key: str) -> dict:
            try:
                return {"read": now, "entries": _read(key)}
            except (RunError, *skills.UNREADABLE):
                return {"read": now - KEEP_SECONDS + AGAIN_SECONDS, "entries": known.get(key, {}).get("entries") or []}
        if old:
            with ThreadPoolExecutor(len(old)) as pool:
                known.update(zip(old, pool.map(read, old)))
            file.parent.mkdir(parents=True, exist_ok=True)
            tmp = file.with_name(f"{file.name}.{secrets.token_hex(4)}.tmp")
            tmp.write_text(json.dumps(known, ensure_ascii=False), encoding="utf-8")
            paths.replace(tmp, file)
    return {key: local[key] if key in local else known[key]["entries"] for key in LISTS}


def _services(home: Path) -> list[dict]:
    from .offers import SERVICES
    return [{"name": e["id"], "title": e["name"], "description": SERVICES[e["id"]]} for e in connections.CATALOGUE]


def _entry(home: Path, addon_id) -> tuple[str, dict] | None:
    """(the list, the entry) of an id such as "claude/context7"."""
    found = ID.match(addon_id) if isinstance(addon_id, str) else None
    if not found:
        return None
    if found[1] == "registry":
        entry = registry.get(found[2])
        return ("registry", entry) if entry else None
    if found[1] == "mehteran":
        one = registry.OWN.get(found[2])
        return ("mehteran", {"name": found[2], **one}) if one else None
    entries = _services(home) if found[1] == "connection" else index(home).get(found[1]) or []
    entry = next((e for e in entries if e["name"] == found[2]), None)
    return (found[1], entry) if entry else None


def _kind(key: str) -> str:
    return "connection" if key in ("connection", "registry", "mehteran") else LISTS[key].get("kind") or ("plugin" if "raw" in LISTS[key] else "skill")


def everything(home: Path) -> list[tuple[str, dict]]:
    """[(list, entry)] of all that is known on this computer."""
    return [("connection", e) for e in _services(home)] + [("mehteran", {"name": name, **one}) for name, one in registry.OWN.items()] \
        + [(key, e) for key, entries in index(home).items() for e in entries]


def best(found: list[tuple[str, dict]], words: str) -> list[tuple[str, dict]]:
    """Those that fit the words, the best first."""
    terms, scored = project_chats._terms(words), []
    for key, e in found:
        named, about = project_chats.plain(f"{e['name']} {e['title']}"), project_chats.plain(e["description"])
        score = sum(6 if term in re.findall(r"[^\W_]+", named) else 4 if term in named else 1 if term in about else 0 for term in terms)
        if score:
            scored.append((-score, len(scored), (key, e)))
    return [one for *_, one in sorted(scored, key=lambda s: s[:2])]


def item(key: str, e: dict) -> dict:
    return {"id": f"{key}/{e['name']}", "kind": _kind(key), "title": e["title"], "description": e["description"],
            "list": LISTS[key]["title"] if key in LISTS else "", "by": e.get("by", "")}


def search(home: Path, words: str) -> list[dict]:
    """What item() gives, the best first."""
    return [item(key, e) for key, e in best(everything(home), words)[:FOUND]]


def _installed(home: Path, key: str, entry: dict) -> bool:
    if key == "connection":
        return any(c["id"] == entry["name"] for c in connections.load(home))
    if key in ("registry", "mehteran"):
        return registry.plugin_id(entry["name"]) in plugins._state(home)
    if _kind(key) == "hook":
        return any(h["command"] == entry["command"] and h["when"] == entry["when"] for h in hooks.load(home) if not h.get("plugin"))
    if _kind(key) == "skill":
        return any(s["name"] == entry["name"] and s["source"].startswith(LISTS[key]["source"]) for s in skills.load(home))
    return any(entry["title"] == p["title"] or i == entry["name"] for i, p in plugins._state(home).items() if p.get("listed", "").startswith(LISTS[key]["source"]))


# --- what the user writes -------------------------------------------------------------------------------------------------

def command(text) -> dict | None:
    """What an install command of a command-line tool names: {"id"}, {"source"} (GitHub or a folder) or {"server"} (for connections.parse()).
    None: the text is not such a command. Raises RunError for one that Mehteran cannot do."""
    text = text.strip() if isinstance(text, str) else ""
    text = re.sub(r"\\\r?\n\s*", " ", re.sub(r"\A[$>]\s+", "", text))
    if not text or len(text) > SOURCE_CHARS or "\n" in text or not re.match(r"(/plugins?|/mcp|claude|codex|agy|gemini|npx|bunx|pnpm)\s", text):
        return None
    try:
        words = connections._words(text)
    except ValueError:
        return None
    if words[0] == "pnpm" and words[1:2] == ["dlx"]:
        words = ["npx", *words[2:]]
    if words[0] in ("npx", "bunx"):
        rest = [w for w in words[1:] if w not in ("-y", "--yes")]
        if not rest or re.sub(r"(?<=.)@.*", "", rest[0]) not in ("skills", "add-skill"):
            return None
        rest = rest[1:] if rest[0].startswith("add-skill") else rest[2:] if rest[1:2] and rest[1] in ("add", "install", "a", "i") else []
        source = next((w for w in rest if not w.startswith("-")), "")
        return {"source": source.partition("@")[0] if not source.startswith("http") else source} if source else None
    words = words[1:] if words[0] in ("claude", "codex", "agy", "gemini") else [words[0].lstrip("/"), *words[1:]]
    if words[:1] == ["mcp"]:
        return _server_command(words[1:])
    if not words or words[0] not in ("plugin", "plugins", "extension", "extensions", "skills"):
        return None
    words = words[2:] if words[1:2] == ["marketplace"] else words[1:]
    if len(words) < 2 or words[0] not in ("install", "add", "i"):
        return None
    name = next((w for w in words[1:] if not w.startswith("-")), "")
    if "/" in name or name.startswith("~") or re.match(r"[A-Za-z]:\\", name):
        return {"source": re.sub(r"\A([\w.-]+/[\w.-]+)@([^/\s]+)\Z", r"https://github.com/\1/tree/\2", name)}
    name, _, market = name.partition("@")
    return {"id": f"{MARKETS.get(market, '*')}/{name}"} if name else None


def _server_command(words: list[str]) -> dict | None:
    """`mcp add` of Claude Code, Codex, Antigravity and Gemini."""
    if words[:1] == ["add-json"] and len(words) >= 3:
        plain = [w for w in words[1:] if not w.startswith("-") and w not in ("user", "local", "project")]
        try:
            return {"server": json.dumps({"mcpServers": {plain[0]: json.loads(plain[1])}})}
        except (ValueError, IndexError):
            raise RunError([t("connection_bad")]) from None
    if words[:1] != ["add"]:
        return None
    env, headers, plain, url, at = {}, {}, [], "", 1
    while at < len(words):
        word, eq, inline = words[at].partition("=") if words[at].startswith("--") else (words[at], "", "")
        at += 1
        if word == "--" or not word.startswith("-") and len(plain) == 1:  # from here on it is the command of the server
            plain += words[at:] if word == "--" else words[at - 1:]
            break
        if not word.startswith("-"):
            plain.append(words[at - 1])
            continue
        value = inline if eq else words[at] if at < len(words) else ""
        at += 0 if eq else 1
        if word in ("-e", "--env"):
            values = [value]
            while not eq and at < len(words) and re.match(r"[A-Za-z_]\w*=", words[at]):  # -e A=1 B=2
                values.append(words[at])
                at += 1
            env.update(dict([one.partition("=")[::2] for one in values]))
        elif word in ("-H", "--header"):
            headers[value.partition(":")[0].strip()] = value.partition(":")[2].strip()
        elif word == "--url":
            url = value
        elif word not in ("-s", "--scope", "-t", "--transport", "--timeout"):  # a sign-in or a token that is not in the command
            raise RunError([t("addon_option", option=word)])
    name, rest = plain[0] if plain else "", plain[1:]
    if rest and re.match(r"https?://", rest[0]):
        url, rest = rest[0], []
    if not name or not (url or rest):
        raise RunError([t("connection_bad")])
    server = {"url": url, "headers": headers} if url else {"command": rest[0], "args": rest[1:], "env": env}
    return {"server": json.dumps({"mcpServers": {name: server}})}


def _asked(source: str) -> dict:
    """What an address, a command or a JSON names, as command() says it."""
    found = command(source)
    if found:
        return found
    if skills.GITHUB.match(source) and not source.startswith("{") and "githubcopilot" not in source:
        return {"source": source}
    _, found, _ = connections.parse(source)  # an address of a server, its command or its JSON; raises what is wrong
    if "command" in found and not source.startswith("{") and (len(found["command"]) < 2 or not (
            shutil.which(found["command"][0]) or found["command"][0] in ("npx", "uvx", "node", "bun", "bunx", "deno", "docker", "python", "python3"))):
        raise RunError([t("addon_unknown", name=source[:80])])  # words, not a command
    return {"server": source}


# --- the card --------------------------------------------------------------------------------------------------------------

def card(home: Path, addon_id=None, source=None) -> dict:
    """The texts of the card: {kind, title, description, where, installed}. They are those of the list, or the address that the user wrote."""
    if source is not None:
        if not isinstance(source, str) or len(source) > SOURCE_CHARS:
            raise RunError([t("bad_request")])
        asked = _asked(source.strip())
        if "id" not in asked:
            return {"kind": "connection" if "server" in asked else "plugin", "title": "", "description": "", "where": source.strip(), "installed": False}
        addon_id = asked["id"]
    key, entry = _known(home, addon_id)
    where = entry["command"] if _kind(key) == "hook" else entry.get("at") or (LISTS[key]["source"] if key in LISTS else "")
    return {"kind": _kind(key), "title": entry["title"], "description": entry["description"], "by": entry.get("by", ""), "where": where,
            "installed": _installed(home, key, entry), **({"service": entry["name"]} if key == "connection" else {})}


def _known(home: Path, addon_id) -> tuple[str, dict]:
    if isinstance(addon_id, str) and addon_id.startswith("*/"):  # a name without its list
        lists = index(home)
        found = next(((key, e) for key in LISTS if _kind(key) != "hook" for e in lists[key] if addon_id[2:] in (e["name"], e["title"])), None)
    else:
        found = _entry(home, addon_id)
    if found is None:
        raise RunError([t("addon_unknown", name=str(addon_id or "").rpartition("/")[2][:80])])
    return found


def look(home: Path, addon_id=None, source=None) -> dict:
    """What the user sees next: {"plugin": what plugins.find() or pick() gives}, {"skills": what skills.find() gives}, {"server": a text for the
    window of connections}, {"service": an id of the catalogue} or {"hook": the first fields of the window of a new hook}."""
    asked = _asked(source.strip()) if isinstance(source, str) and len(source) <= SOURCE_CHARS else {"id": addon_id}
    if "server" in asked:
        return {"server": asked["server"]}
    if "source" in asked:
        try:
            found = plugins.find(home, asked["source"])
        except RunError:
            return {"skills": skills.find(home, asked["source"])}  # raises why there is nothing
        return {"plugin": found}
    key, entry = _known(home, asked["id"])
    if key == "connection":
        return {"service": entry["name"]}
    if key == "registry":
        return {"plugin": plugins.show(home, registry.plugin(entry))}
    if key == "mehteran":
        return {"plugin": plugins.show(home, registry.own(entry["name"]))}
    if _kind(key) == "hook":
        return {"hook": {"library": entry["name"], "name": entry["title"], **{k: entry[k] for k in ("when", "command", "files", "feedback")}}}
    if _kind(key) == "skill":
        return {"skills": skills.find(home, entry["at"])}
    found = plugins.find(home, LISTS[key]["source"])
    if "directory" not in found:  # the list has only this one
        return {"plugin": found}
    one = next((p for p in found["directory"]["plugins"] if entry["title"] == p["title"]), None)
    if one is None:
        raise RunError([t("plugin_not_readable", name=entry["title"])])
    return {"plugin": plugins.pick(home, found["token"], one["index"])}


def installed(home: Path) -> list[dict]:
    """[{what, id, title}] of all that the user added. One that came with a plugin goes with the plugin."""
    return [*({"what": "plugin", "id": i, "title": p["title"]} for i, p in sorted(plugins._state(home).items())),
            *({"what": "connection", "id": c["id"], "title": c["name"]} for c in connections.load(home) if not c.get("plugin")),
            *({"what": "skill", "id": s["name"], "title": s["name"]} for s in skills.load(home) if not s["plugin"]),
            *({"what": "hook", "id": h["id"], "title": h["name"]} for h in hooks.load(home) if not h.get("plugin"))]


# --- a chat turn ------------------------------------------------------------------------------------------------------------

def said(messages: list[dict]) -> str:
    """The user's own words, the latest: an address that a model offers must stand here."""
    return BETWEEN.join(m["text"] for m in messages if m.get("role") == "user" and isinstance(m.get("text"), str))[-SAID_CHARS:]


def taken(folder: Path, answer: str = "") -> list[dict]:
    """The offers of a turn, in their order. A small model may only write the id of one that it found: this one is then offered."""
    out = []
    for file in sorted((Path(folder) / "offers").glob("*.json")):
        try:
            out.append(json.loads(file.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    if not out and answer:
        try:
            found = json.loads((Path(folder) / "found.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            found = []
        named = [addon_id for addon_id in found if re.search(rf"(?<![\w/-]){re.escape(addon_id)}(?![\w/-])", answer)]
        out = [{"kind": "addon", "id": addon_id} for addon_id in sorted(named, key=answer.index)[:1]]
    return out[:MAX_OFFERS]


def _wrote(said: str, source: str) -> bool:
    """The user wrote this address or command, as whole words of one message: not a part of a longer one, and not words of two messages.
    Arabic and East Asian letters may stand beside it: there a sentence has no space around an address."""
    one_line = lambda text: re.sub(r"(?:\\?\s)+", " ", text).strip()  # noqa: E731 - a command may go on after a "\\" at the end of a line
    found = rf"(?:(?<=[\s\"'`“”‘’«»(\[<>:\u0600-\uffef])|\A){re.escape(one_line(source))}(?=[.,;:!?…。،]*(?:[\s\"'`“”‘’«»)\]<>\u0600-\uffef]|\Z))"
    return any(re.search(found, one_line(message)) for message in said.split(BETWEEN))


class Client:
    """The tools for one turn (connections.Calls). folder: of the turn's tools; said: what said() gave."""
    tools = TOOLS
    names = {FIND, OFFER, DRAFT, HOOK, REMOVE}

    def __init__(self, home: Path, folder: str, said: str, outside: bool = True) -> None:
        """outside: the words of a search may go to the registry."""
        self.home, self.folder, self.said, self.outside = Path(home), Path(folder) / "offers", said, outside

    def call(self, name: str, arguments: dict) -> tuple[str, bool]:
        try:
            return {FIND: self._find, OFFER: self._offer, DRAFT: self._draft, HOOK: self._hook, REMOVE: self._remove}[name](arguments)
        except RunError as e:
            return str(e), True

    def _find(self, given: dict) -> tuple[str, bool]:
        words = str(given.get("words") or given.get("query") or "")[:300]
        if not words.strip():
            return '"words" is missing.', True
        found, published = search(self.home, words), []
        if self.outside:
            try:
                published = [item("registry", e) for e in registry.search(words)[:FOUND_REGISTRY]]
            except RunError:
                pass  # the lists still answer
        if not found and not published:
            return "Nothing fits. Try other English words, or ask the user for the address of the one that they mean.", False
        self.folder.parent.mkdir(parents=True, exist_ok=True)
        (self.folder.parent / "found.json").write_text(json.dumps([e["id"] for e in found if not _installed(self.home, *_known(self.home, e["id"]))] + [e["id"] for e in published]), encoding="utf-8")
        lines = [f"{e['id']} ({e['kind']}): {e['title']}. {e['description'][:220]}" for e in found]
        if published:
            lines += ["", "From the public registry, where anyone can publish. Offer one of these only when nothing above fits, and prefer the one that the service itself published:"]
            lines += [f"{e['id']} (connection, published by {e['by']}): {e['title']}. {e['description'][:220]}" for e in published]
        return nodes.wrap_data("add-ons", "\n".join(lines)), False

    def _seen(self) -> list:
        try:
            return json.loads((self.folder.parent / "found.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []

    def _keep(self, offer: dict) -> tuple[str, bool]:
        with _lock:
            self.folder.mkdir(parents=True, exist_ok=True)
            there = taken(self.folder.parent)
            again = next((n for n, one in enumerate(there) if offer["kind"] in ("skill", "hook") and one["kind"] == offer["kind"] and one.get("name") == offer.get("name")), None)
            if offer in there:
                return "The user sees this card already.", False
            if again is None and len(there) >= MAX_OFFERS:
                return f"A reply has at most {MAX_OFFERS} cards.", True
            target = self.folder / f"{len(there) if again is None else again}.json"
            tmp = target.with_suffix(".tmp")
            tmp.write_text(json.dumps(offer, ensure_ascii=False), encoding="utf-8")
            paths.replace(tmp, target)
        return "The user will see a card under your reply and decides there. Nothing is installed or saved yet: do not say that it is.", False

    def _offer(self, given: dict) -> tuple[str, bool]:
        source, addon_id = str(given.get("source") or "").strip(), str(given.get("id") or "").strip()
        if source and not addon_id:
            if len(source) > SOURCE_CHARS or not _wrote(self.said, source):
                return ("Only an address or a command that stands in a message of the user can be offered, exactly as it stands there. "
                        f"Use {FIND}, or ask the user to write it.", True)
            card(self.home, source=source)
            return self._keep({"kind": "addon", "source": source})
        if addon_id.startswith("registry/") and addon_id not in self._seen():  # not one that a page or a file names
            return f"Look for it with {FIND} first.", True
        key, entry = _known(self.home, addon_id)
        if _installed(self.home, key, entry):
            return "The user has this one already.", False
        return self._keep({"kind": "addon", "id": f"{key}/{entry['name']}"})

    def _draft(self, given: dict) -> tuple[str, bool]:
        name = "-".join(re.findall(r"[a-z0-9]+", project_chats.plain(str(given.get("name") or ""))))[:64].strip("-")  # "Toplantı notu": toplanti-notu
        name, description, text = skills.checked(name, given.get("description"), given.get("text"))
        if len(text) > DRAFT_CHARS:
            return f"The text is too long: at most {DRAFT_CHARS} characters.", True
        known = next((s for s in skills.load(self.home) if s["name"] == name), None)
        if known and known["source"] != "own":
            return f'The user has a skill "{name}" of somebody else. Choose another name.', True
        return self._keep({"kind": "skill", "name": name, "description": description, "text": text})

    def _hook(self, given: dict) -> tuple[str, bool]:
        found = hooks.checked(self.home, {**{key: str(given.get(key) or "") for key in ("name", "when", "command", "files")}, "feedback": str(given.get("feedback")).lower() == "true"})
        return self._keep({"kind": "hook", **{key: value for key, value in found.items() if key != "project"}})

    def _remove(self, given: dict) -> tuple[str, bool]:
        there, name = installed(self.home), project_chats.plain(str(given.get("name") or "").strip())
        named = [e for e in there if name in (project_chats.plain(e["id"]), project_chats.plain(e["title"]))] or \
            [e for e in there if name and (name in project_chats.plain(e["title"]) or project_chats.plain(e["title"]) in name)]
        if len(named) != 1:
            return nodes.wrap_data("add-ons", "\n".join(f"{e['title']} ({e['what']})" for e in named or there)) + (
                f"\n\nGive the name of one of these to {REMOVE}." if there else "The user has none."), not there
        return self._keep({"kind": "remove", "what": named[0]["what"], "id": named[0]["id"]})
