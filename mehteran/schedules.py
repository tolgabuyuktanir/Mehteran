"""Scheduled runs: a workflow that starts by itself at set times, with the inputs saved in the schedule. And
scheduled messages: a prompt that is sent to a conversation of the Chat tab at set times.

- A schedule: {id, name, template ("builtin:<id>" or "user:<id>"), values, every_step, privacy, output_dir, lang,
  rule, enabled, created, next_at, last_at, last_run, last_error}, kept in <data>/configurations/schedules.json.
  Its `kind` is absent or "workflow".
- A schedule of the kind "prompt": {id, kind, name, prompt, model, conversation, lang, rule, enabled, created,
  next_at, last_at, last_message, last_error}. At its time the prompt is sent to the conversation (chat.Chats.send,
  unattended), so the model gets the conversation so far and the memory as they are then. Its checks are those of
  a turn (the model, the unattended rule, the conversation's privacy and access), made when it is created or
  edited and again at its time.
- A rule: {"days": [0..6] (0 is Monday), "time": "HH:MM"} in local time, {"every_hours": 1..168}, or once:
  {"at": "YYYY-MM-DDTHH:MM"} in local time. A one-off must be in the future when it is made, changed or turned on
  again; it starts once and is then turned off (its next_at stays, as the time it was set for).
- The Scheduler thread of the web server starts a schedule's run when its time has come. Times that passed while
  Mehteran was closed start one run when it opens again, not one per missed time (a missed one-off starts then).
  While the schedule's last run is still queued or running, or while the conversation of a scheduled message has a
  running turn, the time is skipped. A one-off is not lost that way: it stays due and starts when the way is free.
  A run that waits for an approval does not hold up the next one.
- Each run uses the workflow as it is at that moment. When it was deleted or is no longer valid, the run does not
  start and last_error says why. (Older versions kept a copy, `workflow_yaml`, in the schedule: it is ignored.)
- File inputs cannot be scheduled: a schedule keeps only text values. The one exception is a folder rule.
- A folder rule: {"kind": "folder", "path": "/abs/folder", "pattern": "*.pdf"}. Instead of a time, a new file in the
  folder starts a run with that file in the workflow's first file input (the other inputs keep their saved values).
  The Scheduler looks at the folder about every FOLDER_POLL seconds. The schedule keeps `seen`, {name: [size, mtime_ns,
  done]}, so that a restart does not run old files: the files there when the rule is set are done. A new file runs
  when its size and time stayed the same at two looks; at most FOLDER_RUNS runs start per look. Hidden files, `~$*`,
  `.part`, `.crdownload` and `.tmp` files, folders, links and subfolders are left alone. While the folder cannot be
  read, `folder_gone` is true and last_error says so; it clears itself when the folder is back. Nothing is ever
  written into the folder: the run copies the file.
- A desktop notification tells when a scheduled run waits for an approval, succeeded or failed (notify()), and
  when the reply to a scheduled message is ready or failed (Chats.on_finish), in the schedule's language.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

from . import chat, i18n, paths, schema, templates
from .engine import FILES_SIZE_LIMIT, RunError
from .i18n import t

MAX_SCHEDULES = 50
NAME_LIMIT = 120
PROMPT_LIMIT = 20_000  # characters of a scheduled message
TICK = 20  # seconds between two checks of the Scheduler thread
FOLDER_POLL = 15  # seconds between two looks at a watched folder
FOLDER_RUNS = 5  # runs that start at one look at a folder; the other new files wait for the next look
PATTERN_LIMIT = 100
SKIP_SUFFIXES = (".part", ".crdownload", ".tmp")  # files that a download or a program is still writing
TIME_RE = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")
AT_RE = re.compile(r"\d{4}-\d{2}-\d{2}T([01]\d|2[0-3]):[0-5]\d")
NOTIFY = {"waiting_approval": "notify_approval", "succeeded": "notify_succeeded", "failed": "notify_failed",
          "interrupted": "notify_failed"}
_lock = threading.Lock()  # the HTTP threads and the Scheduler thread change the same file
# (data folder, conversation) -> the schedule whose message is being answered there (Scheduler.finished).
_awaited: dict[tuple[str, str], str] = {}


def _file(home: Path) -> Path:
    return Path(home) / "configurations" / "schedules.json"


def load(home: Path) -> list[dict]:
    try:
        data = json.loads(_file(home).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [s for s in data.get("schedules") or [] if isinstance(s, dict) and s.get("id")] if isinstance(data, dict) else []


def _save(home: Path, items: list[dict]) -> None:
    target = _file(home)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps({"schedules": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    paths.replace(tmp, target)


def _change(home: Path, schedule_id: str, fn) -> dict:
    """fn(schedule) changes one schedule in place, under the lock. Returns the changed schedule."""
    with _lock:
        items = load(home)
        found = next((s for s in items if s["id"] == schedule_id), None)
        if found is None:
            raise RunError([t("schedule_not_found", id=schedule_id)])
        fn(found)
        _save(home, items)
        return found


# --- rules ---------------------------------------------------------------------------------------------------

def _moment(at: str) -> float:
    """The epoch seconds of "YYYY-MM-DDTHH:MM" in local time. Raises ValueError for a date that does not exist."""
    try:
        return datetime.strptime(at, "%Y-%m-%dT%H:%M").timestamp()
    except (OverflowError, OSError) as e:  # a year the platform's clock does not have
        raise ValueError(str(e)) from None


def clean_rule(rule) -> dict:
    if not isinstance(rule, dict):
        raise RunError([t("schedule_bad_rule")])
    if rule.get("kind") == "folder":
        path, pattern = rule.get("path"), rule.get("pattern")
        pattern = "*" if pattern is None else pattern
        if not isinstance(path, str) or not os.path.isabs(path) or not os.path.isdir(path):
            raise RunError([t("schedule_bad_folder")])
        if not isinstance(pattern, str) or not pattern.strip() or len(pattern) > PATTERN_LIMIT \
                or "/" in pattern or "\\" in pattern:
            raise RunError([t("schedule_bad_pattern")])
        return {"kind": "folder", "path": path, "pattern": pattern.strip()}
    if "at" in rule:
        at = rule["at"]
        try:
            if not isinstance(at, str) or not AT_RE.fullmatch(at):
                raise ValueError(at)
            _moment(at)
        except ValueError:
            raise RunError([t("schedule_bad_rule")]) from None
        return {"at": at}
    if "every_hours" in rule:
        hours = rule["every_hours"]
        if not isinstance(hours, int) or isinstance(hours, bool) or not 1 <= hours <= 168:
            raise RunError([t("schedule_bad_rule")])
        return {"every_hours": hours}
    days, at = rule.get("days"), str(rule.get("time") or "")
    if not isinstance(days, list) or not days or not all(isinstance(d, int) and not isinstance(d, bool) and 0 <= d <= 6
                                                         for d in days) or not TIME_RE.fullmatch(at):
        raise RunError([t("schedule_bad_rule")])
    return {"days": sorted(set(days)), "time": at}


def next_time(rule: dict, after: float) -> float:
    """The first time after `after` (epoch seconds) that the rule names. A one-off has one time, also when it
    has passed."""
    if rule.get("kind") == "folder":
        return after + FOLDER_POLL  # the next look
    if "at" in rule:
        return _moment(rule["at"])
    if "every_hours" in rule:
        return after + rule["every_hours"] * 3600
    hour, minute = map(int, rule["time"].split(":"))
    start = datetime.fromtimestamp(after)
    for offset in range(8):
        day = start + timedelta(days=offset)
        moment = day.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if moment.weekday() in rule["days"] and moment.timestamp() > after:
            return moment.timestamp()
    raise AssertionError("a rule with days always has a time within 8 days")


def _first(rule: dict, now: float) -> float:
    """next_at of a rule that was just set or turned on. A one-off in the past is refused: it would start at once."""
    moment = next_time(rule, now)
    if moment <= now:
        raise RunError([t("schedule_at_past")])
    return moment


# --- watched folders -----------------------------------------------------------------------------------------

def _look(rule: dict) -> dict[str, list[int]]:
    """{name: [size, mtime_ns]} of the plain files in the rule's folder that match its pattern. Hidden files, the
    files of a download or an editor in progress, folders and links are left out. Raises OSError when the folder
    cannot be read. Only reads."""
    found = {}
    pattern = rule["pattern"].lower()
    with os.scandir(rule["path"]) as entries:
        for entry in entries:
            name = entry.name
            if name.startswith((".", "~$")) or name.lower().endswith(SKIP_SUFFIXES) \
                    or not fnmatch.fnmatchcase(name.lower(), pattern):
                continue
            try:
                if entry.is_symlink() or not entry.is_file(follow_symlinks=False):
                    continue
                stat = os.stat(entry.path, follow_symlinks=False)  # not of the entry: Windows keeps an older size there
            except OSError:
                continue  # it went away meanwhile
            found[name] = [stat.st_size, stat.st_mtime_ns]
    return found


class _Changed(Exception):
    """The file is not the one that was looked at."""


class _TooLarge(RunError):
    """No run can take this file: it does not wait, and those after it go on."""


def _take(path: str, seen: list[int], into: str) -> str:
    """A copy of a file of a watched folder. Somebody else may write there: between the look and the copy the name may have become a link to
    another file of the user. So what is read is the open file, and only when it is the plain file with the size and time that _look() saw."""
    target = os.path.join(into, os.path.basename(path))
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0))
    except OSError as e:
        if os.path.islink(path) or not os.path.exists(path):
            raise _Changed() from None
        raise RunError([f"{os.path.basename(path)}: {e.strerror or type(e).__name__}"]) from None
    with os.fdopen(fd, "rb") as source:
        now = os.fstat(source.fileno())
        if os.path.islink(path) or not stat.S_ISREG(now.st_mode) or [now.st_size, now.st_mtime_ns] != list(seen):
            raise _Changed()
        if now.st_size > FILES_SIZE_LIMIT:
            raise _TooLarge([t("input_files_too_large", id=os.path.basename(path), limit=FILES_SIZE_LIMIT // 1024 // 1024)])
        if now.st_size > shutil.disk_usage(into).free:
            raise RunError([t("run_disk_full")])
        left = now.st_size
        try:
            with open(target, "xb") as copy:
                while left and (data := source.read(min(left, 1024 * 1024))):
                    copy.write(data)
                    left -= len(data)
                more = source.read(1)
        except OSError as e:
            raise RunError([f"{os.path.basename(path)}: {e.strerror or type(e).__name__}"]) from None
        if left or more:
            raise _Changed()
    return target


def _baseline(rule: dict) -> dict[str, list]:
    """The `seen` of a folder rule that was just set: the files that are there now are done."""
    try:
        return {name: [*stat, True] for name, stat in _look(rule).items()}
    except OSError:
        raise RunError([t("schedule_bad_folder")]) from None


def watch_step(seen: dict, found: dict, limit: int = FOLDER_RUNS) -> tuple[dict, list[str]]:
    """One look at a folder. seen: {name: [size, mtime_ns, done]} of the last look; found: what _look returns now.
    Returns the new `seen` and the names to run now: new files whose size and time are the same as at the last
    look, the oldest first, at most `limit`. A name that is gone from the folder is forgotten."""
    out, ready = {}, []
    for name, stat in sorted(found.items(), key=lambda kv: (kv[1][1], kv[0])):
        old = seen.get(name)
        done = bool(old and old[2])
        if old and not done and old[:2] == stat and len(ready) < limit:
            ready.append(name)
            done = True
        out[name] = [*stat, done]
    return out, ready


def _file_input(wf) -> tuple[str, dict]:
    """The first file input of a workflow: the one that a new file of a watched folder goes into."""
    found = next(((key, spec) for key, spec in wf.inputs.items() if spec["type"] == "file"), None)
    if found is None:
        raise RunError([t("schedule_folder_needs_input")])
    return found


# --- the schedules -------------------------------------------------------------------------------------------

@contextmanager
def _language(lang):
    """The texts made inside are in a schedule's language; then the thread has its own language again."""
    previous = getattr(i18n._local, "lang", None)  # the request's own language, or None (not the default)
    i18n.set_request(lang)
    try:
        yield
    finally:
        i18n.set_request(previous)


