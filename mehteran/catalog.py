"""The list in Setup > Add: everything that the user can add, by kind and by group, with a search, page by page.

- The lists of addons.py (what comes with Mehteran, the plugins and skills of Claude Code, Codex, Anthropic and OpenAI, and the connections that Mehteran names) are
  here on this computer: they are searched, sorted and counted here.
- The public registry of MCP servers has too many entries to keep. A search asks it for the names with the words (registry.search), and what
  it gave stays in the memory for a while, so that turning a page asks nothing. Without words or a group, the page "Connections" goes through the
  registry as it stands there, one page after the other: it does not say how many there are.
- A group is a set of words that stand in the name or the description. Nobody sorts the entries, so one may be missing or in two groups.
"""

from __future__ import annotations

import re
from pathlib import Path

from . import addons, project_chats, registry
from .engine import RunError
from .i18n import t

PAGE = 20
KINDS = ("all", "connection", "plugin", "skill", "hook")
# A group: (the words that put an entry into it, the names that the registry is asked for).
GROUPS = {name: (re.compile(rf"\b(?:{words})", re.I), asked) for name, words, asked in (
    ("code", r"code|coding|git|github|gitlab|developer|debug|lint|refactor|test|typescript|javascript|python|rust|java|php|swift|compiler|sdk|frontend|backend|devops|deploy|ci/cd|pull request|lsp",
     "github gitlab code"),
    ("documents", r"documents?\b|docs\b|pdf|word\b|docx|excel|xlsx|spreadsheet|powerpoint|pptx|slides|presentation|notes?\b|notion|obsidian|confluence|wiki|markdown|google drive|knowledge base",
     "pdf notion docs"),
    ("data", r"database|sql|postgres|mysql|sqlite|mongo|redis|supabase|bigquery|snowflake|clickhouse|warehouse|vector|qdrant|pinecone|elasticsearch|analytics|dataset", "postgres sqlite database"),
    ("design", r"designs?\b|designers?\b|figma|canva|sketch\b|image|photo|video|drawing|diagram|\bui\b|\bux\b|css|creative|creativity|brand|animation|3d|blender", "figma design image"),
    ("communication", r"slack|e-?mail|gmail|outlook|discord|telegram|whatsapp|teams\b|chat\b|messag|calendar|meeting|zoom|communication|sms\b|crm|customer support", "slack email calendar"),
)}


def _in(group: str, entry: dict) -> bool:
    if not group:
        return True
    text = f"{entry['name']} {entry['title']} {entry['description']} {entry.get('category', '')}"
    return GROUPS[group][0].search(re.sub(r"claude code|codex", "", text, flags=re.I)) is not None  # the name of the tool is not what it is for


def _own(home: Path, kind: str, group: str, words: str) -> list[tuple[str, dict]]:
    """[(list, entry)] on this computer: the best first, and without words what comes with Mehteran first (addons.LIBRARY), then the connections
    that it names, then by the alphabet."""
    found = [(key, e) for key, e in addons.everything(home) if kind in ("all", addons._kind(key)) and _in(group, e)]
    first = lambda key: 0 if addons.LISTS.get(key, {}).get("local") else 1 if key not in addons.LISTS else 2  # noqa: E731
    return addons.best(found, words) if words else sorted(found, key=lambda one: (first(one[0]), project_chats.plain(one[1]["title"])))


def page(home: Path, kind="all", group="", words="", at="") -> dict:
    """{"items", "number", "pages" (0: not known), "next", "problem"}. at: "" for the first page, else the "next" of the page before it.
    problem: why the registry gave nothing."""
    if kind not in KINDS or not isinstance(group, str) or group and group not in GROUPS or not isinstance(words, str) or len(words) > 300 \
            or not isinstance(at, str) or len(at) > 600:
        raise RunError([t("bad_request")])
    words, (number, _, cursor) = words.strip(), at.partition(":")
    if number and not re.fullmatch(r"[1-9]\d{0,4}", number):
        raise RunError([t("bad_request")])
    number, pages, problem, published = int(number or 1), 0, "", []
    walk = kind == "connection" and not words and not group  # through the registry as it stands
    try:
        if walk:
            published, cursor = registry.listed(cursor, PAGE)
        elif kind in ("all", "connection") and (words or group):
            published = [e for e in registry.search(words or GROUPS[group][1]) if not words or _in(group, e)]
    except RunError as e:
        cursor, problem = "", str(e)
    found = (_own(home, kind, group, words) if not walk or number == 1 else []) + [("registry", e) for e in published]
    if walk:
        after = f"{number + 1}:{cursor}" if cursor else ""
    else:
        pages = max(1, -(-len(found) // PAGE))
        found, after = found[(number - 1) * PAGE:number * PAGE], str(number + 1) if number < pages else ""
    return {"items": [{**addons.item(key, e), "installed": addons._installed(home, key, e)} for key, e in found],
            "number": number, "pages": pages, "next": after, "problem": problem}
