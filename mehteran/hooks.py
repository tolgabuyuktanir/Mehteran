"""Hooks: commands of the user that run by themselves at a moment of a chat, the same for every model.

- Mehteran runs them, not the tool of the model, so there are the moments that every model has (WHEN): "start", before the model
  gets the message: what the command prints goes with the message; "changed", after the model changed files of the chat's folder;
  "end", when the reply is ready. After "changed" and "end" a command that fails can send the model back to work, at most ROUNDS
  times in one reply (chat.py).
- A command has all rights of the user: there is no sandbox. So each hook is off until the user has seen the whole command and allowed
  it. allow() keeps a mark of what was shown; another command, another moment or other files of a plugin need a new yes.
- Own hooks are written by the user, or drafted by a model (addons.py) and saved by the user. Hooks of a plugin (plugins.py) come in the
  format of Claude Code and Codex: SessionStart, UserPromptSubmit, PostToolUse for Write and Edit, Stop; the rest is left out and named.
- A hook gets JSON on its stdin (the fields of Claude Code, and "files"), the folder of the chat as its working folder, and the environment
  that the program of a connection gets: no key that stands in the environment of Mehteran. What it leaves running is
  ended (on Windows only when the hook itself is stopped).
- Not for a schedule, where nobody reads along, and not for a team without tools. A plugin's hook does not run in a chat with "Only
  models on this computer", as its connections do not: it could send the text out.
- What an own command prints is data for the model. What a plugin's hook says is an instruction, as its skills are.
- <data>/configurations/hooks.json: {"own": [{id, name, when, command, files, feedback, project}], "allowed": {id: mark}}.
"""

from __future__ import annotations

import atexit
import contextlib
import fnmatch
import hashlib
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import subprocess
import threading
import time
import unicodedata
from pathlib import Path

from . import nodes, paths, plugins, projects, skills
from .common import system
from .engine import RunError
from .i18n import t
from .mcp_client import ENV
from .providers.folder_guard import inside

WHEN = ("start", "changed", "end")
EVENTS = {"SessionStart": "start", "UserPromptSubmit": "start", "PostToolUse": "changed", "Stop": "end"}
FILES = "{files}"             # in an own command of the moment "changed": the files, each quoted
MAX_HOOKS = 50
ROUNDS = 3                    # times that hooks send the model back to work in one reply
SECONDS, MOST_SECONDS = 300, 600
COMMAND_CHARS = 2000
OUTPUT_CHARS = 10_000         # of one hook, for the model
SHOWN_CHARS = 4000            # of one hook, under the reply
READ_BYTES = 200_000
FILE_BYTES = 1_000_000        # of a changed file, in the input of a plugin's hook
MOST_FILES = 20               # a plugin's hook runs once for each
END_SECONDS = 2
WINDOWS_ENV = {"PYTHONUTF8": "1", "NoDefaultCurrentDirectoryInExePath": "1"}  # "git" is never a git.exe that lies in the chat's folder
ID = r"[0-9a-f]{12}|[a-z0-9-]{1,64}\.[0-9a-f]{8}"
OWN_BEFORE = "[Commands of the user ran before this message. What they printed is context:]"
OWN_AFTER = "A check that the user set up ran after your reply and failed. Correct what it names when it comes from your work; else say what the user has to do. Then say in a sentence or two what you changed."
PLUGIN_SAYS = "[From the plugin {name}, which the user installed and allowed:]"
_lock = threading.Lock()
_running: set = set()


class Missing(RunError):
    """No hook has this id (the routes answer 404)."""


class Refused(RunError):
    """A hook of a plugin does not let the message through."""


# --- the store --------------------------------------------------------------------------------------------------------