def _name(name) -> str:
    name = " ".join(str(name or "").split())
    if len(name) > NAME_LIMIT:
        raise RunError([t("label_too_long", limit=NAME_LIMIT)])
    return name


def _add(home: Path, item: dict) -> None:
    with _lock:
        items = load(home)
        if len(items) >= MAX_SCHEDULES:
            raise RunError([t("schedule_too_many", limit=MAX_SCHEDULES)])
        _save(home, [*items, item])


def _workflow(ref: str, home: Path) -> tuple[str, str]:
    source, template_id = templates.resolve(ref, home)
    return templates.read(source, template_id, home), f"{source}:{template_id}"


def _check_inputs(engine, text: str, values: dict, folder: bool = False) -> None:
    """folder: a folder rule gives the first file input its file at each run, so that input is not checked here."""
    wf = schema.parse(text)
    first = _file_input(wf)[0] if folder else None
    if any(spec["type"] == "file" and spec.get("required", True) for key, spec in wf.inputs.items() if key != first):
        raise RunError([t("schedule_needs_files")])
    if first:
        wf.inputs[first] = {**wf.inputs[first], "required": False}
    _, problems = engine._inputs(wf, values, {})
    if problems:
        raise RunError(problems)


def create(engine, ref: str, values: dict, rule, name: str = "", every_step: str = "", privacy: str = "",
           output_dir: str | None = None) -> dict:
    home = engine.home
    text, ref = _workflow(ref, home)
    values = {str(k): v for k, v in (values or {}).items()}
    rule = clean_rule(rule)
    folder = rule.get("kind") == "folder"
    _check_inputs(engine, text, values, folder)
    given = _file_input(schema.parse(text))[0] if folder else ""
    engine.unattended_check(text, values, privacy, every_step, given)  # its models, as at its time
    name = _name(name)
    now = time.time()
    item = {"id": secrets.token_hex(6), "name": name or i18n.localized(schema.parse(text).data.get("name")) or ref,
            "template": ref, "values": values, "every_step": every_step or "", "privacy": privacy or "",
            "output_dir": output_dir, "lang": i18n.current(), "rule": rule, "enabled": True, "created": now,
            "next_at": _first(rule, now), "last_at": None, "last_run": None, "last_error": None}
    if folder:
        item["seen"] = _baseline(rule)
    _add(home, item)
    return item


