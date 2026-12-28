"""Checkpoints: the state of a folder before each chat message that may change files, so that the change can be undone.

Storage, one per folder: <data>/checkpoints/<hash of the folder's path>/ (only the user may read it)
- index.json: the folder as it was last seen: every file with its content hash and its times, the links, the folders.
- log.json: {"folder", "entries"}, oldest first. An entry of the kind "turn" is one chat turn; of the kind "undo", one
  undo. entry: {id, kind, conversation, message, created, open, files: {path: [before, after]}, dirs: [made, removed],
  undone, undoes}. A state: ["f", hash, mode] a file, ["l", target] a link, ["x", size, time] a file that is not kept (packages: _package_mark),
  None absent.
- blobs/<2>/<hash>: the content of a file, compressed.

Not git: a new computer has none, and the user's own .git is never touched. A file whose times and size did not change
is not read again. Not looked into: SKIP, and folders that a program marked as a cache (is_cache) before Mehteran kept them.
Not kept: files over BIG, files that cannot be read, the hooks and the config of a .git (git runs what they name),
installed packages (PACKAGES, each folder as a whole), and a new cache folder; a change to one is seen and named, but it cannot be undone. folder_guard.py refuses a file tool there.

begin() before the turn, end() after it; a task of another model that changes files (asks.py) has an entry of its own. A turn whose process ended in between leaves its entry open: the next begin()
closes it with what changed since. begin() raises RunError when the folder cannot be kept: the turn must not start then.

Undo of a message: the files that the turns since it changed go back to what they were before it. Files that no turn
changed are left alone. The undo is an entry of its own, so that it can be taken back ("redo") while it is the last one.

The caller makes sure that nothing else of Mehteran writes to the folder meanwhile (chat.Chats).
"""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import secrets
import shutil
import stat
import threading
import time
import zlib
from pathlib import Path

from . import paths
from .engine import RunError
from .i18n import t

# .remember: notes that a plugin of the user's Claude Code writes while it works; they are no change of the project
SKIP = {".remember", ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache",
        ".ruff_cache", ".tox", ".next", ".nuxt", ".gradle", ".DS_Store", "Thumbs.db"}
PACKAGES = {"node_modules", ".venv", "venv", ".tox"}  # of SKIP: a program that runs later reads its code from here
MAX_PACKAGE_FILES = 300_000
CACHE_TAG = b"Signature: 8a477f597d28d172789f06886806bc55"  # the start of a CACHEDIR.TAG (bford.info/cachedir)
BIG = 50 * 1024 * 1024          # bytes of one file
MAX_FILES = 50_000
MAX_BYTES = 2 * 1024 ** 3       # of all kept files
MIN_FREE = 500 * 1024 * 1024    # disk space that stays free
KEEP = 50                       # entries of one folder
SETTLED = 2 * 10 ** 9           # ns: a file changed this shortly before the last look is read again
DIFF_BYTES, DIFF_LINES = 400_000, 5000  # a larger file is not compared line by line
_log_cache: dict[str, tuple[tuple, dict]] = {}
_cache_lock = threading.Lock()


# --- files of the store ------------------------------------------------------------------------------------------

def _store(home: Path, folder: str) -> Path:
    return Path(home) / "checkpoints" / hashlib.sha256(os.path.normcase(folder).encode("utf-8", "surrogateescape")).hexdigest()[:24]


def _write(path: Path, data: bytes) -> None:
    tmp = path.with_name(f"{path.name}.{secrets.token_hex(4)}.tmp")
    try:
        with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600), "wb") as f:
            f.write(data)
        paths.replace(tmp, path)
    except OSError:
        tmp.unlink(missing_ok=True)
        raise


def _json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _log(store: Path) -> dict:
    """log.json, for reading only (kept until the file changes: the page asks several times a second)."""
    path = store / "log.json"
    try:
        found = path.stat()
    except OSError:
        return {"entries": []}
    mark = (found.st_mtime_ns, found.st_size, found.st_ino)
    with _cache_lock:
        cached = _log_cache.get(str(store))
        if cached and cached[0] == mark:
            return cached[1]
    data = _json(path)
    data["entries"] = [e for e in data.get("entries") or [] if isinstance(e, dict)]
    with _cache_lock:
        if len(_log_cache) >= 16:
            _log_cache.clear()
        _log_cache[str(store)] = (mark, data)
    return data


