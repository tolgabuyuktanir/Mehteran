"""Checkpoints: the state of a folder before each chat message that may change files, so that the change can be undone.

Storage, one per folder: <data>/checkpoints/<hash of the folder's path>/ (only the user may read it)
- index.json: the folder as it was last seen: every file with its content hash and its times, the links, the folders.
- log.json: {"folder", "entries"}, oldest first. An entry of the kind "turn" is one chat turn; of the kind "undo", one
  undo. entry: {id, kind, conversation, message, created, closed?, open, files: {path: [before, after]}, dirs: [made, removed],
  undone, undoes, of?}. A state: ["f", hash, mode] a file, ["l", target] a link, ["x", size, time] a file that is not kept (packages: _package_mark),
  None absent.
- blobs/<2>/<hash>: the content of a file, compressed.

Not git: a new computer has none, and the user's own .git is never touched. A file whose times and size did not change
is not read again. Not looked into: SKIP, and folders that a program marked as a cache (is_cache) before Mehteran kept them.
Not kept: files over BIG, files that cannot be read, the hooks and the config of a .git (git runs what they name),
installed packages (PACKAGES, each folder as a whole), and a new cache folder; a change to one is seen and named, but it cannot be undone. folder_guard.py refuses a file tool there.

begin() before the turn, end() after it; a task of another model that changes files (asks.py) has an entry of its own. Entries may
be open at the same time: what changes belongs to the one that began last, and at each begin() and end() what it has so far
becomes a closed entry ("of": the id of the open one), so that the log stays in the order of the changes. So two turns must not
both work in the folder itself. The second one works in a copy, and land() brings its changes in: it knows what it found in each
file and what it wrote, so the changes of the other turn, also in the same file, stay with that turn. A folder inside another one
has a log and a lock of its own: a turn in one and a landing in the other must not meet (chat.Chats sees to it). A turn
whose process ended in between leaves its entry open: the next begin() closes it with what changed since. begin() raises
RunError when the folder cannot be kept: the turn must not start then.

Undo of a message: its files go back to what they were before it, also what later messages of its conversation changed. A message of
another conversation goes back with it only when it changed one of these files later (_chosen). Files that no turn changed are left
alone. The undo is an entry of its own, so that it can be taken back ("redo") while it is the last one.

Each function that writes holds the lock of the folder (_lock), land() also while the changes come in. Nothing may wait for another
lock in there. The caller makes sure that an undo runs alone (chat.Chats).
"""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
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
KEEP = 50                       # entries of one folder; the parts of one count once, and stay or go together
LANDING = "landing.json"        # what land() is going to write, while it does
SETTLED = 2 * 10 ** 9           # ns: a file changed this shortly before the last look is read again
DIFF_BYTES, DIFF_LINES = 400_000, 5000  # a larger file is not compared line by line
_log_cache: dict[str, tuple[tuple, dict]] = {}
_cache_lock = threading.Lock()
_locks: dict[str, threading.RLock] = {}
_live: set[str] = set()  # the open entries of this process; any other open one was left by a process that ended


# --- files of the store ------------------------------------------------------------------------------------------

def _store(home: Path, folder: str) -> Path:
    return Path(home) / "checkpoints" / hashlib.sha256(os.path.normcase(folder).encode("utf-8", "surrogateescape")).hexdigest()[:24]


def _lock(store: Path) -> threading.RLock:
    with _cache_lock:
        return _locks.setdefault(str(store), threading.RLock())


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


def _save(store: Path, folder: str, entries: list[dict], index: dict, before: dict, tried: set[str] = frozenset()) -> None:
    """The log, then the index, then the contents that nothing names any more are removed. before: the last index. tried: the hashes of
    contents that land() kept."""
    old = _log(store)["entries"]
    last = list(dict.fromkeys(e.get("of") or e["id"] for e in reversed(entries)))[:KEEP]
    kept = [e for e in entries if (e.get("of") or e["id"]) in last]
    _write(store / "log.json", json.dumps({"folder": folder, "entries": kept}).encode())
    _write(store / "index.json", json.dumps(index).encode())
    gone = (_hashes(before, [*old, *entries]) | tried) - _hashes(index, kept)
    for name in gone:
        (store / "blobs" / name[:2] / name).unlink(missing_ok=True)