def _check_prompt(chats, conversation: dict, prompt, model) -> tuple[str, str]:
    """(the message, the model) of a scheduled message, checked as its turn will be: the text, the model, the
    unattended rule (an `auto` kind needs a model that passes it), the conversation's privacy and access."""
    if not isinstance(prompt, str) or not prompt.strip():
        raise RunError([t("schedule_prompt_empty")])
    prompt = prompt.strip()
    if len(prompt) > PROMPT_LIMIT:
        raise RunError([t("chat_text_too_long", limit=PROMPT_LIMIT)])
    model = model.strip() if isinstance(model, str) else ""
    problem = chats.engine.provider_problem(model)  # also refuses no model: a schedule names its own
    if problem:
        raise RunError([problem])
    chats.check(conversation, model, True)
    return prompt, model


def create_prompt(chats, prompt, model, rule, name: str = "", conversation: str = "", **rights) -> dict:
    """A scheduled message for the conversation with this id, or for a new one (titled with the name, else with
    the start of the message). chats: the server's chat.Chats. rights: the access, folder and privacy of a new
    conversation (what the composer shows), checked as the turn will be."""
    home = chats.home
    if rights and (conversation or not set(rights) <= {*chat.RIGHTS, "project"}):
        raise RunError([t("bad_request")])
    rights = chats._clean(rights, chat.BLANK)
    target = chats.get(conversation) if conversation else chats.in_project({**chat.BLANK, **rights})
    prompt, model = _check_prompt(chats, target, prompt, model)
    rule = clean_rule(rule)
    if rule.get("kind") == "folder":
        raise RunError([t("bad_request")])  # a folder starts a workflow with the file, not a message
    name = _name(name) or " ".join(prompt.split())[:60]
    now = time.time()
    item = {"id": secrets.token_hex(6), "kind": "prompt", "name": name, "prompt": prompt, "model": model,
            "conversation": conversation, "lang": i18n.current(), "rule": rule, "enabled": True, "created": now,
            "next_at": _first(rule, now), "last_at": None, "last_message": None, "last_error": None}
    if len(load(home)) >= MAX_SCHEDULES:  # before a conversation is made for it (_add checks again, under the lock)
        raise RunError([t("schedule_too_many", limit=MAX_SCHEDULES)])
    if not conversation:
        item["conversation"] = chats.create(title=name, **rights)["id"]
    try:
        _add(home, item)
        chats.update(item["conversation"], {"schedule": item["id"]})
    except RunError:
        if not conversation:
            chats.delete(item["conversation"])
        raise
    return item


