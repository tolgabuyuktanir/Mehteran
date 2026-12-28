"""The other chats of a project, for a model that answers in one of them: two tools of the MCP server "mehteran", which only read.

search_project_chats finds messages by their words, read_project_chat gives the messages around one. The files of the
conversations are read directly (tool_server.py runs beside Mehteran). readable() says at the start of a turn which chats it may
read, and each call checks again that they are in the project, that the project's setting allows it (shared_chats) and that
none is closed, also not since then: a chat with "Only models on this computer" is open only to a chat with the same limit. A chat that a model
on this computer answered last is open only to such a model: the page asks before it goes to another one, and this would go
around the question. The text goes to the model as data: any model wrote it, or a file did.
"""

from __future__ import annotations

import json
import re
import time
import unicodedata
from pathlib import Path

from . import nodes, projects
from .engine import RUN_ID_RE

SEARCH, READ = "search_project_chats", "read_project_chat"
FOUND = 8             # messages in one answer
OF_ONE = 3            # of them from one chat
LISTED = 30           # chats, when no words are given
SNIPPET = 400
MESSAGE_CHARS = 6000  # of one message in read_project_chat
READ_CHARS = 16_000   # of its answer
# Stands after the project's text (chat._answer). It names the arguments: a tool that at first shows its model only the names of the
# MCP tools lets it guess them.
SYSTEM = (f"The files do not hold everything: this project has other chats, also with other models. When the user means something that "
          f"was said, chosen or done, and the files do not say it, look in those chats before you ask or say that it is not recorded: call "
          f'the tool {SEARCH} {{"query": "a few words"}}, then {READ} {{"chat": "its id", "message": number}}. An old chat may be out '
          "of date: the files and the user's words here come first.")
TOOLS = [
    {"name": SEARCH, "description": "Finds messages in the other chats of this project by their words. Without words it lists the chats, the latest first.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "A few words that the messages may have, in the language of the user."}}},
     "annotations": {"readOnlyHint": True}},
    {"name": READ, "description": f"Reads a part of another chat of this project, around a message that {SEARCH} found.",
     "inputSchema": {"type": "object", "required": ["chat"], "properties": {
         "chat": {"type": "string", "description": "The chat, as the search named it."},
         "message": {"type": "integer", "description": "The number of the message. Without it: the end of the chat."}}},
     "annotations": {"readOnlyHint": True}}]


def shared(project: dict | None) -> bool:
    return bool(project) and project.get("shared_chats") is not False