def _hashes(index: dict, entries: list[dict]) -> set[str]:
    out = {item[0] for item in (index.get("files") or {}).values()}
    for entry in entries:
        out.update(state[1] for pair in entry["files"].values() for state in pair if state and state[0] == "f")
    return out


def _blob(store: Path, data: bytes) -> str:
    """Keeps the content of a file. Returns its hash."""
    digest = hashlib.sha256(data).hexdigest()
    blob = store / "blobs" / digest[:2] / digest
    if not blob.exists():
        blob.parent.mkdir(exist_ok=True, mode=0o700)
        _write(blob, zlib.compress(data, 1))
    return digest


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
                digest = _blob(store, data) if keep else hashlib.sha256(data).hexdigest()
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


def _cut(entries: list[dict], found: dict, closing=None) -> list[dict]:
    """The entries, with what changed since the last look (found) given to the open one that began last. closing: the ids of the open
    entries that end here (None: all); the others stay open, after the closed ones. An entry that changed nothing is not kept."""
    opened, out = [e for e in entries if e["open"]], [e for e in entries if not e["open"]]
    stay = [] if closing is None else [e for e in opened if e["id"] not in closing]
    if opened and (found["files"] or any(found["dirs"])):
        top = opened[-1]
        out.append({**top, "open": False, "closed": time.time(), **found, **({"id": secrets.token_hex(6), "of": top["id"]} if top in stay else {})})
    return out + stay


def begin(home: Path, folder: str, conversation: str, message: int) -> str:
    """Keeps the folder as it is now. Returns the entry's id."""
    store = _store(home, folder)
    entry = _entry("turn", conversation, message)
    with _lock(store):
        last = _json(store / "index.json")
        now, entries = _scan(store, folder, last), _log(store)["entries"]
        left = {e["id"] for e in entries if e["id"] not in _live}
        try:
            _save(store, folder, [*_cut(entries, _compare(last, now), left), entry], now, last)
        except OSError as e:
            raise RunError([t("checkpoint_failed", error=e.strerror or type(e).__name__)]) from None
        _live.add(entry["id"])
    return entry["id"]


def look(home: Path, folder: str) -> None:
    """What the open turns changed so far is in the log after this, as closed parts of them."""
    _end(home, folder, "", lambda entries, found, now: _cut(entries, found, ()))


def end(home: Path, folder: str, entry_id: str) -> None:
    """What the turn changed. An entry that changed nothing is not kept."""
    _end(home, folder, entry_id, lambda entries, found, now: _cut(entries, found, {entry_id}))


def _end(home: Path, folder: str, entry_id: str, closed, tried: set[str] = frozenset()) -> None:
    store = _store(home, folder)
    with _lock(store):
        try:
            last = _json(store / "index.json")
            now = _scan(store, folder, last)
            _save(store, folder, closed(_log(store)["entries"], _compare(last, now), now), now, last, tried)
        except OSError as e:
            raise RunError([t("checkpoint_failed", error=e.strerror or type(e).__name__)]) from None
        finally:
            _live.discard(entry_id)  # also when this failed: the next begin() closes it then


def _noted(store: Path, path: str, found: list, tried: set[str]) -> tuple[str, list]:
    """(path as the index names it, [the state before, the state after]) from (the bytes found or None, their mode, the bytes written
    or None, their mode). The contents are kept; tried gets their hashes."""
    def state(data: bytes | None, mode: int) -> list | None:
        if data is None:
            return None
        tried.add(digest := _blob(store, data))
        return ["f", digest, mode]
    return path.encode("utf-8", "replace").decode(), [state(*found[:2]), state(*found[2:])]