def update(engine, schedule_id: str, changes: dict, chats=None) -> dict:
    """Changes `enabled`, `rule`, `name`, and for a scheduled message `prompt` and `model`. What changes is checked
    as when the schedule was made. chats: the server's chat.Chats (needed for a scheduled message's text and model)."""
    home = engine.home
    current = next((s for s in load(home) if s["id"] == schedule_id), None)
    if current is None:
        raise RunError([t("schedule_not_found", id=schedule_id)])
    rule = clean_rule(changes["rule"]) if "rule" in changes else None
    name = _name(changes.get("name")) if "name" in changes else None
    if name is not None and not name:
        raise RunError([t("label_too_long", limit=NAME_LIMIT)])
    seen = None
    if rule is not None and rule.get("kind") == "folder" and rule != current["rule"]:
        if current.get("kind") == "prompt":
            raise RunError([t("bad_request")])
        _check_inputs(engine, _workflow(current["template"], home)[0], current.get("values") or {}, True)
        seen = _baseline(rule)  # the files that are there now are not run
    text = {}
    if current.get("kind") == "prompt" and ("prompt" in changes or "model" in changes):
        if chats is None:
            raise RunError([t("bad_request")])
        prompt, model = _check_prompt(chats, chats.get(current.get("conversation") or ""),
                                      changes.get("prompt", current.get("prompt")), changes.get("model", current.get("model")))
        text = {"prompt": prompt, "model": model}

    def apply(item: dict) -> None:
        new_rule = rule is not None and rule != item["rule"]  # the form sends the rule back also when only the name changed
        if "enabled" in changes:
            item["enabled"] = changes["enabled"] is True
        if new_rule:
            item["rule"] = rule
            item.pop("folder_gone", None)
            if seen is not None:
                item["seen"] = seen
            else:
                item.pop("seen", None)
        if name is not None:
            item["name"] = name
        if item.get("kind") == "prompt":
            item.update(text)
        if new_rule or (item["enabled"] and "enabled" in changes):
            item["next_at"] = _first(item["rule"], time.time())  # turned on again: from now, no missed times
    out = _change(home, schedule_id, apply)
    if out.get("kind") == "prompt":
        _mark(home, chats, out.get("conversation") or "")
    return out