def _save(store: Path, folder: str, entries: list[dict], index: dict, before: dict) -> None:
    """The log, then the index, then the contents that nothing names any more are removed. before: the last index."""
    old = _log(store)["entries"]
    kept = entries[-KEEP:]
    _write(store / "log.json", json.dumps({"folder": folder, "entries": kept}).encode())
    _write(store / "index.json", json.dumps(index).encode())
    gone = _hashes(before, [*old, *entries]) - _hashes(index, kept)
    for name in gone:
        (store / "blobs" / name[:2] / name).unlink(missing_ok=True)


def _hashes(index: dict, entries: list[dict]) -> set[str]:
    out = {item[0] for item in (index.get("files") or {}).values()}
    for entry in entries:
        out.update(state[1] for pair in entry["files"].values() for state in pair if state and state[0] == "f")
    return out


def _content(store: Path, name: str) -> bytes:
    data = zlib.decompress((store / "blobs" / name[:2] / name).read_bytes())
    if hashlib.sha256(data).hexdigest() != name:
        raise OSError("a kept file is damaged")
    return data


# --- looking at the folder ---------------------------------------------------------------------------------------

def is_cache(folder: str) -> bool:
    try:
        with open(os.path.join(folder, "CACHEDIR.TAG"), "rb") as f:
            return f.read(len(CACHE_TAG)) == CACHE_TAG
    except OSError:
        return False


def _git_programs(path: str, name: str) -> dict[str, list]:
    """{path: [size, time]} of what git runs or reads its commands from: .git/config and .git/hooks (or a .git file)."""
    out = {}
    try:
        hooks = [f"hooks/{n}" for n in os.listdir(os.path.join(path, "hooks"))]
    except OSError:
        hooks = []
    for rel in ("", "config", *hooks):
        try:
            info = os.stat(os.path.join(path, rel) if rel else path, follow_symlinks=False)
        except OSError:
            continue
        if not stat.S_ISDIR(info.st_mode):
            out[f"{name}/{rel}".rstrip("/").encode("utf-8", "replace").decode()] = [info.st_size, info.st_mtime_ns]
    return out


def _package_mark(path: str) -> list:
    """[entries, sum of a hash of each one's path, kind, size and times] of installed packages: enough to see that something
    in them changed. A link, and a file with such a name, is marked by itself. More than MAX_PACKAGE_FILES entries: a mark
    that is never the same, so that the folder is named as changed."""
    count, total, waiting = 0, 0, [(path, "")]

    def add(full: str, rel: str) -> os.stat_result | None:
        nonlocal count, total
        try:
            info = os.stat(full, follow_symlinks=False)  # not DirEntry.stat(): on Windows it can be out of date
            link = os.readlink(full) if stat.S_ISLNK(info.st_mode) else ""
        except OSError:
            return None
        count += 1
        one = repr((rel, link, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)).encode("utf-8", "surrogateescape")
        total = (total + int.from_bytes(hashlib.sha256(one).digest()[:8], "big")) % 2 ** 64
        return info

    top = add(path, "")
    if top is None or not stat.S_ISDIR(top.st_mode):
        return [count, f"{total:x}"]
    while waiting:
        full, rel = waiting.pop()
        try:
            names = os.listdir(full)
        except OSError:
            continue
        for name in names:
            if count >= MAX_PACKAGE_FILES:
                return [count, secrets.token_hex(8)]  # not the time: the clock of Windows can stand still between two looks
            info = add(os.path.join(full, name), f"{rel}/{name}")
            if info is not None and stat.S_ISDIR(info.st_mode):
                waiting.append((os.path.join(full, name), f"{rel}/{name}"))
    return [count, f"{total:x}"]


