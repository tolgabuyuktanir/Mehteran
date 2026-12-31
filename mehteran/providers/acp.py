"""One chat turn over the Agent Client Protocol (agentclientprotocol.com, protocol version 1): JSON-RPC 2.0, one message
on each line of the agent's stdin and stdout. Codex and Antigravity work in a folder this way (Adapter.acp).

turn() starts the agent, opens a session in the folder (or continues one), sets the mode, the model and the effort,
sends the prompt and ends the agent. The session stays on the disk of the tool: the next turn continues it.

Mehteran answers each permission question itself (allowed()); there is no window for it. Allowed: a file change inside the
folder when the chat may edit, reading inside the folder, and the web unless nobody reads along. Everything else is
refused, a command too. Codex runs commands in its own sandbox and asks only for what the sandbox does not let through.
A turn that may run commands (chat["commands"], "edit" only) decides each "execute" question with command_guard.py: a
command that the rules do not decide waits for the user's answer on the chat page (commanded()). With chat["sandbox"]
(docs/decisions/0002-command-sandbox.md) and an agent whose commands run in its own sandbox (Adapter.acp's "sandboxed": Codex),
an "execute" question is a request to leave that sandbox, and it is refused without a card.
A turn with connections (connections.py) gives the agent one MCP server, "mehteran", and only its tools are allowed: that
server checks each call itself. A chat with no folder ("chat") has those tools and nothing else.
A refusal can end the agent's turn before it says anything (Codex "cancelled", Antigravity "end_turn"): it is then told
what was refused, and goes on.

on_line gets the messages of this turn as they arrive (toolstream.py shows their text): not those of a resumed session's
past, and not those of a subagent's session.
"""

from __future__ import annotations

import json
import queue
import re
import subprocess
import threading
import time
from pathlib import Path

from . import command_guard
from .folder_guard import inside, unseen