def delete(home: Path, schedule_id: str, chats=None) -> None:
    """chats: the server's chat.Chats, so that the conversation of a scheduled message loses its clock mark."""
    with _lock:
        items = load(home)
        found = next((s for s in items if s["id"] == schedule_id), None)
        if found is None:
            raise RunError([t("schedule_not_found", id=schedule_id)])
        items = [s for s in items if s["id"] != schedule_id]
        _save(home, items)
    if found.get("kind") == "prompt":
        _mark(home, chats, found.get("conversation") or "")


def _mark(home: Path, chats, conversation: str) -> None:
    """The clock mark of a conversation (its `schedule`): a scheduled message that will still be sent there, or a
    paused repeating one (deleting the conversation deletes it too, and the mark leads to its Resume). A one-off
    that is off (sent, refused or paused) and a deleted schedule leave no mark."""
    if chats is None or not conversation:
        return
    on = next((s["id"] for s in load(home) if s.get("kind") == "prompt" and s.get("conversation") == conversation
               and (s.get("enabled") or "at" not in s["rule"])), "")
    try:
        chats.update(conversation, {"schedule": on})
    except RunError:
        pass  # the conversation was deleted


def refresh_marks(home: Path, chats) -> None:
    """At the start: the marks as _mark sets them (older versions kept the mark of a one-off that was sent)."""
    for conversation in {s.get("conversation") or "" for s in load(home) if s.get("kind") == "prompt"}:
        _mark(home, chats, conversation)


