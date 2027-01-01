"""What a command-line AI tool prints while it works, as readable text in the node's live log (mehteran/worker.py).

The adapter's call (mehteran/providers/base.py run) gives each line of the tool's stdout as it arrives. A tool that
prints stream-json (Claude Code, Antigravity CLI: the adapter's stream_json) prints JSON events: only their text is shown, and a tool use as a short line
("· tool: Read"). Any other tool's lines are shown as they are. The answer that the call returns does not change.

A chat turn has a second reader, ChatOutput: it writes the reply alone to the turn's stream file (no headers, no time
stamps, no tool lines; the chat page shows that file while the turn runs) and collects the names of the tools used.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from mehteran import livelog
from mehteran.providers import acp

def acp_update(event: dict) -> dict:
    """The update in a message of the Agent Client Protocol (providers/acp.py), {} for any other event."""
    params = event.get("params") if event.get("method") == "session/update" else None
    update = params.get("update") if isinstance(params, dict) else None
    return update if isinstance(update, dict) else {}


def acp_text(update: dict) -> str:
    content = update.get("content") if update.get("sessionUpdate") == "agent_message_chunk" else None
    return str(content.get("text") or "") if isinstance(content, dict) else ""


FLUSH_AT = 200  # characters without a line end that are written before the line ends
_SPACE = re.compile(r"\s+")
STEPS_KEPT = 12      # the last tool steps of a turn that the chat page shows while it waits
STEPS_NOTED = 60     # those that result.json has: the model that takes over at a usage limit gets them (handover.py)
DETAIL_CHARS = 120
# The input of a tool call that says best what it does, in this order ("description": Claude Code's own words for a command).
DETAIL_KEYS = ("description", "file_path", "notebook_path", "pattern", "query", "url", "command", "path", "skill", "prompt")
_GIVEN_SECRET = re.compile(r"((?:token|secret|password|passwd|api[_-]?key)[\"']?\s*[=:]\s*)[\"']?[^\s\"'&]+", re.I)  # in a command or an address


def step_detail(given) -> str:
    """A short line on what a tool call does (a file, a search, a command), with secrets hidden; "" when nothing fits."""
    if isinstance(given, str):
        text = given
    elif isinstance(given, dict):
        text = next((given[key] for key in DETAIL_KEYS if isinstance(given.get(key), str) and given[key].strip()), "")
    else:
        return ""
    text = _GIVEN_SECRET.sub(r"\1[hidden]", livelog.redact(" ".join(text.split())))
    return text if len(text) <= DETAIL_CHARS else text[:DETAIL_CHARS - 1] + "…"


TAIL_LINES, TAIL_CHARS = 4, 400  # of a command's output under its step
COMMAND_TOOLS = ("Bash", "PowerShell")


# What tells that a command's sandbox kept it off the network. Claude Code adds a block at the end of the output, also of a
# command that ended well. Without it (ssh) only a command that failed because it found no address counts.
_VIOLATIONS = re.compile(r"<sandbox_violations>((?:(?!<sandbox_violations>).)*)</sandbox_violations>\s*\Z", re.S)
_NO_NETWORK = re.compile(r"could not resolve host|nodename nor servname|getaddrinfo|ENOTFOUND|EAI_AGAIN|network is unreachable", re.I)


def off_network(content, failed: bool) -> bool:
    """Does the output of a command say that it did not reach the network? The caller knows whether the command ran in a sandbox.
    Only a hint: a command can print the same. So the page shows none of the output, and nothing changes without the user's click."""
    text = output_text(content)
    block = _VIOLATIONS.search(text)
    return block is not None and "deny network-outbound" in block[1] or failed and bool(_NO_NETWORK.search(text))


def output_text(content) -> str:
    """The output of a command as one text: it comes as a text, or as a list of text blocks (Claude Code, the Agent Client Protocol)."""
    if isinstance(content, list):
        parts = []
        for block in content:
            inner = block.get("content") if isinstance(block, dict) and isinstance(block.get("content"), dict) else block
            if isinstance(inner, dict) and isinstance(inner.get("text"), str):
                parts.append(inner["text"])
        content = "\n".join(parts)
    return content if isinstance(content, str) else ""


def output_tail(content) -> str:
    """The last lines of a command's output, with secrets hidden; "" when there is no text."""
    lines = [line.rstrip() for line in output_text(content).splitlines() if line.strip()][-TAIL_LINES:]
    text = _GIVEN_SECRET.sub(r"\1[hidden]", livelog.redact("\n".join(lines)))
    return text if len(text) <= TAIL_CHARS else "…" + text[-(TAIL_CHARS - 1):]


