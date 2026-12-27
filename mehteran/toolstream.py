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
    Text that is not an event, thinking and errors give nothing: the error of a failed turn has its own place."""

    def __init__(self) -> None:
        self.partial = False             # text deltas were seen: the whole messages repeat them
        self.tools: dict[str, int] = {}  # name -> times used, in the order of first use
        self.steps: set = set()          # Antigravity tool steps counted (each comes as ACTIVE, then DONE)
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
            if update.get("sessionUpdate") == "tool_call":
                self._tool(acp.tool_name(update))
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
                    self._tool(block.get("name"))
            return ""
        if kind == "assistant" and not self.partial:
            out = ""
            for block in (event.get("message") or {}).get("content") or []:
                if isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str):
                    out += self._text(block["text"])
                elif isinstance(block, dict) and block.get("type") == "tool_use":
                    self._tool(block.get("name"))
            return out
        if event.get("event") == "step_update":
            step = event.get("step_update") if isinstance(event.get("step_update"), dict) else {}
            if step.get("step_type") == "tool" and step.get("step_index") not in self.steps:
                self.steps.add(step.get("step_index"))
                self._tool(step.get("tool_name"))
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

    def _tool(self, name) -> None:
        if isinstance(name, str) and name:
            self.tools[name] = self.tools.get(name, 0) + 1
            self.gap = bool(self.end)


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
    names of the tools and how often each was used, in the order of first use."""

    def __init__(self, stream: Path, stream_json: bool = False, on_tool=None) -> None:
        self.stream, self.on_tool = stream, on_tool
        self.events = ChatEvents() if stream_json else None
        self.own = ChatEvents()  # of a turn whose tools Mehteran runs itself (local_agent.py)
        self.thoughts = Thoughts()
        self.wrote = False

    @property
    def uses(self) -> dict[str, int]:
        return (self.events or self.own).tools

    def feed(self, line: str) -> None:
        if not self.events:
            return
        before = sum(self.events.tools.values())
        self._write(self.events.feed(line))
        if self.on_tool and sum(self.events.tools.values()) != before:
            self.on_tool()

    def text(self, piece: str) -> None:
        self._write(self.own._text(self.thoughts.feed(piece)))

    def tool(self, name: str) -> None:
        """A tool that Mehteran runs for the model; the text after it starts a new paragraph."""
        self.own._tool(name)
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