VERSION = 1
SESSION_ID = re.compile(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\Z")
START_SECONDS = 120   # for the steps before the prompt (the first start of codex-acp took 44 s once, then 2 s)
END_SECONDS = 3       # the agent ends by itself after its stdin is closed
REFUSALS = 4          # times that an agent is told to go on after a refusal ended its turn
GO_ON = ("Mehteran refused this: {what}. In this chat you may {may}. Do not try it another way. Go on with the rest, and tell "
         "the user what you left out.")
MAY = {"chat": "only use the tools of the server \"mehteran\"", "edit": "read and change files inside {folder}, and nothing outside it", "read": "only read the files in {folder}"}


class AcpError(Exception):
    """The agent answered with an error, or it ended. unknown_session: it does not know the session to continue."""

    unknown_session = False


def tool_name(update: dict) -> str:
    """How a tool call is named: "mcp__<server>__<tool>" as Claude Code does it, the tool's name, else its kind ("execute")."""
    server, tool = mcp_tool(update)
    return f"mcp__{server}__{tool}" if server else str(update.get("name") or update.get("kind") or "tool")


def mcp_tool(call: dict) -> tuple[str, str]:
    """(server, tool) of a call to an MCP server: Codex marks it, Antigravity has one tool for all of them."""
    given, marks = call.get("rawInput"), call.get("_meta")
    if isinstance(given, dict) and isinstance(marks, dict) and marks.get("is_mcp_tool_call") is True:
        return str(given.get("server") or ""), str(given.get("tool") or "")
    if isinstance(given, dict) and call.get("name") == "call_mcp_tool":
        return str(given.get("ServerName") or ""), str(given.get("ToolName") or "")
    return "", ""


def file_paths(call: dict) -> list[str]:
    """Every path that a tool call names: its locations, its changes, and the path in its input."""
    out = [item.get("path") for item in [*(call.get("locations") or []), *(call.get("content") or [])] if isinstance(item, dict)]
    given = call.get("rawInput")
    if isinstance(given, dict):
        out += [value for key, value in given.items() if key.lower().replace("_", "") in ("path", "filepath", "absolutepath")]
    return [path for path in out if isinstance(path, str) and path]


def command_of(call: dict) -> tuple[str, str]:
    """(the command, its folder) of an "execute" call, from its input: "command" as a text, or as a list such as
    ["bash", "-lc", "npm test"] (a list of other words is quoted for a POSIX shell). ("", "") when the input has no command:
    the title is not taken for one, it may say something else than what runs."""
    import shlex
    given = call.get("rawInput") if isinstance(call.get("rawInput"), dict) else {}
    value = next((given[key] for key in ("command", "cmd", "CommandLine") if key in given), None)
    where = next((str(given[key]) for key in ("cwd", "workdir", "Cwd") if isinstance(given.get(key), str)), "")
    if isinstance(value, list) and value and all(isinstance(part, str) for part in value):
        shell = Path(value[0]).name.lower().removesuffix(".exe") in ("sh", "bash", "zsh", "dash", "fish")
        return (value[2] if shell and len(value) == 3 and value[1] in ("-c", "-lc") else shlex.join(value)), where
    return (value, where) if isinstance(value, str) else ("", "")


def commanded(call: dict, spec_path: str, cwd: str) -> bool:
    """A command of a turn that may run commands (command_guard.py): decided by the rules, else asked of the user. A call whose
    command cannot be read is refused."""
    try:
        spec = command_guard.load_spec(spec_path)
    except (OSError, ValueError):
        return False
    command, where = command_of(call)
    verdict = command_guard.decide(command, command_guard.placed(spec, where), where or cwd)[0]
    return verdict == "allow" or (verdict == "ask" and bool(command_guard.ask(spec, command, where or cwd, tool_name(call))))


def edit_asked(call: dict, spec_path: str, cwd: str) -> bool:
    """A file change inside the folder of a "manual" turn (command_guard.py): it waits for the user. True: it may be made."""
    try:
        spec = command_guard.load_spec(spec_path)
    except (OSError, ValueError):
        return False
    if not command_guard.edits_asked(spec):
        return True
    paths = file_paths(call)
    diffs = [item for item in call.get("content") or [] if isinstance(item, dict) and item.get("type") == "diff"]
    preview = command_guard.edit_preview({"old_string": "\n".join(str(d.get("oldText") or "") for d in diffs),
                                          "new_string": "\n".join(str(d.get("newText") or "") for d in diffs)}) if diffs else ""
    return bool(paths) and bool(command_guard.ask(spec, ", ".join(paths), cwd, tool_name(call), "edit", preview))


def allowed(call: dict, access: str, folder: str, unattended: bool, cwd: str = "", server: str = "") -> bool:
    """cwd: the agent's current directory when it is not the folder; the agent reads a relative path from there. server: the
    name of Mehteran's own MCP server when the turn has it."""
    kind, asked = call.get("kind"), mcp_tool(call)[0]
    if asked:
        return asked == server
    if access == "chat":
        return False
    if kind == "fetch":
        return not unattended
    if kind not in ("read", "search", "edit"):  # also delete, move, execute and a tool of an MCP server
        return False
    given = file_paths(call)
    if any(path.startswith("~") or re.match(r"[A-Za-z][A-Za-z0-9+.-]+:", path) for path in given):  # "~/x", "file:///x"
        return False
    found = [str(Path(cwd or folder) / path) for path in given]
    if not found or not all(inside(path, folder) for path in found):
        return False
    return kind != "edit" or (access == "edit" and not any(unseen(path, folder) for path in found))


class Agent:
    """The agent's process. call() sends a request and answers what the agent asks meanwhile."""

    def __init__(self, argv: list, env: dict, cwd: Path, answer, on_update) -> None:
        from ..common.system import hidden_window
        self.answer, self.on_update = answer, on_update
        self.lines: queue.Queue = queue.Queue()
        self.errors: list[str] = []
        self.number = 0
        self.proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                     encoding="utf-8", errors="replace", cwd=cwd, env=env, **hidden_window())
        self.readers = [threading.Thread(target=self._read, daemon=True), threading.Thread(target=self._read_errors, daemon=True)]
        for thread in self.readers:
            thread.start()

    def _read(self) -> None:
        with self.proc.stdout as out:
            for line in out:
                self.lines.put(line)
        self.lines.put(None)

    def _read_errors(self) -> None:
        with self.proc.stderr as err:
            for line in err:
                self.errors = [*self.errors[-39:], line]

    def send(self, message: dict) -> None:
        try:
            self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", **message}, ensure_ascii=False) + "\n")
            self.proc.stdin.flush()
        except (OSError, ValueError):  # it ended: call() sees the end of its output
            pass

    def call(self, method: str, params: dict, deadline: float) -> dict:
        self.number += 1
        mine = self.number
        self.send({"id": mine, "method": method, "params": params})
        while True:
            try:
                line = self.lines.get(timeout=max(0.0, deadline - time.monotonic()))
            except queue.Empty:
                raise subprocess.TimeoutExpired(self.proc.args, 0) from None
            if line is None:
                self.readers[1].join(1)
                raise AcpError("".join(self.errors).strip()[-2000:] or f"the tool ended (code {self.proc.poll()})")
            try:
                message = json.loads(line)
            except ValueError:
                continue
            if not isinstance(message, dict):
                continue
            if "method" in message:
                self._asked(message, line)
            elif message.get("id") == mine:
                if "error" in message:
                    raise AcpError(_error_text(message["error"]))
                result = message.get("result")
                return result if isinstance(result, dict) else {}

    def _asked(self, message: dict, line: str) -> None:
        params = message.get("params") if isinstance(message.get("params"), dict) else {}
        if message["method"] == "session/update":
            self.on_update(params, line)
        elif "id" in message and message["method"] == "session/request_permission":
            self.send({"id": message["id"], "result": {"outcome": self.answer(params)}})
        elif "id" in message:
            self.send({"id": message["id"], "error": {"code": -32601, "message": "Method not found"}})

    def close(self) -> None:
        """Ends the agent: by itself (it stores the session), or else by force."""
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        try:
            self.proc.wait(END_SECONDS)
        except subprocess.TimeoutExpired:
            self.kill()

    def kill(self) -> None:
        from ..common import system
        system.stop_tree(self.proc.pid)
        try:
            self.proc.wait(END_SECONDS)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()