def uses_stream_json(command: list) -> bool:
    """True when the command asks the tool for stream-json output (--output-format stream-json)."""
    return any(a == "--output-format" and b == "stream-json" for a, b in zip(command, command[1:]))


class EventText:
    """The readable text of stream-json events, one line at a time.

    Claude Code: the text of assistant messages ("assistant" events; with --include-partial-messages the text
    deltas of "stream_event" events instead), tool uses, and the error of a failed "result".
    Antigravity CLI: the text deltas of "step_update" events and the error of a failed "result".
    The Agent Client Protocol: the text of "agent_message_chunk", and each "tool_call" with its title."""

    def __init__(self) -> None:
        self.partial = False  # text deltas were seen: the whole messages repeat them

    def feed(self, line: str) -> str:
        try:
            event = json.loads(line)
        except ValueError:
            return line if line.strip() else ""
        if not isinstance(event, dict):
            return ""
        if update := acp_update(event):
            if update.get("sessionUpdate") == "tool_call":
                return f"\n· tool: {' '.join(str(update.get('title') or acp.tool_name(update)).split())[:200]}\n"
            return acp_text(update)
        kind = event.get("type")
        if kind == "stream_event":
            return self._partial(event.get("event") or {})
        if kind == "assistant" and not self.partial:
            return "".join(self._block(block) for block in (event.get("message") or {}).get("content") or []
                           if isinstance(block, dict))
        if kind == "result" and event.get("is_error"):
            return f"\n· {event.get('result') or event.get('subtype') or 'error'}\n"
        if event.get("event") == "step_update":
            delta = (event.get("step_update") or {}).get("text_delta")
            return delta if isinstance(delta, str) else ""
        if event.get("event") == "result":
            result = event.get("result") if isinstance(event.get("result"), dict) else {}
            if result.get("status") != "SUCCESS" or result.get("error"):
                return f"\n· {result.get('error') or result.get('status') or 'error'}\n"
        return ""

    def _partial(self, event: dict) -> str:
        if event.get("type") == "content_block_delta":
            delta = event.get("delta") or {}
            if delta.get("type") == "text_delta" and isinstance(delta.get("text"), str):
                self.partial = True
                return delta["text"]
        if event.get("type") == "content_block_start":
            block = event.get("content_block") or {}
            if block.get("type") == "tool_use":
                self.partial = True
                return self._block(block)
        return ""

    @staticmethod
    def _block(block: dict) -> str:
        if block.get("type") == "text" and isinstance(block.get("text"), str):
            return block["text"]
        if block.get("type") == "tool_use":
            return f"\n· tool: {block.get('name') or '?'}\n"
        return ""


class LiveOutput:
    """Writes the tool's output to the live log as it arrives (feed is the on_output of providers.base.run).

    Text is written by whole lines, so that livelog.redact sees a secret whole; a long line without a line end is
    written up to its last word but one. prefix (e.g. "part 3: ") goes in front of each line, and then only whole
    lines are written: the parts of a loop share one log."""

    def __init__(self, log: Path, command: list, prefix: str = "", stream_json: bool | None = None) -> None:
        self.log, self.prefix = log, prefix
        stream_json = uses_stream_json(command) if stream_json is None else stream_json
        self.events = EventText() if stream_json else None
        self.pending = ""
        self.shown: list[str] = []

    def feed(self, line: str) -> None:
        text = self.events.feed(line) if self.events else line
        if not text:
            return
        self.shown.append(text)
        self.pending += text
        end = self.pending.rfind("\n") + 1
        if not end and not self.prefix and len(self.pending) > FLUSH_AT:
            words = [m.start() for m in _SPACE.finditer(self.pending)]
            end = words[-2] if len(words) > 1 else 0
        if end:
            self._write(self.pending[:end])
            self.pending = self.pending[end:]

    def close(self) -> str:
        """Writes what is left and returns all the text shown."""
        if self.pending:
            self._write(self.pending + "\n")
            self.pending = ""
        return "".join(self.shown)

    def _write(self, text: str) -> None:
        if self.prefix:
            text = "".join(self.prefix + line for line in text.splitlines(True))
        livelog.append(self.log, text)


def same_text(shown: str, answer: str) -> bool:
    """True when the shown text ends with the answer (spaces and line ends aside): the log has the answer already."""
    answer = " ".join(answer.split())
    return bool(answer) and " ".join(shown.split()).endswith(answer)


