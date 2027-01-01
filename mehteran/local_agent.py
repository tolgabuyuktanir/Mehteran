"""A chat turn of a model that has no tools of its own (Ollama, a local server with an OpenAI-compatible API): Mehteran runs its tools.

run() asks the model, does the calls that it asks for, gives it the results and asks again, until it answers with no call.
The tools are the files of the chat's folder (folder_tools.py), the tasks for other models (asks.py), pictures (chat_media.py) and the user's connections
(connections.Calls, in this process: the same checks as for the command-line tools).

A local model has a small context, so everything has a share of it: the tools a quarter, one result a fifth. When the
connections have more tools than fit, the model gets those that share most words with the message, and find_tools to look
for the others. Old results give way first.
"""

from __future__ import annotations

import json
import re

from . import asks, chat_media
from .cards import Card

# The agent of a model that has no tools of its own: what such a model may do in a folder is what this agent can do.
CARD = Card("local-agent", "agent", "Mehteran", runs="local", cost="free", trust="builtin", access=("chat", "read", "edit"))
MAX_STEPS = 25   # times that the model may ask for tools in one turn
MAX_PARTS = 200  # of one tool's fields
REPEATS = 3      # the same call again and again ends the tools
WAITS = (asks.WAIT, chat_media.WAIT)
FIND = {"name": "find_tools", "description": "You have more tools than you see. Finds those that fit some English words, and gives them to you.",
        "inputSchema": {"type": "object", "properties": {"words": {"type": "string", "description": "For example: list issues"}}, "required": ["words"]}}
LEFT_OUT = "[Left out to fit your context. Call the tool again when you need it.]"
ENOUGH = "[No more tools in this turn. Answer the user now with what you have, and say what is missing.]"
ANSWER_NOW = "Answer my message now, in the language I wrote it in."


def words(text: str) -> set[str]:
    return set(re.findall(r"[^\W_]{3,}", text.lower()))


def plain(schema, root: dict | None = None, depth: int = 0, parts: list | None = None) -> dict:
    """A JSON Schema with the parts that a small model needs, in the form that the local servers read. It has an end, also for
    a schema that names itself again and again (parts: how many were written)."""
    root = root if root is not None else schema if isinstance(schema, dict) else {}
    parts = parts if parts is not None else []
    parts.append(1)
    if not isinstance(schema, dict) or depth > 5 or len(parts) > MAX_PARTS:
        return {"type": "string"}
    if isinstance(schema.get("$ref"), str):
        found = root
        for part in filter(None, schema["$ref"].removeprefix("#").split("/")):
            found = found.get(part) if isinstance(found, dict) else None
        return plain(found, root, depth + 1, parts)
    for key in ("anyOf", "oneOf", "allOf"):
        if isinstance(schema.get(key), list) and "type" not in schema:
            first = next((s for s in schema[key] if isinstance(s, dict) and s.get("type") != "null"), {})
            return plain({**first, **{k: v for k, v in schema.items() if k == "description"}}, root, depth + 1, parts)
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = next((k for k in kind if k != "null"), "string")
    out: dict = {"type": kind if isinstance(kind, str) else "object" if "properties" in schema else "string"}
    if isinstance(schema.get("description"), str):
        out["description"] = schema["description"][:200]
    if isinstance(schema.get("enum"), list):
        out["enum"] = schema["enum"][:50]
    if out["type"] == "array":
        out["items"] = plain(schema.get("items"), root, depth + 1, parts)
    if out["type"] == "object":
        given = schema.get("properties") if isinstance(schema.get("properties"), dict) else {}
        out["properties"] = {str(name): plain(value, root, depth + 1, parts) for name, value in given.items()}
        needed = schema.get("required")
        out["required"] = [name for name in needed if name in given] if isinstance(needed, list) else []
    return out