def land(home: Path, folder: str, conversation: str, message: int, change, planned=None) -> str:
    """Changes that were made in a copy come into the folder, also while a turn works there: an entry of its own, which has nothing
    of that turn. change(note) brings them in, and calls note(path, found, its mode, written, its mode) right before it writes a file
    (the bytes, or None for no file), and note(path) when it did not write it after all. planned(): what change() is going to write, as
    (path, found, its mode, written, its mode); it is written down first, so that finish() can end what a killed process began.
    One at a time for a folder. Returns the entry's id."""
    store, noted, tried = _store(home, folder), {}, set()

    def note(path: str, *wrote) -> None:
        noted.pop(path.encode("utf-8", "replace").decode(), None)
        if wrote:
            noted.update([_noted(store, path, wrote, tried)])
    with _lock(store):
        entry = begin(home, folder, conversation, message)
        try:
            if planned:
                files = {path: _noted(store, path, wrote, tried)[1] for path, *wrote in planned()}
                _write(store / LANDING, json.dumps({"folder": folder, "entry": entry, "files": files}).encode())
            change(note)
        finally:  # also when it failed: what it wrote until then is its own
            try:
                _end(home, folder, entry, lambda entries, found, now: _landed(entries, entry, noted, found, now), tried)
            finally:
                (store / LANDING).unlink(missing_ok=True)
    return entry


def finish(home: Path, bring) -> None:
    """When the app starts: a landing that a killed process left half done is brought to its end, so that no folder has only some of
    the files of a change. bring(folder, path, before, wanted, mode, note) puts one file in, or returns False: it was changed since."""
    for plan in sorted((Path(home) / "checkpoints").glob(f"*/{LANDING}")):
        store, data, noted, tried = plan.parent, _json(plan), {}, set()

        def note(path: str, *wrote) -> None:
            noted.pop(path.encode("utf-8", "replace").decode(), None)
            if wrote:
                noted.update([_noted(store, path, wrote, tried)])
        with _lock(store):
            try:
                folder, entry, files = data["folder"], data["entry"], data["files"]
                if not Path(folder).is_dir() or _store(home, folder) != store or \
                        not any(e["id"] == entry and e["open"] for e in _log(store)["entries"]):  # closed: the stop came after the last step
                    continue
                for place in {Path(folder, path).parent for path in files}:  # what the stop left of a file that was being written
                    if place.resolve().is_relative_to(Path(folder).resolve()):
                        for left in place.glob(".*.tmp"):
                            if re.fullmatch(r"\.[0-9a-f]{12}\.tmp", left.name) and not left.is_symlink():
                                left.unlink(missing_ok=True)
                for path, states in files.items():
                    tried.update(state[1] for state in states if state)
                    before, wanted = (_content(store, state[1]) if state else None for state in states)
                    try:
                        done = any(bring(Path(folder).resolve(), path, before, wanted, (states[1] or states[0])[2], note) for _ in range(3))
                    except (OSError, ValueError):
                        done = False
                    if not done:
                        note(path)
                        print(f"[mehteran undo] not put in after a stop, because it changed since: {path}", flush=True)
                    elif path.encode("utf-8", "replace").decode() not in noted:  # it was written before the stop
                        note(path, before, (states[0] or [0, 0, 0])[2], wanted, (states[1] or [0, 0, 0])[2])
                _end(home, folder, entry, lambda entries, found, now: _landed(entries, entry, noted, found, now), tried)
            except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, zlib.error, RunError) as e:
                print(f"[mehteran undo] {type(e).__name__}: {e}", flush=True)  # the undo still has the state before it
            finally:
                plan.unlink(missing_ok=True)


def drop(home: Path, folder: str) -> None:
    """Forgets a folder that is no more: the copy that a chat worked in."""
    store = _store(home, folder)
    with _lock(store):
        for entry in _log(store)["entries"]:
            _live.discard(entry["id"])
        shutil.rmtree(store, ignore_errors=True)
    with _cache_lock:
        _log_cache.pop(str(store), None)
        _locks.pop(str(store), None)


def drop_in(home: Path, root: Path) -> None:
    """The same for every folder in `root`."""
    for log in (Path(home) / "checkpoints").glob("*/log.json"):
        folder = _json(log).get("folder")
        if isinstance(folder, str) and Path(folder).is_relative_to(root):
            shutil.rmtree(log.parent, ignore_errors=True)