def _scan(store: Path, folder: str, last: dict, keep: bool = True) -> dict:
    """The folder now: {"taken", "files": {path: [hash, mode, size, mtime, ctime]}, "links", "left", "dirs"}. The
    content of each new or changed file is kept (keep). Raises RunError when the folder is too large or cannot be kept."""
    known, taken, tracked = last.get("files") or {}, last.get("taken") or 0, set(last.get("dirs") or [])
    out: dict = {"taken": time.time_ns(), "files": {}, "links": {}, "left": {}, "dirs": []}
    total = 0
    try:
        store.mkdir(parents=True, exist_ok=True, mode=0o700)
        (store / "blobs").mkdir(exist_ok=True, mode=0o700)
        if shutil.disk_usage(store).free < MIN_FREE:
            raise RunError([t("checkpoint_disk")])
        waiting = [""]
        while waiting:
            base = waiting.pop()
            with os.scandir(os.path.join(folder, base) if base else folder) as found:
                items = sorted(found, key=lambda e: e.name)
            if base and base not in tracked and any(e.name == "CACHEDIR.TAG" for e in items) \
                    and is_cache(os.path.join(folder, base)):
                out["left"][base.encode("utf-8", "replace").decode()] = [0, 0]  # named when it is new, never looked into
                continue
            if base:
                out["dirs"].append(base)
            for item in items:
                rel = f"{base}/{item.name}" if base else item.name
                if item.name == ".git":
                    out["left"].update(_git_programs(item.path, rel))
                if item.name in PACKAGES:  # also a link or a file with this name
                    out["left"][rel.encode("utf-8", "replace").decode()] = _package_mark(item.path)
                if item.name in SKIP:
                    continue
                name = rel.encode("utf-8", "replace").decode()
                try:
                    if item.is_symlink():
                        out["links"][name] = os.readlink(item.path)
                        continue
                    if item.is_dir(follow_symlinks=False):
                        waiting.append(rel)
                        continue
                    info = os.stat(item.path, follow_symlinks=False)  # item.stat() has no ctime of use on Windows
                except FileNotFoundError:  # gone meanwhile
                    continue
                if not stat.S_ISREG(info.st_mode):
                    continue
                if len(out["files"]) >= MAX_FILES:
                    raise RunError([t("checkpoint_too_many", limit=MAX_FILES)])
                if info.st_size > BIG or name != rel:
                    out["left"][name] = [info.st_size, info.st_mtime_ns]
                    continue
                total += info.st_size
                if total > MAX_BYTES:
                    raise RunError([t("checkpoint_too_large", limit=MAX_BYTES // 1024 ** 3)])
                times, was = [info.st_size, info.st_mtime_ns, info.st_ctime_ns], known.get(name)
                if was and was[2:] == times and max(times[1:]) < taken - SETTLED:
                    out["files"][name] = [was[0], stat.S_IMODE(info.st_mode), *times]
                    continue
                try:
                    with open(item.path, "rb") as f:
                        data = f.read()
                except FileNotFoundError:
                    continue
                except PermissionError:
                    out["left"][name] = [info.st_size, info.st_mtime_ns]
                    continue
                digest = hashlib.sha256(data).hexdigest()
                blob = store / "blobs" / digest[:2] / digest
                if keep and not blob.exists():
                    blob.parent.mkdir(exist_ok=True, mode=0o700)
                    _write(blob, zlib.compress(data, 1))
                out["files"][name] = [digest, stat.S_IMODE(info.st_mode), *times]
    except OSError as e:
        raise RunError([t("checkpoint_failed", error=e.strerror or type(e).__name__)]) from None
    return out


def _state(index: dict, path: str) -> list | None:
    if path in (index.get("files") or {}):
        digest, mode = index["files"][path][:2]
        return ["f", digest, mode]
    if path in (index.get("links") or {}):
        return ["l", index["links"][path]]
    if path in (index.get("left") or {}):
        return ["x", *index["left"][path]]
    return None


def _compare(before: dict, after: dict) -> dict:
    """{"files": {path: [before, after]}, "dirs": [made, removed]}."""
    names = {name for index in (before, after) for kind in ("files", "links", "left") for name in index.get(kind) or {}}
    files = {name: pair for name in sorted(names) if (pair := [_state(before, name), _state(after, name)])[0] != pair[1]}
    old, new = set(before.get("dirs") or []), set(after.get("dirs") or [])
    return {"files": files, "dirs": [sorted(new - old), sorted(old - new)]}


# --- a turn --------------------------------------------------------------------------------------------------------

def _entry(kind: str, conversation: str, message: int) -> dict:
    return {"id": secrets.token_hex(6), "kind": kind, "conversation": conversation, "message": message, "created": time.time(),
            "open": True, "files": {}, "dirs": [[], []], "undone": False, "undoes": []}


def _closed(entries: list[dict], before: dict, after: dict) -> list[dict]:
    """The entries, with an open one closed (a crash left it, or a task of another model begins): not kept when nothing changed."""
    out = [{**e, "open": False, **_compare(before, after)} if e["open"] else e for e in entries]
    return [new for old, new in zip(entries, out) if not old["open"] or new["files"] or any(new["dirs"])]


def begin(home: Path, folder: str, conversation: str, message: int) -> str:
    """Keeps the folder as it is now. Returns the entry's id."""
    store = _store(home, folder)
    last = _json(store / "index.json")
    now = _scan(store, folder, last)
    entry = _entry("turn", conversation, message)
    try:
        _save(store, folder, [*_closed(_log(store)["entries"], last, now), entry], now, last)
    except OSError as e:
        raise RunError([t("checkpoint_failed", error=e.strerror or type(e).__name__)]) from None
    return entry["id"]


def end(home: Path, folder: str, entry_id: str) -> None:
    """What the turn changed. An entry that changed nothing is not kept."""
    store = _store(home, folder)
    last = _json(store / "index.json")
    now = _scan(store, folder, last)
    entries = [{**e, "open": False, **_compare(last, now)} if e["id"] == entry_id else e for e in _log(store)["entries"]]
    try:
        _save(store, folder, [e for e in entries if e["id"] != entry_id or e["files"] or any(e["dirs"])], now, last)
    except OSError as e:
        raise RunError([t("checkpoint_failed", error=e.strerror or type(e).__name__)]) from None


# --- what a message changed ----------------------------------------------------------------------------------------

def _joined(entries: list[dict]) -> dict[str, list]:
    """{path: [before the first entry, after the last one]}, without a path that ended as it began."""
    out: dict[str, list] = {}
    for entry in entries:
        for path, (before, after) in entry["files"].items():
            out[path] = [out[path][0] if path in out else before, after]
    return {path: pair for path, pair in sorted(out.items()) if pair[0] != pair[1]}


def _of(entries: list[dict], conversation: str, message: int) -> list[dict]:
    return [e for e in entries if e["kind"] == "turn" and e["conversation"] == conversation and e["message"] == message]


def _kind(before, after) -> str:
    return "added" if before is None else "deleted" if after is None else "changed"


def _text(store: Path, state: list | None) -> str | None:
    """The text of a state ("" for an absent file), or None when it cannot be compared."""
    if state is None:
        return ""
    if state[0] != "f":
        return None
    try:
        data = _content(store, state[1])
        return None if len(data) > DIFF_BYTES or b"\0" in data else data.decode("utf-8")
    except (OSError, ValueError, zlib.error):
        return None


def _first_line(store: Path, before, after) -> int:
    """The first line of the file as it is now that differs (an editor opens there); 1 when it is not known."""
    old, new = _text(store, before), _text(store, after)
    if not old or not new:
        return 1
    a, b = old.splitlines(), new.splitlines()
    same = next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return max(1, min(same + 1, len(b)))


def changes(home: Path, folder: str, conversation: str, message: int, limit: int = 200) -> dict | None:
    """What the turns of this message changed: {"files": [{path, kind, line}], "total"}, or None for nothing."""
    store = _store(home, folder)
    found = _joined([e for e in _of(_log(store)["entries"], conversation, message) if not e["undone"]])
    if not found:
        return None
    return {"total": len(found), "files": [{"path": path, "kind": _kind(*pair), "line": _first_line(store, *pair)}
                                           for path, pair in sorted(found.items(), key=_hidden)[:limit]]}


def of_entry(home: Path, folder: str, entry_id: str, limit: int = 30) -> list[dict]:
    """What one entry changed: [{path, kind}]."""
    entry = next((e for e in _log(_store(home, folder))["entries"] if e["id"] == entry_id), {"files": {}})
    return [{"path": path, "kind": _kind(*pair)} for path, pair in sorted(entry["files"].items(), key=_hidden)[:limit]]


def _hidden(item: tuple) -> bool:
    """Hidden files after the others: they are seldom what the user asked for."""
    return any(part.startswith(".") for part in item[0].split("/"))


def state(home: Path, folder: str, conversation: str, message: int) -> dict:
    """{"undo", "redo", "undone"}: what can be done now with the changes of this message."""
    entries = _log(_store(home, folder))["entries"]
    mine = _of(entries, conversation, message)
    active = any(not e["undone"] and e["files"] for e in mine)
    last = entries[-1] if entries else None
    return {"undo": active, "undone": bool(mine) and not active,
            "redo": not active and bool(last) and last["kind"] == "undo" and any(e["id"] in last["undoes"] for e in mine)}


def diff(home: Path, folder: str, conversation: str, message: int, path: str) -> dict:
    """The change of one file as lines of a unified diff: {"lines": [...]} or {"lines": None} when it is not shown (not a
    text, or too large)."""
    store = _store(home, folder)
    mine = _of(_log(store)["entries"], conversation, message)
    pair = _joined([e for e in mine if not e["undone"]] or mine).get(path)
    if pair is None:
        raise RunError([t("checkpoint_gone")])
    old, new = _text(store, pair[0]), _text(store, pair[1])
    if old is None or new is None:
        return {"lines": None}
    a, b = old.splitlines(), new.splitlines()
    if max(len(a), len(b)) > DIFF_LINES:
        return {"lines": None}
    return {"lines": [line.rstrip("\n") for line in difflib.unified_diff(a, b, n=3, lineterm="")][2:]}


# --- undo ----------------------------------------------------------------------------------------------------------

def _chosen(store: Path, conversation: str, message: int, redo: bool) -> tuple[list[dict], dict]:
    """(the entries to take back, {path: [the state to go to, the state that is expected now]})."""
    entries = _log(store)["entries"]
    if redo:
        last = entries[-1] if entries else None
        if not last or last["kind"] != "undo" or not any(e["id"] in last["undoes"] for e in _of(entries, conversation, message)):
            raise RunError([t("checkpoint_gone")])
        return [last], _joined([last])
    first = next((n for n, e in enumerate(entries) if e in _of(entries, conversation, message) and not e["undone"] and e["files"]), None)
    if first is None:
        raise RunError([t("checkpoint_gone")])
    chosen = [e for e in entries[first:] if e["kind"] == "turn" and not e["undone"]]
    return chosen, _joined(chosen)


def plan(home: Path, folder: str, conversation: str, message: int, redo: bool = False) -> dict:
    """What an undo would do now: {"files": [{path, kind, since, left}], "messages", "others", "mark"}. kind: what
    happens to the file. since: it was changed after the turns, not by them. left: it is not kept, so it stays as it
    is. messages: how many messages are taken back; others: how many of them are of other conversations. mark: undo()
    wants it back, so that it does what the user saw."""
    store = _store(home, folder)
    chosen, wanted = _chosen(store, conversation, message, redo)
    now = _scan(store, folder, _json(store / "index.json"), keep=False)
    return _plan(chosen, wanted, now, conversation)


def _plan(chosen: list[dict], wanted: dict, now: dict, conversation: str) -> dict:
    files = []
    for path, (target, expected) in wanted.items():
        current = _state(now, path)
        if current == target:
            continue
        files.append({"path": path, "kind": _kind(current, target), "since": current != expected,
                      "left": any(s is not None and s[0] == "x" for s in (target, current))})
    turns = {(e["conversation"], e["message"]) for e in chosen if e["kind"] == "turn"}
    seen = json.dumps([[e["id"] for e in chosen], [[path, _state(now, path)] for path in wanted]])
    return {"files": files, "messages": len(turns), "others": sum(1 for c, _ in turns if c != conversation),
            "mark": hashlib.sha256(seen.encode()).hexdigest()[:16]}


def undo(home: Path, folder: str, conversation: str, message: int, mark: str, redo: bool = False) -> dict:
    """Does what plan() said. Returns {"failed": [path]}: files that could not be put back. Raises Changed when the
    folder is no longer as plan() saw it."""
    store = _store(home, folder)
    chosen, wanted = _chosen(store, conversation, message, redo)
    last = _json(store / "index.json")
    before = _scan(store, folder, last)  # what is there now is kept first: the undo can be taken back
    found = _plan(chosen, wanted, before, conversation)
    if found["mark"] != mark:
        raise Changed([t("checkpoint_changed")])
    entries = _closed(_log(store)["entries"], last, before)
    entry = _entry("undo", conversation, message)
    ids = {e["id"] for e in chosen}
    entry["undoes"] = sorted(ids)
    try:
        _save(store, folder, [*entries, entry], before, last)  # an undo that a crash cuts can be taken back too
        failed = _apply(store, Path(folder), {f["path"]: wanted[f["path"]][0] for f in found["files"] if not f["left"]},
                        before, [e["dirs"] for e in chosen])
        after = _scan(store, folder, before)
        if redo:
            back = set(chosen[0]["undoes"])
            entries = [{**e, "undone": False} if e["id"] in back and not failed else e for e in entries]
            if not failed:
                entries = [e for e in entries if e["id"] not in ids]  # the undo is taken back: its entry goes
            _save(store, folder, entries, after, before)
        else:
            entries = [{**e, "undone": True} if e["id"] in ids and not failed else e for e in entries]
            _save(store, folder, [*entries, {**entry, "open": False, **_compare(before, after)}], after, before)
    except OSError as e:
        raise RunError([t("checkpoint_failed", error=e.strerror or type(e).__name__)]) from None
    return {"failed": failed}


class Changed(RunError):
    """The folder changed since the user saw what an undo would do (the routes answer 409)."""


def _apply(store: Path, folder: Path, wanted: dict[str, list | None], now: dict, dirs: list) -> list[str]:
    """Puts each path into its state: first what must go, then what must be there. Returns the paths that failed."""
    failed = []

    def place(rel: str) -> Path:
        """The path in the folder. A link among its parents would lead a write somewhere else: refused."""
        at = folder
        for part in rel.split("/")[:-1]:
            at = at / part
            if at.is_symlink():
                raise OSError("a link is in the way")
        return folder / rel

    for rel, target in wanted.items():
        current = _state(now, rel)
        if current is not None and (target is None or target[0] != current[0]):
            try:
                place(rel).unlink(missing_ok=True)
            except OSError:
                failed.append(rel)
    for rel in sorted({d for made, _ in dirs for d in made}, key=lambda d: -d.count("/")):
        try:
            place(rel).rmdir()  # a folder that the turns made, when nothing is left in it
        except OSError:
            pass
    for rel in sorted({d for _, removed in dirs for d in removed}):
        try:
            place(rel).mkdir(parents=True, exist_ok=True)
        except OSError:
            pass  # a file that belongs in it fails below
    for rel, target in wanted.items():
        if target is None or rel in failed:
            continue
        try:
            path = place(rel)
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(f".{secrets.token_hex(6)}.tmp")
            try:
                if target[0] == "l":
                    os.symlink(target[1], tmp)
                else:
                    tmp.write_bytes(_content(store, target[1]))
                    os.chmod(tmp, target[2])
                paths.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
        except (OSError, zlib.error):
            failed.append(rel)
    return failed


# --- the end of a store ---------------------------------------------------------------------------------------------

def drop_unused(home: Path, folders: set[str], conversations: set[str]) -> None:
    """Removes the checkpoints of every folder that is not in `folders` and that no conversation of these changed."""
    root = Path(home) / "checkpoints"
    kept = {_store(home, folder).name for folder in folders}
    for store in root.iterdir() if root.is_dir() else ():
        if store.name not in kept and not any(e["conversation"] in conversations for e in _log(store)["entries"]):
            shutil.rmtree(store, ignore_errors=True)