def _error_text(error) -> str:
    if not isinstance(error, dict):
        return str(error)
    data = error.get("data")
    more = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False) if data else ""
    return f"{error.get('message') or 'error'} {more}".strip()


def turn(server: dict, env: dict, cwd: Path, chat: dict, model: str, effort: str, prompt: str, timeout: float,
         on_line) -> tuple[str, str, dict]:
    """(answer, error text, info) of one chat turn; info as Adapter.chat_parse gives it. server: Adapter.acp's answer.
    Raises subprocess.TimeoutExpired."""
    if server.get("problem"):  # its limits cannot be set
        return "", server["problem"], {"session": "", "resume_failed": False, "denied": []}
    access, folder = chat["access"], str(cwd)
    if server.get("apart"):  # the agent opens the chat's own empty folder, and asks for each file of the user's folder
        cwd = Path(chat["cwd"])
        cwd.mkdir(parents=True, exist_ok=True)
    asked = chat.get("session") or {}
    resume = str(asked.get("id") or "") if asked.get("resume") else ""
    state = {"session": "", "live": False, "refused": "", "message": None}  # refused: with no text since then
    own = (chat.get("tools") or {}).get("server")
    calls: dict = {}  # the calls to MCP servers by their id: Codex's question names only the id
    parts, denied = [""], []  # the reply's text, a new part after each tool use and for each new message

    def on_update(params: dict, line: str) -> None:
        update = params.get("update")
        if not state["live"] or params.get("sessionId") != state["session"] or not isinstance(update, dict):
            return
        content = update.get("content")
        if mcp_tool(update)[0]:
            calls[update.get("toolCallId")] = update
        if update.get("sessionUpdate") == "agent_message_chunk" and isinstance(content, dict):
            if update.get("messageId") != state["message"]:
                state["message"] = update.get("messageId")
                parts.append("")
            parts[-1] += str(content.get("text") or "")
            state["refused"] = "" if parts[-1].strip() else state["refused"]
        elif update.get("sessionUpdate") == "tool_call":
            parts.append("")
        on_line(line)

    def answer(params: dict) -> dict:
        call = params.get("toolCall") if isinstance(params.get("toolCall"), dict) else {}
        call = {**calls.get(call.get("toolCallId"), {}), **call}
        options = {o.get("kind"): o.get("optionId") for o in params.get("options") or [] if isinstance(o, dict)}
        commands = str(chat.get("commands") or "") if access == "edit" else ""
        # A tool with a sandbox of its own asks only to run a command outside it: refused while the chat's sandbox is on
        leaves = bool(commands) and call.get("kind") == "execute" and bool(chat.get("sandbox")) and bool(server.get("sandboxed"))
        if "allow_once" in options and not leaves and (commanded(call, commands, str(cwd)) if commands and call.get("kind") == "execute" else
                                        allowed(call, access, folder, chat.get("unattended") is True, str(cwd), own["name"] if own else "")
                                        and not (commands and call.get("kind") == "edit" and not edit_asked(call, commands, str(cwd)))):
            return {"outcome": "selected", "optionId": options["allow_once"]}
        denied.append(tool_name(call))
        state["refused"] = " ".join(str(call.get("title") or tool_name(call)).split())[:300]
        refuse = options.get("reject_once") or options.get("reject_always")
        return {"outcome": "selected", "optionId": refuse} if refuse else {"outcome": "cancelled"}

    def info(lost: bool = False) -> dict:
        return {"session": state["session"], "resume_failed": lost, "denied": denied}

    deadline = time.monotonic() + timeout
    start = min(deadline, time.monotonic() + START_SECONDS)
    agent = Agent([*server["argv"]], env, cwd, answer, on_update)
    done = False
    try:
        try:
            agent.call("initialize", {"protocolVersion": VERSION, "clientInfo": {"name": "mehteran", "version": "1"},
                                      "clientCapabilities": {"fs": {"readTextFile": False, "writeTextFile": False}, "terminal": False}}, start)
            place = {"cwd": str(cwd), "mcpServers": [own] if own else []}
            if resume:
                try:
                    opened = agent.call("session/resume", {"sessionId": resume, **place}, start)
                except AcpError as e:
                    return "", str(e), info(lost=True)
                state["session"] = resume
            else:
                opened = agent.call("session/new", {**place, **server.get("new", {})}, start)
                state["session"] = str(opened.get("sessionId") or "")
                on_line(json.dumps({"result": {"sessionId": state["session"]}}) + "\n")  # Adapter.started
            session = {"sessionId": state["session"]}
            agent.call("session/set_mode", {**session, "modeId": server["mode"]}, start)  # an error ends the turn: no wider mode
            for option, value in (("model", model), (server["effort"], effort)):
                if value:
                    agent.call("session/set_config_option", {**session, "configId": option, "value": value}, start)
            state["live"] = True
            for _ in range(REFUSALS + 1):
                state["refused"] = ""
                result = agent.call("session/prompt", {**session, "prompt": [{"type": "text", "text": prompt}]}, deadline)
                if not state["refused"]:
                    break
                prompt = GO_ON.format(what=state["refused"], may=MAY[access].format(folder=folder))
                parts.append("")
            done = True
        except AcpError as e:
            return "", str(e), info()
    finally:
        agent.close() if done else agent.kill()
    text = next((part.strip() for part in reversed(parts) if part.strip()), "")
    return text, "" if text else str(result.get("stopReason") or ""), info()


def started(line: str) -> str:
    """The session id in the line that turn() gives when a new session was opened."""
    try:
        result = json.loads(line).get("result")
        return str(result.get("sessionId") or "") if isinstance(result, dict) else ""
    except (ValueError, AttributeError):
        return ""