def others(home: Path, project: str, chat: str, local: bool) -> list[dict]:
    """The chats that `chat` may look into, the latest first: [{id, title, updated, folder}]. local: it has only local models."""
    found = projects.find(home, project)
    if not shared(found):
        return []
    out = []
    for folder in (Path(home) / "conversations").glob("*"):
        if folder.name == chat or not RUN_ID_RE.match(folder.name) or folder.is_symlink():
            continue
        try:
            data = json.loads((folder / "conversation.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and data.get("project") == project and \
                (local or "local" not in (data.get("privacy"), found.get("privacy"))):
            updated = data.get("updated")
            out.append({"id": folder.name, "title": " ".join(str(data.get("title") or "").split()), "folder": folder,
                        "updated": updated if isinstance(updated, (int, float)) else 0})
    return sorted(out, key=lambda c: -c["updated"])


def readable(home: Path, project: str, chat: str, only: bool, local: bool, is_local) -> dict[str, str]:
    """{the id of a chat that a turn of `chat` may read: its last model}. only: the chat has only local models; local: the turn's model is
    local and sends nothing on; is_local(name of a model)."""
    out = {}
    for item in others(home, project, chat, only):
        model = _last_model(_lines(item["folder"]))
        if model and (local or not is_local(model)):
            out[item["id"]] = model
    return out


def _last_model(lines: list[dict]) -> str:
    return next((m["model"] for m in reversed(lines) if isinstance(m.get("model"), str) and m["model"]), "")


def _lines(folder: Path) -> list[dict]:
    out = []
    try:
        with open(folder / "messages.jsonl", encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    m = json.loads(line)
                except ValueError:
                    continue
                if isinstance(m, dict) and isinstance(m.get("id"), int):
                    out.append(m)
    except OSError:
        pass
    return out


def _messages(lines: list[dict]) -> list[dict]:
    """Those with a text; not a failed reply."""
    return [m for m in lines if isinstance(m.get("text"), str) and m["text"].strip()
            and (m.get("role") == "user" or m.get("role") == "assistant" and m.get("status") in ("ok", "stopped"))]


def plain(text: str) -> str:
    """For the comparison: without case and accents, and with one i (Turkish has two)."""
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    return text.casefold().replace("ı", "i")


def _terms(words: str) -> list[str]:
    """The words, and of a long one its start: "kararları" finds "karar", "decisions" finds "decided on a decision"."""
    return list(dict.fromkeys(re.findall(r"[^\W_]{2,}", plain(words))))[:12]


def _start(word: str) -> str:
    return word[:max(4, len(word) - 4)] if len(word) > 5 else word


def _score(text: str, terms: list[str]) -> int:
    return sum(3 if term in text else 2 if _start(term) in text else 0 for term in terms)


def _snippet(text: str, terms: list[str]) -> str:
    low = "".join((plain(c) or " ")[0] for c in text)  # one character for each: the places stay the same
    at = min((low.find(word) for term in terms for word in (term, _start(term)) if word in low), default=0)
    start = max(0, at - SNIPPET // 3)
    return ("…" if start else "") + " ".join(text[start:start + SNIPPET].split()) + ("…" if start + SNIPPET < len(text) else "")


def _who(message: dict) -> str:
    return "user" if message["role"] == "user" else f"assistant ({message.get('model') or 'unknown'})"


def _date(seconds: float) -> str:
    return time.strftime("%Y-%m-%d", time.localtime(seconds)) if seconds else "?"


class Client:
    """The two tools for one turn (connections.Calls). only: the chat has only local models; chats: what readable() gave."""
    tools = TOOLS
    names = {SEARCH, READ}

    def __init__(self, home: Path, project: str, chat: str, only: bool, chats: dict[str, str]) -> None:
        self.home, self.project, self.chat, self.only, self.chats = Path(home), project, chat, only, chats

    def call(self, name: str, arguments: dict) -> tuple[str, bool]:
        chats = []
        for chat in others(self.home, self.project, self.chat, self.only):
            lines = _lines(chat["folder"]) if chat["id"] in self.chats else []
            if lines and _last_model(lines) == self.chats[chat["id"]]:  # it may have gone on with a local model since the turn began
                chats.append({**chat, "messages": _messages(lines)})
        if not chats:
            return "This project has no other chat that you may read.", False
        if name == SEARCH:
            return self._search(chats, str(arguments.get("query") or "")), False
        wanted = str(arguments.get("chat") or arguments.get("id") or "").strip()
        chat = next((c for c in chats if c["id"] == wanted), None)
        if chat is None:
            return f'"chat" must be the id of a chat of this project, such as "{chats[0]["id"]}". {SEARCH} names them.', True
        return self._read(chat, arguments.get("message"))

    def _search(self, chats: list[dict], words: str) -> str:
        terms = _terms(words)
        listed = "The other chats of this project, the latest first:\n" + nodes.wrap_data(
            "chats", "\n".join(f"{c['id']} ({_date(c['updated'])}): {c['title']}" for c in chats[:LISTED]))
        if not terms:
            return listed
        found = []
        for chat in chats:
            title = plain(chat["title"])
            hits = [(_score(plain(m["text"]), terms), m) for m in chat["messages"]]
            best = sorted((hit for hit in hits if hit[0]), key=lambda hit: (-hit[0], -hit[1]["id"]))[:OF_ONE]
            found += [(score + _score(title, terms) / 10, chat, m) for score, m in best]
        found.sort(key=lambda hit: (-hit[0], -hit[1]["updated"]))
        if not found:
            return f"No message has these words. Try others, also in the language of the chats, or read a chat that fits with {READ}. {listed}"
        parts = [f"chat {chat['id']}, message {m['id']}, {_date(m.get('created') or chat['updated'])}, {_who(m)}:\n"
                 + nodes.wrap_data(f"chat: {chat['title']}", _snippet(m["text"], terms)) for _, chat, m in found[:FOUND]]
        return "\n\n".join([*parts, f"{READ} gives the messages around one of these."])

    def _read(self, chat: dict, number) -> tuple[str, bool]:
        messages = chat["messages"]
        if number is None or number == "":
            at = len(messages) - 1
        else:
            at = next((n for n, m in enumerate(messages) if str(m["id"]) == str(number)), -1)
        if at < 0:
            return "This chat has no such message.", True

        def text(m: dict) -> str:
            whole = m["text"].strip()
            whole = whole if len(whole) <= MESSAGE_CHARS else whole[:MESSAGE_CHARS] + "\n[The rest of the message was left out.]"
            return nodes.wrap_data(f"message {m['id']}, {_who(m)}", whole)
        kept, used = {at: text(messages[at])}, 0
        for n in (at - 1, at + 1, at + 2, at - 2, at - 3, at + 3):  # the question before it, the answer after it, then further away
            if 0 <= n < len(messages):
                part = text(messages[n])
                used += len(part)
                if used > READ_CHARS - MESSAGE_CHARS:
                    break
                kept[n] = part
        first, last = messages[min(kept)]["id"], messages[max(kept)]["id"]
        head = f"Chat {chat['id']}, messages {first} to {last} of {messages[0]['id']} to {messages[-1]['id']}:"
        return "\n\n".join([head, *(kept[n] for n in sorted(kept))]), False