class Tools:
    """The tools of one turn. files: folder_tools.Files or None; calls: connections.Calls or None; request: what the user wrote;
    chars: the characters that the model's context holds."""

    def __init__(self, files, calls, request: str, chars: int) -> None:
        self.files, self.calls, self.limit = files, calls, chars // 5
        self.own = [self._short(tool) for tool in files.listing()] if files else []
        if calls:  # whole: a description may name the models
            self.own += [{**tool, "inputSchema": plain(tool["inputSchema"])} for tool in calls.own_tools()]
        self.all = {tool["name"]: self._short(tool) for tool in calls.listing()} if calls else {}
        self.room = chars // 4 - len(json.dumps(self.own))
        self.shown: list[str] = []
        ranked = self._rank(request)
        if sum(map(self._size, ranked)) > self.room:
            self.room -= len(json.dumps(FIND))
        for name in ranked:
            self._show(name)

    @staticmethod
    def _short(tool: dict) -> dict:
        return {"name": tool["name"], "description": tool["description"][:500], "inputSchema": plain(tool["inputSchema"])}

    def _size(self, name: str) -> int:
        return len(json.dumps(self.all[name])) + 40

    def _rank(self, request: str) -> list[str]:
        """The names of the connections' tools, first those that share most words with the request."""
        asked = words(request)
        return sorted(self.all, key=lambda name: -(3 * len(asked & words(name)) + len(asked & words(self.all[name]["description"]))))

    def _show(self, name: str) -> bool:
        if name not in self.shown and self._size(name) + sum(map(self._size, self.shown)) <= self.room:
            self.shown.append(name)
        return name in self.shown

    def definitions(self) -> list[dict]:
        return [*self.own, *(self.all[name] for name in self.all if name in self.shown), *([FIND] if len(self.shown) < len(self.all) else [])]

    def call(self, name: str, arguments) -> str:
        """The text that the model gets."""
        if not isinstance(arguments, dict):
            return "The call failed: its arguments are not a JSON object."
        if name == FIND["name"] and self.all:
            return self._find(str(arguments.get("words") or ""))
        if self.calls and self.calls.has(name):
            text, _ = self.calls.call(name, arguments)
        elif any(tool["name"] == name for tool in self.own):
            text, _ = self.files.call(name, arguments)
        else:
            return "There is no such tool. Your tools: " + ", ".join(tool["name"] for tool in self.definitions())
        return text if len(text) <= self.limit + 200 else text[:self.limit] + "\n[The rest was left out: it does not fit your context. Ask for less.]"

    def _find(self, asked: str) -> str:
        found = [name for name in self._rank(asked) if words(asked) & (words(name) | words(self.all[name]["description"]))][:6]
        if not found:
            return "Nothing fits these words. The connections have: " + ", ".join(self.all)[:self.limit]
        kept, self.shown = self.shown, []  # what was found comes first, then what was there, as far as it fits
        for name in [*found, *kept]:
            self._show(name)
        return "You have these tools now:\n" + "\n".join(f"{name}: {self.all[name]['description'][:150]}" for name in found if name in self.shown)


def fit(messages: list[dict], chars: int) -> list[dict]:
    """The messages with the oldest results (and the long texts of old calls) left out until they fit. The last ones stay."""
    def size(message: dict) -> int:
        return len(message.get("content") or "") + sum(len(json.dumps(c["arguments"], ensure_ascii=False)) for c in message.get("calls") or [])
    out, total = list(messages), sum(map(size, messages))
    last = max((n for n, m in enumerate(out) if m.get("calls")), default=0)
    for n, message in enumerate(out[:last]):
        if total <= chars:
            break
        before = size(message)
        if message["role"] == "tool" and before > len(LEFT_OUT):
            out[n] = {**message, "content": LEFT_OUT}
        elif message.get("calls") and before > 500:
            out[n] = {**message, "calls": [{**c, "arguments": {k: LEFT_OUT if isinstance(v, str) and len(v) > 200 else v for k, v in c["arguments"].items()}
                                           if isinstance(c["arguments"], dict) else {}} for c in message["calls"]]}
        total -= before - size(out[n])
    return out


def run(ask, messages: list[dict], tools: Tools, chars: int, on_tool, news=lambda: "") -> str:
    """The answer of the turn. ask(messages, definitions) -> (text, calls [{"id", "name", "arguments"}], the model's thinking). on_tool(name)
    is told each call. messages get two more kinds: an assistant message with "calls" and "thinking", and {"role": "tool", "name", "id", "content"}.
    news(): what the model should know now besides the result of its call ("" for nothing)."""
    messages, seen, over = list(messages), {}, False
    for step in range(MAX_STEPS + 2):
        text, calls, thinking = ask(fit(messages, chars), [] if over else tools.definitions())
        if over or not calls:
            if text or over:
                return text
            messages.append({"role": "user", "content": ANSWER_NOW})  # small models end some turns with no word after the last result
            over = True
            continue
        messages.append({"role": "assistant", "content": text, "calls": calls, "thinking": thinking})
        for call in calls:
            key = json.dumps([call["name"], call["arguments"]], sort_keys=True)
            seen[key] = seen.get(key, 0) + (call["name"] not in WAITS)  # to wait again is no loop
            on_tool(call["name"])
            messages.append({"role": "tool", "name": call["name"], "id": call["id"], "content": tools.call(call["name"], call["arguments"])})
            if told := news():
                messages[-1]["content"] += f"\n\n{told}"
        if step >= MAX_STEPS - 1 or max(seen.values()) >= REPEATS:
            over = True
            messages[-1]["content"] += f"\n{ENOUGH}"
    return ""