def listing(engine, chats=None) -> list[dict]:
    """The schedules with their kind and the status of each one's last run. For a scheduled message: "running"
    while its conversation has a turn, else the status of the conversation's last reply, and none when its last
    message got no reply (chats: the server's chat.Chats; without it the status is not known)."""
    out = []
    for item in load(engine.home):
        if item.get("kind") == "prompt":
            out.append({**item, "last_status": _message_status(chats, item.get("conversation") or "")})
            continue
        run = engine.store.run(item["last_run"]) if item.get("last_run") else None
        out.append({**{key: value for key, value in item.items() if key not in ("workflow_yaml", "seen")}, "kind": "workflow",
                    "last_status": run["status"] if run else None})
    return out


def _message_status(chats, conversation: str) -> str | None:
    if chats is None:
        return None
    try:
        if chats.busy(conversation):
            return "running"
        messages = chats.messages(conversation)
    except RunError:
        return None  # the conversation was deleted
    # a message that was left without a reply (the server ended in its turn) has no status
    return messages[-1]["status"] if messages and messages[-1]["role"] == "assistant" else None


def _send(chats, item: dict) -> int:
    """Sends a scheduled message to its conversation, now. Returns the id of the user message. Raises chat.Busy
    while the conversation has a running turn, chat.NotFound when it is gone, RunError when the turn is refused."""
    key = (str(chats.home), item.get("conversation") or "")
    with _language(item.get("lang")):  # the turn's thread keeps this language: its errors, and the notification
        previous = _awaited.get(key)
        _awaited[key] = item["id"]
        try:
            return chats.send(key[1], item.get("prompt") or "", item.get("model") or "", source="schedule", unattended=True)
        except BaseException:
            if previous is None:
                _awaited.pop(key, None)
            else:
                _awaited[key] = previous  # the turn that runs there (chat.Busy) is still awaited
            raise


def start(engine, item: dict, kick=None, file: str | None = None) -> str:
    """One run of a schedule, now. kick: the Automation's, for a run that saves its results to a folder. file: for a
    folder rule, a copy of the new file (_take), which goes into the run."""
    with _language(item.get("lang")):
        text, ref = _workflow(item["template"], engine.home)  # as it is now
        files = {}
        if item["rule"].get("kind") == "folder":
            if file is None:
                raise RunError([t("schedule_folder_run_now")])
            files = {_file_input(schema.parse(text))[0]: [file]}  # the engine checks it and the other inputs
        else:
            _check_inputs(engine, text, item.get("values") or {})
        run_id = engine.start(text, item.get("values") or {}, files, template=ref, launch=False, move_files=bool(files),
                              privacy=item.get("privacy") or "", every_step=item.get("every_step") or "", unattended=True)
    engine.store.update_run(run_id, schedule=item["id"], output_dir=item.get("output_dir"))
    engine.launch(run_id)
    if item.get("output_dir") and kick:
        kick()
    return run_id


def run_now(engine, schedule_id: str, kick=None, chats=None):
    """Starts the schedule now, whatever its rule says. Returns the run id; for a scheduled message the id of the
    message it sent (chats: the server's chat.Chats; chat.Busy while the conversation has a running turn)."""
    item = next((s for s in load(engine.home) if s["id"] == schedule_id), None)
    if item is None:
        raise RunError([t("schedule_not_found", id=schedule_id)])
    if item.get("kind") == "prompt":
        if chats is None:
            raise RunError([t("bad_request")])
        message_id = _send(chats, item)
        _change(engine.home, schedule_id, lambda s: s.update(last_at=time.time(), last_message=message_id, last_error=None))
        return message_id
    run_id = start(engine, item, kick)
    _change(engine.home, schedule_id, lambda s: s.update(last_at=time.time(), last_run=run_id, last_error=None))
    return run_id


# --- the thread of the web server ----------------------------------------------------------------------------