def _landed(entries: list[dict], entry_id: str, noted: dict[str, list], found: dict, now: dict) -> list[dict]:
    """The entries after land(). Three steps for each file, in this order: what the turn that works in the folder did to it since the last
    look, the change that came in, and what the turn did after that."""
    def same(a: list | None, b: list | None) -> bool:
        return a == b or bool(a and b) and a[0] == b[0] == "f" and a[1] == b[1] and \
            (os.name == "nt" or a[2] & 0o777 == b[2] & 0o777)  # Windows has no such rights, and copies.py knows only these bits
    early, own, late = {}, {}, {path: pair for path, pair in found["files"].items() if path not in noted}
    for path, (before, after) in noted.items():
        ended = _state(now, path)
        began = found["files"][path][0] if path in found["files"] else ended
        before, after = began if same(began, before) else before, ended if same(ended, after) else after
        for step, pair in ((early, [began, before]), (own, [before, after]), (late, [after, ended])):
            if pair[0] != pair[1]:
                step[path] = pair
    above = {path[:at] for path in noted for at, letter in enumerate(path) if letter == "/"}
    dirs = [[[name for name in names if (name in above) is mine] for names in found["dirs"]] for mine in (True, False)]
    mine = [e for e in entries if e["id"] == entry_id]
    entries = _cut([e for e in entries if e["id"] != entry_id], {"files": early, "dirs": [[], []]}, ())
    entries = _cut([*entries, *mine], {"files": own, "dirs": dirs[0]}, {entry_id})
    return _cut(entries, {"files": late, "dirs": dirs[1]}, ())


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
    """What one entry changed, with the parts of it that were closed before its end: [{path, kind}]."""
    found = _joined([e for e in _log(_store(home, folder))["entries"] if entry_id in (e["id"], e.get("of"))])
    return [{"path": path, "kind": _kind(*pair)} for path, pair in sorted(found.items(), key=_hidden)[:limit]]


def others(home: Path, folder: str, conversation: str, since: float, named) -> tuple[list[dict], int]:
    """What other conversations changed in the folder after the time `since`, with their undos: ([{path, kind}], the number of further files
    that may only be counted). named(conversation, message): may the files of this turn be named?"""
    late = [e for e in _log(_store(home, folder))["entries"]
            if not e["open"] and e["conversation"] != conversation and e.get("closed", e["created"]) > since]
    open_to = {path for e in late if named(e["conversation"], e["message"]) for path in e["files"]}
    found = _joined(late)
    return [{"path": path, "kind": _kind(*pair)} for path, pair in sorted(found.items(), key=_hidden) if path in open_to], len(found.keys() - open_to)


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
    active = [e for e in entries if e["kind"] == "turn" and not e["undone"]]
    first = next((n for n, e in enumerate(active) if (e["conversation"], e["message"]) == (conversation, message) and e["files"]), None)
    if first is None:
        raise RunError([t("checkpoint_gone")])
    taken = {(e["conversation"], e["message"]) for e in active[first:] if e["conversation"] == conversation}
    while True:  # a message that later changed a file which goes back must go back too, as a whole; then its files count as well
        paths, more = set(), set()
        for e in active:
            names = {path for path, pair in e["files"].items() if not any(state and state[0] == "x" for state in pair)}  # "x": not put back
            if (e["conversation"], e["message"]) in taken:
                paths |= names
            elif paths & names:
                more.add((e["conversation"], e["message"]))
        if not more:
            break
        taken |= more
    chosen = [e for e in active if (e["conversation"], e["message"]) in taken]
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
    with _lock(store):
        chosen, wanted = _chosen(store, conversation, message, redo)
        last = _json(store / "index.json")
        before = _scan(store, folder, last)  # what is there now is kept first: the undo can be taken back
        found = _plan(chosen, wanted, before, conversation)
        if found["mark"] != mark:
            raise Changed([t("checkpoint_changed")])
        entries = _cut(_log(store)["entries"], _compare(last, before))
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
                entries = [{**e, "undone": False, "closed": time.time()} if e["id"] in back and not failed else e for e in entries]
                if not failed:
                    entries = [e for e in entries if e["id"] not in ids]  # the undo is taken back: its entry goes
                _save(store, folder, entries, after, before)
            else:
                entries = [{**e, "undone": True} if e["id"] in ids and not failed else e for e in entries]
                _save(store, folder, [*entries, {**entry, "open": False, "closed": time.time(), **_compare(before, after)}], after, before)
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