class ChatEvents:
    """The reply text in stream-json events, and the tools used, for a chat turn.

    Claude Code: the text deltas and tool starts of "stream_event" events (--include-partial-messages); when there
    are none, the whole "assistant" messages. Events of a subagent ("parent_tool_use_id") are not the reply.
    Antigravity CLI: "step_update" events: "text_delta", and a step of type "tool" with its "tool_name".
    The Agent Client Protocol: "agent_message_chunk" (a new messageId starts a new paragraph) and "tool_call".
    Text that is not an event, thinking and errors give nothing: the error of a failed turn has its own place.

    calls: the last tool steps, [{"name", "detail", "at", "seconds"}] ("seconds" is None while the step runs; a command's step
    gets "tail", the end of its output, when it ends); a step ends
    with its result (Claude Code: a "tool_result" of the "user" event; ACP: "tool_call_update" completed or failed;
    Antigravity: the step's DONE). changes counts what changed in tools and calls.
    off_network: a command said that it did not reach the network (off_network)."""

    def __init__(self) -> None:
        self.partial = False             # text deltas were seen: the whole messages repeat them
        self.tools: dict[str, int] = {}  # name -> times used, in the order of first use
        self.steps: set = set()          # Antigravity tool steps counted (each comes as ACTIVE, then DONE)
        self.calls: list[dict] = []
        self.keys: dict = {}             # the id of a running step -> its entry in calls
        self.commands: set = set()       # the ids of the running steps that are commands: their output's end is kept
        self.off_network = False
        self.changes = 0
        self.gap = False                 # a tool ran since the last text: the next text starts a new paragraph
        self.message = None              # the messageId of the last ACP text
        self.end = ""                    # how the text so far ends ("": no text yet)

    def feed(self, line: str) -> str:
        try:
            event = json.loads(line)
        except ValueError:
            return ""
        if not isinstance(event, dict) or event.get("parent_tool_use_id"):
            return ""
        if update := acp_update(event):
            kind, key = update.get("sessionUpdate"), update.get("toolCallId")
            if kind == "tool_call":
                name = acp.tool_name(update)
                title = step_detail(update.get("title"))
                self._tool(name, key, title if title != name else "", command=update.get("kind") == "execute")
            if kind in ("tool_call", "tool_call_update") and update.get("status") in ("completed", "failed"):
                raw = update.get("rawOutput")  # Antigravity: "completed" also for a command that failed, with its exit code
                self._done(key, update.get("content"), update["status"] == "failed" or isinstance(raw, dict) and raw.get("exit_code") not in (None, 0))
            text = acp_text(update)
            if text and update.get("messageId") != self.message:
                self.gap, self.message = self.gap or bool(self.end), update.get("messageId")
            return self._text(text)
        kind = event.get("type")
        if kind == "stream_event":
            inner = event.get("event") if isinstance(event.get("event"), dict) else {}
            if inner.get("type") == "content_block_delta":
                delta = inner.get("delta") or {}
                if delta.get("type") == "text_delta" and isinstance(delta.get("text"), str):
                    self.partial = True
                    return self._text(delta["text"])
            if inner.get("type") == "content_block_start":
                block = inner.get("content_block") or {}
                if block.get("type") == "tool_use":
                    self.partial = True
                    self._tool(block.get("name"), block.get("id"), step_detail(block.get("input")))
            return ""
        if kind == "assistant":
            out = ""
            for block in (event.get("message") or {}).get("content") or []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "text" and isinstance(block.get("text"), str) and not self.partial:
                    out += self._text(block["text"])
                elif block.get("type") == "tool_use" and self.partial:  # its start was seen; its input is whole only now
                    self._detail(block.get("id"), step_detail(block.get("input")))
                elif block.get("type") == "tool_use":
                    self._tool(block.get("name"), block.get("id"), step_detail(block.get("input")))
            return out
        if kind == "user":
            for block in (event.get("message") or {}).get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    self._done(block.get("tool_use_id"), block.get("content"), block.get("is_error") is True)
            return ""
        if event.get("event") == "step_update":
            step = event.get("step_update") if isinstance(event.get("step_update"), dict) else {}
            key = ("step", step.get("step_index"))
            if step.get("step_type") == "tool" and step.get("step_index") not in self.steps:
                self.steps.add(step.get("step_index"))
                self._tool(step.get("tool_name"), key)
            if step.get("step_type") == "tool" and step.get("state") == "DONE":
                self._done(key)
            delta = step.get("text_delta")
            return self._text(delta) if isinstance(delta, str) else ""
        return ""

    def _text(self, text: str) -> str:
        if not text:
            return ""
        if self.gap:
            text = ("" if self.end.endswith("\n\n") else "\n" if self.end.endswith("\n") else "\n\n") + text
            self.gap = False
        self.end = (self.end + text)[-2:]
        return text

    def _tool(self, name, key=None, detail: str = "", command: bool = False) -> None:
        if isinstance(name, str) and name:
            self.tools[name] = self.tools.get(name, 0) + 1
            self.gap = bool(self.end)
            entry = {"name": name, "detail": detail, "at": time.time(), "seconds": None}
            if (command or name in COMMAND_TOOLS) and key is not None:
                self.commands.add(key)
            self.calls = [*self.calls, entry][-STEPS_NOTED:]
            if key is not None:
                self.keys[key] = entry
            self.changes += 1

    def _detail(self, key, detail: str) -> None:
        entry = self.keys.get(key) if key is not None else None
        if entry is not None and detail and entry["detail"] != detail:
            entry["detail"] = detail
            self.changes += 1

    def _done(self, key, output=None, failed: bool = False) -> None:
        """A step ends; a command's step keeps the end of its output (output_tail)."""
        entry = self.keys.pop(key, None) if key is not None else None
        if entry is not None:
            entry["seconds"] = round(time.time() - entry["at"], 1)
            tail = output_tail(output) if key in self.commands else ""
            self.off_network = self.off_network or key in self.commands and off_network(output, failed)
            self.commands.discard(key)
            if tail:
                entry["tail"] = tail
            self.changes += 1