class Scheduler:
    def __init__(self, engine, kick=None, notify_fn=None, maintenance=None, chats=None):
        """chats: the server's chat.Chats. Without it scheduled messages are left alone (they stay due)."""
        self.engine = engine
        self.kick = kick
        self.chats = chats
        if chats is not None:
            chats.on_finish = self.finished
        self.notify = notify_fn or notify
        self.wake = threading.Event()
        self.stopping = threading.Event()
        self.maintenance = maintenance
        self.next_maintenance = 0.0
        self.watching = False  # a folder rule is on: the loop looks every FOLDER_POLL seconds
        self.thread: threading.Thread | None = None

    def begin(self) -> None:
        self.thread = threading.Thread(target=self._loop, name="mehteran-scheduler", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stopping.set()
        self.wake.set()
        if self.thread:
            self.thread.join(timeout=2)

    def _loop(self) -> None:
        while not self.stopping.is_set():
            try:
                self.tick()
                if self.maintenance and time.monotonic() >= self.next_maintenance:
                    self.next_maintenance = time.monotonic() + 86400
                    self.maintenance()
            except Exception as e:  # noqa: BLE001 - the thread must not die; shown in the terminal (or the log)
                print(f"[mehteran scheduler] {type(e).__name__}: {e}", flush=True)
            self.wake.wait(FOLDER_POLL if self.watching else TICK)
            self.wake.clear()

    def tick(self, now: float | None = None) -> list[str]:
        """Starts the schedules whose time has come and sends the notifications. Returns the started run ids (for
        a scheduled message: the id of its conversation)."""
        now = time.time() if now is None else now
        started = []
        self.watching = False
        for item in load(self.engine.home):
            if item.get("enabled") and item["rule"].get("kind") == "folder":
                self.watching = True
                started += self._watch(item, now)
                continue
            if not item.get("enabled") or (item.get("next_at") or 0) > now:
                continue
            prompt = item.get("kind") == "prompt"
            if prompt and self.chats is None:
                continue
            once = "at" in item["rule"]
            # A one-off is spent with this start: off, and next_at stays as the time it was set for.
            result: dict = {"last_at": now, **({"enabled": False} if once else {"next_at": next_time(item["rule"], now)})}
            skipped = None
            if prompt:
                busy = self.chats.busy(item.get("conversation") or "")
            else:
                last = self.engine.store.run(item["last_run"]) if item.get("last_run") else None
                busy = bool(last and last["status"] in ("queued", "running"))
            if busy:
                skipped = t("schedule_skipped_busy")
            else:
                try:
                    if prompt:
                        result.update(last_message=_send(self.chats, item), last_error=None)
                        started.append(item["conversation"])
                    else:
                        result.update(last_run=start(self.engine, item, self.kick), last_error=None)
                        started.append(result["last_run"])
                except chat.Busy as e:  # a turn began meanwhile, or too many turns run
                    skipped = str(e.messages[0])
                except (RunError, templates.TemplateError, schema.WorkflowError) as e:
                    messages = e.messages() if isinstance(e, schema.WorkflowError) else e.messages
                    result["last_error"] = str(messages[0]) if messages else str(e)
                    if isinstance(e, chat.NotFound):
                        result["enabled"] = False  # its conversation was deleted: no later time can work
                    self.notify("Mehteran", t("notify_not_started", name=item["name"], error=result["last_error"]))
            if skipped:
                result["last_error"] = skipped
                if once:  # not lost: it stays due and starts at a later check
                    if item.get("last_error") == skipped:
                        continue
                    result = {"last_error": skipped}
            def apply(s: dict, r=result, seen=item) -> None:
                if s.get("rule") != seen["rule"] or s.get("next_at") != seen.get("next_at"):  # edited during the start
                    r = {key: value for key, value in r.items() if key not in ("enabled", "next_at")}
                s.update(r)
            try:
                changed = _change(self.engine.home, item["id"], apply)
            except RunError:
                continue  # deleted meanwhile
            if prompt and not changed.get("enabled"):  # a one-off that was sent: its conversation loses the mark
                _mark(self.engine.home, self.chats, item.get("conversation") or "")
        self._notifications()
        return started

    def _watch(self, item: dict, now: float) -> list[str]:
        """One look at the folder of a folder rule: starts a run for each new file that is ready. A run that cannot
        start (for example, a deleted workflow) leaves its file waiting for the next look. Returns the run ids."""
        if now - (item.get("looked_at") or 0) < FOLDER_POLL - 1:
            return []  # a wake-up of the loop, not a new look: "the same at two looks" needs time between them
        rule, result, started = item["rule"], {"looked_at": now}, []
        seen = item.get("seen") or {}
        try:
            found = _look(rule)
        except OSError:
            error = t("schedule_folder_gone", folder=rule["path"])
            result.update(folder_gone=True, last_error=error)
            if not item.get("folder_gone"):
                self.notify("Mehteran", t("notify_not_started", name=item["name"], error=error))
        else:
            seen, ready = watch_step(seen, found)
            result.update(seen=seen, folder_gone=False)
            if item.get("folder_gone"):
                result["last_error"] = None
            skipped = None
            for number, name in enumerate(ready):
                try:
                    with _language(item.get("lang")):
                        wf = schema.parse(_workflow(item["template"], self.engine.home)[0])
                    formats = _file_input(wf)[1].get("formats", list(schema.FILE_FORMATS))
                    if Path(name).suffix.lower().lstrip(".") not in formats:
                        continue  # not a file this workflow reads: left alone
                    with tempfile.TemporaryDirectory(prefix="mehteran-watched-") as tmp:
                        run_id = start(self.engine, item, self.kick, _take(os.path.join(rule["path"], name), found[name], tmp))
                except _Changed:
                    seen[name][2] = False  # the next looks decide
                    continue
                except (RunError, templates.TemplateError, schema.WorkflowError) as e:
                    messages = e.messages() if isinstance(e, schema.WorkflowError) else e.messages
                    error = str(messages[0]) if messages else str(e)
                    result["last_error"] = error
                    for waiting in ready[number:] if not isinstance(e, _TooLarge) else ():
                        seen[waiting][2] = False
                    if error != item.get("last_error"):
                        self.notify("Mehteran", t("notify_not_started", name=item["name"], error=error))
                    if isinstance(e, _TooLarge):
                        skipped = error  # stays to be read when a later file starts
                        continue
                    break
                result.update(last_at=now, last_run=run_id, last_error=skipped)
                started.append(run_id)

        def apply(s: dict) -> None:
            if s.get("rule") == item["rule"]:  # not edited during the look
                s.update(result)
        try:
            _change(self.engine.home, item["id"], apply)
        except RunError:
            pass  # deleted meanwhile
        return started

    def _notifications(self) -> None:
        store = self.engine.store
        marks = ",".join("?" * len(NOTIFY))
        names = None
        for row in store._rows(f"SELECT id, status, schedule, notified FROM runs WHERE schedule IS NOT NULL "
                               f"AND status IN ({marks}) AND (notified IS NULL OR notified != status)", tuple(NOTIFY)):
            names = names if names is not None else {s["id"]: s["name"] for s in load(self.engine.home)}
            store.update_run(row["id"], notified=row["status"])
            self.notify("Mehteran", t(NOTIFY[row["status"]], name=names.get(row["schedule"]) or row["id"]))

    def finished(self, conversation: dict, message: dict) -> None:
        """Chats.on_finish: a turn ended. When it answered a scheduled message, the notification (ready or failed)
        in the schedule's language; a failed reply's error is also kept as the schedule's last_error. A reply that
        the user stopped is not announced."""
        home = self.engine.home
        schedule_id = _awaited.pop((str(Path(home)), conversation["id"]), None)
        if not schedule_id or message.get("status") not in ("ok", "failed"):
            return
        asked = [m for m in self.chats.messages(conversation["id"]) if m["role"] == "user" and m["id"] < message["id"]]
        if not asked or asked[-1].get("source") != "schedule":
            return  # this turn answered a message of the user
        item = next((s for s in load(home) if s["id"] == schedule_id), None)
        if item is None:
            return
        failed = message["status"] == "failed"
        with _language(item.get("lang")):
            if failed:
                try:
                    _change(home, schedule_id, lambda s: s.update(last_error=str(message.get("error") or "")[:2000] or None))
                except RunError:
                    pass  # deleted meanwhile
            self.notify("Mehteran", t("notify_failed" if failed else "notify_succeeded", name=item["name"]))


def notify(title: str, text: str) -> None:
    """A desktop notification (macOS: Notification Center, Linux: notify-send). Nothing elsewhere or on error.
    The texts go as arguments, never inside a script."""
    text, title = text[:300], title[:80]
    try:
        if sys.platform == "darwin":
            subprocess.run(["osascript", "-e", "on run argv", "-e",
                            "display notification (item 1 of argv) with title (item 2 of argv)", "-e", "end run",
                            text, title], timeout=10, capture_output=True)
        elif sys.platform.startswith("linux") and shutil.which("notify-send"):
            subprocess.run(["notify-send", "--app-name=Mehteran", "--", title, text], timeout=10, capture_output=True)
    except (OSError, subprocess.SubprocessError):
        pass