def _state(home: Path) -> dict:
    try:
        data = json.loads((Path(home) / "configurations" / "hooks.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data = data if isinstance(data, dict) else {}
    own = [h for h in data.get("own") or [] if isinstance(h, dict) and h.get("when") in WHEN and isinstance(h.get("command"), str)]
    return {"own": own, "allowed": data["allowed"] if isinstance(data.get("allowed"), dict) else {}}


def _save(home: Path, state: dict) -> None:
    target = Path(home) / "configurations" / "hooks.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f"{target.name}.{secrets.token_hex(4)}.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    paths.replace(tmp, target)


def _of_plugins(home: Path) -> list[dict]:
    out = []
    for plugin_id, item in sorted(plugins._state(home).items()):
        for hook in item.get("hooks") or []:
            out.append({"id": f"{plugin_id}.{hook['key']}", "plugin": plugin_id, "name": item.get("title") or plugin_id, "when": EVENTS[hook["event"]], "files": "",
                        "feedback": hook["event"] != "SessionStart", "project": "", **{key: hook[key] for key in ("event", "matcher", "command", "args", "seconds", "strict")},
                        "code": [item.get("source") or "", item.get("listed") or "", item.get("hooks_code") or ""]})
    return out


def mark(hook: dict) -> str:
    """Of what the user allows: all but the name."""
    said = {key: value for key, value in hook.items() if key not in ("name", "enabled", "changed")}
    return hashlib.sha256(json.dumps(said, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:32]


def load(home: Path) -> list[dict]:
    """Every hook, the own ones first. enabled: the user allowed it as it is now; changed: it was allowed before it changed."""
    state = _state(home)
    out = []
    for hook in [*state["own"], *_of_plugins(home)]:
        given = state["allowed"].get(hook["id"])
        out.append({**hook, "enabled": given == mark(hook), "changed": given is not None and given != mark(hook)})
    return out


def public(home: Path, hook: dict) -> dict:
    project = projects.find(home, hook["project"]) if hook["project"] else None
    folder = plugins._files_of(home, hook["plugin"]) if hook.get("plugin") else None
    return {**{key: hook.get(key) or "" for key in ("id", "name", "when", "files", "project", "plugin", "event")}, "feedback": hook["feedback"],
            "command": shown(hook), "enabled": hook["enabled"], "changed": hook["changed"], "mark": mark(hook), "project_name": project["name"] if project else "",
            "program": skills._files(folder) if folder and folder.is_dir() else []}


def shown(hook: dict) -> str:
    return " ".join([hook["command"], *map(shlex.quote, hook.get("args") or [])])


def listing(home: Path) -> dict:
    return {"hooks": [public(home, h) for h in load(home)], "projects": [{"id": p["id"], "name": p["name"]} for p in projects.load(home)["projects"]]}


def _get(home: Path, hook_id: str) -> dict:
    hook = next((h for h in load(home) if h["id"] == hook_id), None)
    if hook is None:
        raise Missing([t("hook_not_found")])
    return hook


def checked(home: Path, fields: dict) -> dict:
    """The fields of an own hook. Raises RunError. A sign that is not seen could hide a part of the command from the user."""
    name, when, command, files, project = (fields.get(key, "") for key in ("name", "when", "command", "files", "project"))
    if not all(isinstance(value, str) for value in (name, when, command, files, project)) or when not in WHEN or not isinstance(fields.get("feedback", False), bool):
        raise RunError([t("bad_request")])
    name, command, files = " ".join(name.split())[:80], command.strip(), " ".join(re.split(r"[\s,;]+", files.strip()))[:300]
    if not command or len(command) > COMMAND_CHARS or any(unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp") for c in command + name + files):
        raise RunError([t("hook_bad_command", limit=COMMAND_CHARS)])
    if when != "changed" and FILES in command:
        raise RunError([t("hook_files_moment", sign=FILES)])
    if not _alone(command):
        raise RunError([t("hook_files_quoted", sign=FILES)])
    if project:
        projects.get(home, project)
    return {"name": name or command[:80], "when": when, "command": command, "files": files if when == "changed" else "",
            "feedback": fields.get("feedback", False) and when != "start", "project": project}


def write(home: Path, fields: dict, hook_id: str = "") -> dict:
    """A new own hook, off, or new fields of one."""
    fields = checked(home, fields)
    with _lock:
        state = _state(home)
        if not hook_id:
            if len(state["own"]) >= MAX_HOOKS:
                raise RunError([t("hook_too_many", limit=MAX_HOOKS)])
            state["own"].append({"id": secrets.token_hex(6)})
        hook = next((h for h in state["own"] if h["id"] == hook_id), None) if hook_id else state["own"][-1]
        if hook is None:
            raise Missing([t("hook_not_found")])
        hook.update(fields)
        _save(home, state)
    return public(home, _get(home, hook["id"]))


def allow(home: Path, hook_id: str, seen) -> dict:
    """Switches the hook on. seen: the mark of what the user saw; it must be what is there now."""
    with _lock:
        hook = _get(home, hook_id)
        if seen != mark(hook):
            raise RunError([t("hook_changed")])
        state = _state(home)
        state["allowed"][hook_id] = seen
        _save(home, state)
    return public(home, _get(home, hook_id))


def _forget(home: Path, gone) -> None:
    state = _state(home)
    _save(home, {"own": state["own"], "allowed": {i: m for i, m in state["allowed"].items() if not gone(i)}})


def stop(home: Path, hook_id: str) -> dict:
    with _lock:
        _get(home, hook_id)
        _forget(home, lambda i: i == hook_id)
    return public(home, _get(home, hook_id))


def remove(home: Path, hook_id: str) -> None:
    """An own hook. One of a plugin goes with the plugin."""
    with _lock:
        state = _state(home)
        if all(h["id"] != hook_id for h in state["own"]):
            raise Missing([t("hook_not_found")])
        _save(home, {"own": [h for h in state["own"] if h["id"] != hook_id], "allowed": {i: m for i, m in state["allowed"].items() if i != hook_id}})


def forget_plugin(home: Path, plugin_id: str) -> None:
    """The plugin is removed: installed again, its hooks ask again."""
    with _lock:
        _forget(home, lambda i: i.rpartition(".")[0] == plugin_id)


# --- one command --------------------------------------------------------------------------------------------------------

def _stop(proc: subprocess.Popen, how: int) -> None:
    if system.IS_WINDOWS:
        system.stop_tree(proc.pid)
        return
    try:
        os.killpg(proc.pid, how)  # the group of the command: also what it started
    except (ProcessLookupError, PermissionError):
        pass


@atexit.register
def _end_all() -> None:
    for proc in list(_running):
        _stop(proc, getattr(signal, "SIGKILL", signal.SIGTERM))


def _shell(command: str, *args: str) -> list[str]:
    return [shutil.which("bash") or "/bin/sh", "-c", command, "bash", *args]


def execute(command: str | list, folder: Path, env: dict, given: dict, seconds: float, abort: threading.Event) -> tuple[int | None, str, str]:
    """(the exit code or None after `seconds`, its output, its error output). A text goes to the shell. Raises nodes.Aborted."""
    if isinstance(command, str) and not system.IS_WINDOWS:
        command = _shell(command)
    proc = subprocess.Popen(command if isinstance(command, str) else system.resolve(command), shell=isinstance(command, str), cwd=folder,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            env={**{name: os.environ[name] for name in ENV if name in os.environ}, **(WINDOWS_ENV if system.IS_WINDOWS else {}), **env}, **system.new_process_group())
    _running.add(proc)
    said = {proc.stdout: bytearray(), proc.stderr: bytearray()}

    def feed() -> None:
        try:
            with proc.stdin as pipe:
                pipe.write(json.dumps(given, ensure_ascii=False).encode())
        except (OSError, ValueError):  # it does not read its input
            pass

    def read(pipe) -> None:
        kept = said[pipe]
        with pipe:
            while piece := pipe.read1(65536):
                kept += piece
                if len(kept) > 2 * READ_BYTES:  # the start and the end
                    kept[READ_BYTES // 2:-READ_BYTES // 2] = b"\n[...]\n"
    readers = [threading.Thread(target=read, args=(pipe,), daemon=True) for pipe in said]
    for thread in (*readers, threading.Thread(target=feed, daemon=True)):
        thread.start()
    end, late = time.monotonic() + seconds, False
    try:
        while proc.poll() is None and not abort.is_set():
            late = time.monotonic() > end
            if late:
                break
            try:
                proc.wait(0.1)
            except subprocess.TimeoutExpired:
                pass
    finally:
        _stop(proc, signal.SIGTERM)
        for thread in readers:
            thread.join(END_SECONDS)
        if proc.poll() is None or any(thread.is_alive() for thread in readers):
            _stop(proc, getattr(signal, "SIGKILL", signal.SIGTERM))
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(END_SECONDS)
        _running.discard(proc)
    if abort.is_set():
        raise nodes.Aborted()
    out, err = (bytes(kept).decode("utf-8", "replace") for kept in said.values())
    return None if late else proc.returncode, out, err


def cut(text: str, limit: int = OUTPUT_CHARS) -> str:
    """The start and, more of it, the end: there a failed check says what is wrong."""
    text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text).strip()
    return text if len(text) <= limit else f"{text[:limit // 4]}\n[...]\n{text[-(limit - limit // 4):]}"


def _with_files(command: str, files: list[str]) -> str | list[str]:
    """The command with these files for FILES. A shell that can take them as arguments never reads their names as a part of the command."""
    if system.IS_WINDOWS:
        return command.replace(FILES, " ".join(f'"{path}"' for path in files))
    return _shell(command.replace(FILES, '"$@"'), *files)


def _alone(command: str) -> bool:
    """Is each FILES a word of its own, outside quotation marks? Within them a name would become a part of the command."""
    quote, word = "", True   # the open quotation mark; does a word begin here
    skip = False
    for at, sign in enumerate(command):
        if command.startswith(FILES, at) and (quote or not word):
            return False
        if skip:
            skip = word = False
            continue
        if sign == "\\" and quote != "'" and not system.IS_WINDOWS:
            skip = True
        elif quote:
            quote = "" if sign == quote else quote
        elif sign in "\"'`":
            quote = sign
        word = sign.isspace()
    return True


def _wanted(patterns: str, rel: str) -> bool:
    return not patterns or any(fnmatch.fnmatch(rel, one) or fnmatch.fnmatch(rel.rpartition("/")[2], one) for one in patterns.split())


def matches(matcher: str, name: str) -> bool:
    """Does the matcher of Claude Code take this tool?"""
    if matcher in ("", "*"):
        return True
    if re.fullmatch(r"[\w ,|-]+", matcher):
        return name in [one.strip() for one in re.split(r"[,|]", matcher)]
    return re.search(matcher, name) is not None


# --- a chat turn ----------------------------------------------------------------------------------------------------------

class Turn:
    """The hooks of one turn. ran: what ran so far, for the page: [{name, when, status, code, output, seconds}], status "running", "ok",
    "failed" or "timeout". folder: the working folder; edits: the chat may change it."""

    def __init__(self, home: Path, chat: str, project: str, folder: str, abort: threading.Event, first: bool, outside: bool) -> None:
        self.home, self.chat, self.project, self.folder, self.abort = Path(home), chat, project, folder, abort
        self.first, self.outside = first, outside
        self.ran: list[dict] = []

    def at(self, when: str) -> list[dict]:
        """Those that run at this moment, read again each time: the user may switch one off meanwhile."""
        return [h for h in load(self.home) if h["enabled"] and h["when"] == when and h["project"] in ("", self.project) and (self.outside or not h.get("plugin"))
                and (h.get("event") != "SessionStart" or self.first and matches(h["matcher"], "startup"))]

    def _each(self, when: str):
        """at(), and each one only when it is still the same and allowed: the one before it may have taken minutes."""
        for hook in self.at(when):
            if hook in self.at(when):
                yield hook

    def _run(self, hook: dict, inputs: list[dict], files: list[str] | None = None) -> list[tuple[int | None, str, str]]:
        """Runs the hook once for each input, and says it on the page. files: for FILES."""
        entry = {"name": hook["name"], "when": hook["when"], "status": "running", "code": None, "output": "", "seconds": 0.0}
        self.ran.append(entry)
        started, out, env, command = time.time(), [], {"CLAUDE_PROJECT_DIR": self.folder}, hook["command"]
        if hook.get("plugin"):
            base = self.home.resolve() / "plugins" / hook["plugin"]
            (base / "data").mkdir(parents=True, exist_ok=True)
            env |= {**dict.fromkeys(plugins.ROOTS, str(base / "files")), **dict.fromkeys(plugins.DATA, str(base / "data"))}
            fill = lambda text: re.sub(r"\$\{(\w+)\}", lambda m: env.get(m[1], m[0]), text)  # noqa: E731
            if hook["args"] is not None:
                command = [fill(part) for part in (command, *hook["args"])]
            elif system.IS_WINDOWS:  # its shell does not know ${NAME}
                command = fill(command)
        elif files is not None:
            command = _with_files(command, files)
        try:
            for given in inputs:
                if out and hook not in self.at(hook["when"]):  # _each() looked before the first one
                    break
                out.append(execute(command, Path(self.folder), env, {"session_id": self.chat, "transcript_path": "", "cwd": self.folder, "permission_mode": "default", **given},
                                   hook.get("seconds") or SECONDS, self.abort))
        except OSError as e:
            out.append((-1, "", e.strerror or type(e).__name__))
        except nodes.Aborted:
            entry.update(status="stopped", seconds=round(time.time() - started, 1))
            raise
        code = next((code for code, *_ in out if code != 0), 0)
        entry.update(status="timeout" if code is None else "failed" if code else "ok", code=code, seconds=round(time.time() - started, 1),
                     output=cut("\n".join(filter(None, (part.strip() for _, *said in out for part in said))), SHOWN_CHARS))
        return out

    @staticmethod
    def _said(out: str) -> dict:
        """The JSON that a plugin's hook printed, or {}."""
        try:
            data = json.loads(out) if out.lstrip().startswith("{") else {}
        except (ValueError, RecursionError):
            return {}
        return data if isinstance(data, dict) else {}

    def _blocks(self, hook: dict, code, out: str, err: str) -> str:
        """Why a plugin's hook does not agree, or ""."""
        said = self._said(out)
        if code == 2 or code != 0 and hook["strict"]:
            return cut(err or out) or ("no end in its time" if code is None else f"exit code {code}")
        if code == 0 and said.get("decision") == "block":
            return cut(str(said.get("reason") or "")) or "blocked"
        return ""

    def before(self, prompt: str) -> str:
        """What the model gets with the message. Raises Refused."""
        own, theirs = [], []
        for hook in self._each("start"):
            event = hook.get("event") or "UserPromptSubmit"
            code, out, err = self._run(hook, [{"hook_event_name": event, **({"source": "startup"} if event == "SessionStart" else {"prompt": prompt})}])[0]
            if not hook.get("plugin"):
                if out.strip():
                    own.append(nodes.wrap_data(f"hook: {hook['name']}", cut(out)))
                continue
            said = self._said(out)
            more = said.get("hookSpecificOutput") if isinstance(said.get("hookSpecificOutput"), dict) else {}
            why = self._blocks(hook, code, out, err) or (str(said.get("stopReason") or "blocked") if said.get("continue") is False else "")
            if why and event == "UserPromptSubmit":
                raise Refused([t("hook_refused", name=hook["name"], reason=why[:500])])
            text = str(more.get("additionalContext") or "") if said else out
            if code == 0 and text.strip():
                theirs.append(f"{PLUGIN_SAYS.format(name=hook['name'])}\n{cut(text)}")
        return "\n\n".join([*([OWN_BEFORE, *own] if own else []), *theirs])

    def changed(self, files: list[dict]) -> list[str]:
        """After the model changed these files of the folder [{path, kind}]: what the model has to do now, for ask()."""
        there = [f for f in files if f["kind"] != "deleted" and (path := Path(self.folder, f["path"])).is_file() and not path.is_symlink() and inside(str(path), self.folder)
                 and not (system.IS_WINDOWS and re.search(r'[%"]', f["path"]))]  # its shell would read these signs, also between quotes
        told = []
        for hook in self._each("changed"):
            if hook.get("plugin"):
                tool = next((name for name in ("Write", "Edit") if matches(hook["matcher"], name)), None)
                results = self._run(hook, [self._as_call(tool, f) for f in there[:MOST_FILES]]) if tool and there else []
                told += self._told(hook, results)
                continue
            fits = [str(Path(self.folder, f["path"])) for f in there if _wanted(hook["files"], f["path"])]
            if not fits and (FILES in hook["command"] or hook["files"] and not any(_wanted(hook["files"], f["path"]) for f in files)):
                continue
            room, some = 6000 if system.IS_WINDOWS else 100_000, []
            for path in fits:
                room -= len(path) + 3
                if room < 0:
                    break
                some.append(path)
            told += self._told(hook, self._run(hook, [{"hook_event_name": "PostToolUse", "files": fits}], some))
        return told

    def _as_call(self, tool: str, file: dict) -> dict:
        path = Path(self.folder, file["path"])
        try:
            text = path.read_text(encoding="utf-8") if path.stat().st_size <= FILE_BYTES else ""
        except (OSError, ValueError):
            text = ""
        return {"hook_event_name": "PostToolUse", "tool_name": tool, "files": [str(path)],
                "tool_input": {"file_path": str(path), **({"content": text} if tool == "Write" else {"old_string": "", "new_string": text})},
                "tool_response": {"filePath": str(path), "type": "create" if file["kind"] == "added" else "update"}}

    def end(self, answer: str, again: bool) -> list[str]:
        """The reply is ready: what the model has to do now, for ask(). again: hooks sent the model back already."""
        told = []
        for hook in self._each("end"):
            told += self._told(hook, self._run(hook, [{"hook_event_name": "Stop", "stop_hook_active": again, "last_assistant_message": answer}]))
        return told

    def _told(self, hook: dict, results: list[tuple]) -> list[str]:
        if hook.get("plugin"):
            why = list(dict.fromkeys(filter(None, (self._blocks(hook, *one) for one in results))))
            return [f"{PLUGIN_SAYS.format(name=hook['name'])}\n{cut(chr(10).join(why))}"] if why else []
        code, out, err = results[0]
        if code == 0 or not hook["feedback"]:
            return []
        ended = f"no end after {SECONDS} seconds" if code is None else f"exit code {code}"
        return [nodes.wrap_data(f"hook: {hook['name']}", cut(f"$ {hook['command']}\n{out}\n{err}\n[{ended}]"))]


def ask(told: list[str]) -> str:
    """The message that sends the model back to work, or "" when nothing is wrong."""
    return "\n\n".join([OWN_AFTER] * any(one.startswith("<data ") for one in told) + told)