class Thoughts:
    """Leaves out a reasoning model's notes (<think>...</think>) from text that arrives in pieces; a piece may end in
    the middle of a tag, so the end of the text waits until it cannot be one."""

    OPEN, CLOSE = "<think>", "</think>"

    def __init__(self) -> None:
        self.inside = False
        self.held = ""

    def feed(self, piece: str) -> str:
        text, out = self.held + piece, ""
        while True:
            tag = self.CLOSE if self.inside else self.OPEN
            at = text.find(tag)
            if at < 0:
                break
            out += "" if self.inside else text[:at]
            text, self.inside = text[at + len(tag):], not self.inside
        keep = next((n for n in range(min(len(tag) - 1, len(text)), 0, -1) if tag.startswith(text[-n:])), 0)
        self.held = text[len(text) - keep:]
        return out + ("" if self.inside else text[:len(text) - keep])

    def close(self) -> str:
        left, self.held = ("" if self.inside else self.held), ""
        return left


class ChatOutput:
    """The reply of a chat turn as it arrives, appended to the turn's stream file.

    feed(line): a line of a command-line tool's stdout (only a stream-json tool gives text before the end).
    text(piece): a piece of a local model's answer. tool(name): a tool that Mehteran runs for it. finish(answer): the turn ended well; a tool that showed nothing
    while it worked gets its whole answer written now. on_tool() is called when a tool use is seen; uses: the
    names of the tools and how often each was used, in the order of first use; calls: the last steps (ChatEvents)."""

    def __init__(self, stream: Path, stream_json: bool = False, on_tool=None) -> None:
        self.stream, self.on_tool = stream, on_tool
        self.events = ChatEvents() if stream_json else None
        self.own = ChatEvents()  # of a turn whose tools Mehteran runs itself (local_agent.py)
        self.thoughts = Thoughts()
        self.wrote = False

    @property
    def uses(self) -> dict[str, int]:
        return (self.events or self.own).tools

    @property
    def calls(self) -> list[dict]:
        return [dict(entry) for entry in (self.events or self.own).calls]

    def feed(self, line: str) -> None:
        if not self.events:
            return
        before = self.events.changes
        self._write(self.events.feed(line))
        if self.on_tool and self.events.changes != before:
            self.on_tool()

    def tool_ended(self) -> None:
        """The last tool that Mehteran ran for the model has given its result."""
        if "own" in self.own.keys:
            self.own._done("own")
            if self.on_tool:
                self.on_tool()

    def text(self, piece: str) -> None:
        self.tool_ended()
        self._write(self.own._text(self.thoughts.feed(piece)))

    def tool(self, name: str) -> None:
        """A tool that Mehteran runs for the model; the text after it starts a new paragraph. It runs until the next one
        or the model's next text."""
        self.own._done("own")
        self.own._tool(name, "own")
        if self.on_tool:
            self.on_tool()

    def finish(self, answer: str) -> None:
        self._write(self.thoughts.close())
        if not self.wrote:
            self._write(answer)

    def _write(self, text: str) -> None:
        if text:
            self.wrote = True
            livelog.append(self.stream, text)
