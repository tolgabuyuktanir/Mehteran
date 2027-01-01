"""A copy of a chat's folder for a task that changes files (asks.py), so that several models can write at the same time. A chat works in
one too while another chat changes the same folder (chat.py, Turn.apart).

make() copies the files twice into <data>/copies/<token>/: the task works in one, the other stays as it was. put_in() compares
them and brings the task's changes into the folder, file by file:
- The folder has the file as the copy got it: the task's file takes its place.
- Both changed it: the changes are joined line by line when they are in different places of the file.
- The same lines, a file that is not text, or one that a side deleted: nothing is put in. The file is named, with the task's change
  as a diff, and the lead decides.

Not copied: what the undo does not look into (checkpoints.SKIP, caches), files over BIG, and links, except that installed packages are
linked, so that a program of the task can read them. A link that the task makes is not put in, and nothing is read through it.
Mehteran has more rights than the tools of the models, and other models work in the folder meanwhile. So a file is reached step by
step from the folder, never through a link (_parent), and nothing comes into .git and the like, whatever way the name is written.
The copies hold the user's files: only the user may read them, and drop() removes them when the task ends (sweep() after a crash).
The copy of a chat is not in the data folder but beside it (outside()): a chat may run commands, and no command may use the data folder
(providers/command_guard.py). It is not in the temporary folder either: the sandboxes of the tools let every command write there, so a
chat could change the copy of another one.
planned() says before the first file what put_in() will write; checkpoints.land() writes it down, and after a crash checkpoints.finish()
ends it. A chat's whole copy outlives a crash too: Chats._recover() brings it in.
"""

from __future__ import annotations

import difflib
import filecmp
import hashlib
import os
import secrets
import shutil
import stat
import time
from contextlib import contextmanager
from pathlib import Path

from . import checkpoints, paths
from .checkpoints import BIG, DIFF_BYTES, DIFF_LINES, MIN_FREE, PACKAGES, is_cache
from .providers.folder_guard import UNSEEN

MAX_FILES = 20_000
MAX_BYTES = 500 * 1024 * 1024
DIFF_CHARS = 6000
STEPS = os.name == "posix"  # a folder can be held open, and its files reached from there
_FLAGS = getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
_JUNCTION = 0xA0000003  # Windows: a link to a folder that every account may make


class Refused(OSError):
    """This path is not one that a task may change."""


def _walk(folder: Path):
    """(path in the folder, kind, stat): "dir", "file", "package" (installed packages, not looked into) and "link"."""
    waiting = [""]
    while waiting:
        base = waiting.pop()
        with os.scandir(folder / base) as found:
            items = sorted(found, key=lambda e: e.name)
        for item in items:
            rel = f"{base}/{item.name}" if base else item.name
            try:
                linked = _linked(item.stat(follow_symlinks=False))
                if item.name.lower() in PACKAGES and not linked and item.is_dir(follow_symlinks=False):
                    yield rel, "package", None
                elif _hidden(item.name):
                    continue
                elif linked:
                    yield rel, "link", None
                elif item.is_dir(follow_symlinks=False):
                    if not is_cache(item.path):
                        yield rel, "dir", None
                        waiting.append(rel)
                else:
                    info = os.stat(item.path, follow_symlinks=False)
                    if stat.S_ISREG(info.st_mode):
                        yield rel, "file", info
            except FileNotFoundError:  # gone meanwhile
                continue


def _outside(home: Path) -> Path:
    home = Path(home).resolve()  # its name is not part of this one: command_guard.py would take the copies for the data folder
    return home.parent / f"chat-copies-{hashlib.sha256(str(home).encode('utf-8', 'surrogateescape')).hexdigest()[:12]}"


def outside(home: Path) -> Path | None:
    """The folder for the copies of chats, or None when there is none that only this user can use: the data folder may be in a place
    where others can write too."""
    place = _outside(home)
    try:
        place.mkdir(mode=0o700, exist_ok=True)
        info = os.lstat(place)
        if _linked(info) or not stat.S_ISDIR(info.st_mode) or STEPS and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            return None
    except OSError:
        return None
    return place


def fits(home: Path, folder: str) -> bool:
    """Is the folder small enough for copies? Else a task that changes files works in the folder itself, alone. home: where they go."""
    count = size = 0
    try:
        for _, kind, info in _walk(Path(folder)):
            count += 1
            size += info.st_size if kind == "file" and info.st_size <= BIG else 0
            if count > MAX_FILES or size > MAX_BYTES:
                return False
        return shutil.disk_usage(home).free > MIN_FREE + 8 * size  # two copies for each of the tasks that run at the same time
    except OSError:
        return False


def finish(home: Path) -> None:
    """When the app starts: ends what a killed process was putting in."""
    checkpoints.finish(home, _bring)


def sweep(home: Path, kept: set[Path] = frozenset()) -> None:
    """When the app starts: removes the copies that a killed process left, except `kept`."""
    place = _outside(home)
    checkpoints.drop_in(home, place)
    try:
        for root in place.iterdir() if place.is_dir() and not place.is_symlink() else ():
            if root not in kept and root.is_dir() and not root.is_symlink():
                shutil.rmtree(root, ignore_errors=True)
    except OSError as e:  # the app starts all the same
        print(f"[mehteran chat] {type(e).__name__}: {e}", flush=True)
    shutil.rmtree(Path(home) / "copies", ignore_errors=True)


class Copy:
    def __init__(self, home: Path, folder: str, name: str = "", place: Path | None = None) -> None:
        """name: that of an earlier copy (root.name), dropped by now, whose place this one takes: a tool that goes on with its session
        finds the files where it knows them. The copy is made in a new place and moved there when it is complete: a program that
        the earlier task left behind could put a link in the way. When the place is not free, the copy stays where it is. place: the folder
        for the copy (else the one in the data folder)."""
        self.folder = Path(folder).resolve()
        copies = place or Path(home).resolve() / "copies"
        copies.mkdir(mode=0o700, exist_ok=True)
        self.root = copies / secrets.token_hex(6)
        parts = "before", Path("work", Path(folder).name or "folder")
        self.base, self.work = (self.root / part for part in parts)
        self.made = 0
        try:
            self.root.mkdir(mode=0o700)
            self.base.mkdir()
            self.work.mkdir(parents=True)
            (self.work.parent / ".git").touch()  # no repository: a tool stops here, and does not take a folder above it for the project
            for rel, kind, info in _walk(self.folder):
                if kind == "dir":
                    (self.base / rel).mkdir()
                    (self.work / rel).mkdir()
                elif kind == "package":
                    try:
                        os.symlink(self.folder / rel, self.work / rel, target_is_directory=True)
                    except OSError:  # Windows: not every account may make links
                        pass
                elif kind == "file" and info.st_size <= BIG:
                    try:
                        data, mode = _read(self.folder, rel)
                    except OSError:  # it may not be read, or it is a link now
                        continue
                    if data is None:
                        continue
                    for place in (self.base / rel, self.work / rel):  # read once: the user may save the file meanwhile
                        place.write_bytes(data)
                        os.chmod(place, mode if STEPS else mode | stat.S_IWUSR)  # Windows does not delete a read-only file
                        os.utime(place, ns=(info.st_mtime_ns, info.st_mtime_ns))
            self.made = time.time_ns()
            if name:
                try:
                    os.rename(self.root, copies / name)
                except OSError:
                    return
                self.root = copies / name
                self.base, self.work = (self.root / part for part in parts)
        except BaseException:
            self.drop()
            raise

    @classmethod
    def again(cls, root: Path, folder: str) -> Copy:
        """The copy that a killed process left in `root`. Raises OSError when it is not there."""
        copy = cls.__new__(cls)
        copy.root, copy.folder, copy.base, copy.made = root, Path(folder).resolve(), root / "before", 0
        copy.work = root / "work" / (Path(folder).name or "folder")
        if not copy.base.is_dir() or not copy.work.is_dir():
            raise FileNotFoundError(str(root))
        return copy

    def drop(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)

    def _changed(self) -> list[str]:
        before = {rel: info for rel, kind, info in _walk(self.base) if kind == "file"}
        after = {rel: info for rel, kind, info in _walk(self.work) if kind == "file"}

        def same(rel: str) -> bool:
            a, b = before.get(rel), after.get(rel)
            if a is None or b is None or a.st_size != b.st_size or STEPS and (a.st_mode ^ b.st_mode) & 0o777:
                return False
            untouched = a.st_mtime_ns == b.st_mtime_ns and (not STEPS or b.st_ctime_ns <= self.made)  # a program can set the first time back
            return untouched or filecmp.cmp(self.base / rel, self.work / rel, shallow=False)
        return [rel for rel in sorted({*before, *after}) if not same(rel)]

    def planned(self):
        """What put_in() is going to write, for checkpoints.land(): (path, found, its mode, wanted, its mode)."""
        for rel in self._changed():
            try:
                (before, wanted, rights, mode), (now, own) = self._task(rel), _read(self.folder, rel)
            except OSError:
                continue
            mode = mode if rights or now is None else own
            if now == wanted and mode == own or now not in (before, wanted) and (wanted := _joined(before, now, wanted)) is None:
                continue
            yield rel, now, own, wanted, mode

    def _task(self, rel: str) -> tuple[bytes | None, bytes | None, bool, int]:
        """(the file as the copy got it, as the task left it, whether the task changed its rights, these)."""
        (before, was), (wanted, mode) = _read(self.base, rel), _read(self.work, rel)
        return before, wanted, STEPS and None not in (before, wanted) and was != mode, mode

    def unchanged(self) -> bool:
        return not self._changed()

    def whole(self) -> list[dict]:
        """Every change, as put_in() names those that it did not put in."""
        return [{"path": rel, "diff": self._diff(rel)} for rel in self._changed()]

    def save(self, rel: str, target: Path) -> int | None:
        """Keeps the task's file, of any size, as `target`. Returns its size, None when it is gone or is no file."""
        try:
            with _parent(self.work, rel) as (fd, name), os.fdopen(os.open(name, os.O_RDONLY | _FLAGS, dir_fd=fd), "rb") as file:
                if not stat.S_ISREG(os.fstat(file.fileno()).st_mode):
                    return None
                if not STEPS:
                    _check_file(file.fileno(), name)
                target.parent.mkdir(parents=True, exist_ok=True)
                with open(target, "wb") as out:
                    shutil.copyfileobj(file, out)
                return target.stat().st_size
        except FileNotFoundError:
            return None

    def put_in(self, note=lambda path, *wrote: None) -> list[dict]:
        """Brings the task's changes into the folder. Returns those that were not put in: [{path, diff}]. note: for the undo, that of
        checkpoints.land()."""
        left = []
        for rel in self._changed():
            try:
                done = any(self._one(rel, note) for _ in range(3))  # again when the file was saved in between
            except (OSError, ValueError):
                done = False
            if not done:
                note(rel)
                left.append({"path": rel, "diff": self._diff(rel)})
        return left

    def _one(self, rel: str, note=lambda path, *wrote: None) -> bool:
        before, wanted, rights, mode = self._task(rel)
        return _bring(self.folder, rel, before, wanted, mode, note, rights)

    def _diff(self, rel: str) -> str:
        """The task's change of one file, for the lead; "" when it is not text or cannot be read."""
        try:
            before, after = _lines(_read(self.base, rel)[0] or b""), _lines(_read(self.work, rel)[0] or b"")
        except OSError:
            return ""
        if before is None or after is None:
            return ""
        lines = difflib.unified_diff([x.rstrip("\r\n") for x in before], [x.rstrip("\r\n") for x in after], f"a/{rel}", f"b/{rel}", lineterm="")
        text = "\n".join(lines)
        return text if len(text) <= DIFF_CHARS else text[:DIFF_CHARS] + "\n[The rest was cut here.]"


def _bring(folder: Path, rel: str, before: bytes | None, wanted: bytes | None, mode: int, note, rights: bool = STEPS) -> bool:
    """One file of a task into the folder. False: it was not put in. rights: a file that is there gets `mode` too."""
    note(rel)  # an earlier try wrote nothing
    try:
        with _parent(folder, rel, target=True, make=before is None and wanted is not None) as (fd, name):
            now, own = _content(fd, name)
            mode = mode if rights or now is None else own
            if now == wanted and (now is None or mode == own):
                return True
            if now not in (before, wanted):
                wanted = _joined(before, now, wanted)
                if wanted is None:
                    return False
            note(rel, now, own, wanted, mode)
            if wanted is None:
                if _content(fd, name)[0] != now:
                    return False
                os.unlink(name, dir_fd=fd)
                return True
            return _put(fd, name, wanted, mode, now)
    except FileNotFoundError:  # its folder is gone
        return wanted is None


def _linked(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or getattr(info, "st_reparse_tag", 0) == _JUNCTION


def _hidden(name: str) -> bool:
    """A name that the undo does not look into. Without case, and without the dots and spaces that Windows drops at the end."""
    return name.rstrip(". ").lower() in UNSEEN


def _hold(folder: str) -> int:
    """Windows: a handle that keeps the folder from being renamed or deleted, so that no link can take its place."""
    import _winapi
    list_directory, share_read_write, open_existing, backup_semantics, open_reparse_point = 1, 3, 3, 0x02000000, 0x00200000
    handle = _winapi.CreateFile(folder, list_directory, share_read_write, 0, open_existing, backup_semantics | open_reparse_point, 0)
    try:
        _check_place(handle, folder)
    except BaseException:
        _release(handle)
        raise
    return handle


def _release(handle: int) -> None:
    import _winapi
    _winapi.CloseHandle(handle)


def _check_place(handle: int, path: str) -> None:
    """Windows: refuses an open file or folder that is not where its path says, because a folder on the way was a link."""
    import ctypes
    from ctypes import wintypes
    find = ctypes.WinDLL("kernel32").GetFinalPathNameByHandleW
    find.argtypes, find.restype = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD], wintypes.DWORD
    text = ctypes.create_unicode_buffer(32768)
    size, real = find(handle, text, len(text), 0), text.value
    real = "\\\\" + real[8:] if real.startswith("\\\\?\\UNC\\") else real.removeprefix("\\\\?\\")
    if not 0 < size < len(text) or os.path.normcase(real) != os.path.normcase(path):
        raise Refused(path)


def _check_file(file: int, path: str) -> None:
    import msvcrt
    _check_place(msvcrt.get_osfhandle(file), path)


def _check_name(fd: int | None, at: str, name: str) -> None:
    """Refuses .git and the like, and a name that means a file with another name (.GIT on macOS, GIT~1 on Windows)."""
    if _hidden(name):
        raise Refused(name)
    if _there(fd, name if fd is not None else os.path.join(at, name)) and name not in os.listdir(at if fd is None else fd):
        raise Refused(name)


def _there(fd: int | None, name: str) -> bool:
    try:
        os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return False
    return True


@contextmanager
def _parent(root: Path, rel: str, target: bool = False, make: bool = False):
    """(dir_fd, name) for the file rel. Each folder on the way is opened from the one before it and must not be a link, so that
    nobody can lead the way out of root between the check and the use. Windows has no dir_fd: name is the whole path, the folders
    are held (_hold), and for a target an open file is kept in the last one: an empty folder can become a junction while it is
    held, one with a file in it cannot. root is a resolved path. target: the names are checked too (_check_name), and a folder that is a cache is refused, because
    the undo does not look into it. make: missing folders are made."""
    *parts, last = rel.split("/")
    fd, at, held, anchor = None, str(root), [], None
    try:
        if STEPS:
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        else:
            held.append(_hold(at))
        for part in parts:
            if target:
                _check_name(fd, at, part)
            here = part if STEPS else os.path.join(at, part)
            if make:
                try:
                    os.mkdir(here, dir_fd=fd)
                except FileExistsError:
                    pass
            if STEPS:
                inner = os.open(here, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = inner
            else:
                held.append(_hold(here))
                info = os.lstat(here)
                if _linked(info) or not stat.S_ISDIR(info.st_mode):
                    raise Refused(rel)
            at = os.path.join(at, part)
            if target and _there(fd, "CACHEDIR.TAG" if STEPS else os.path.join(at, "CACHEDIR.TAG")):
                raise Refused(rel)
        if target:
            _check_name(fd, at, last)
            if not STEPS:
                keep = os.path.join(at, f".{secrets.token_hex(6)}.tmp")
                anchor = os.open(keep, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _FLAGS, 0o600)
                _check_file(anchor, keep)
        yield fd, last if STEPS else os.path.join(at, last)
    finally:
        if fd is not None:
            os.close(fd)
        if anchor is not None:
            os.close(anchor)
            os.unlink(keep)
        for handle in held:
            _release(handle)


def _content(fd: int | None, name: str) -> tuple[bytes | None, int]:
    """The bytes and the mode of a file, or None when there is none. A link, a folder, a pipe and a file over BIG are refused."""
    try:
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if _linked(info) or not stat.S_ISREG(info.st_mode):
            raise Refused(name)
        with os.fdopen(os.open(name, os.O_RDONLY | _FLAGS, dir_fd=fd), "rb") as file:
            info = os.fstat(file.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > BIG:
                raise Refused(name)
            if not STEPS:
                _check_file(file.fileno(), name)
            return file.read(), info.st_mode & 0o777
    except FileNotFoundError:
        return None, 0


def _read(root: Path, rel: str) -> tuple[bytes | None, int]:
    try:
        with _parent(root, rel) as (fd, name):
            return _content(fd, name)
    except FileNotFoundError:
        return None, 0


def _put(fd: int | None, name: str, data: bytes, mode: int, now: bytes | None) -> bool:
    """Writes the file in one step. False when it is no longer `now`."""
    tmp = os.path.join(os.path.dirname(name), f".{secrets.token_hex(6)}.tmp")
    try:
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _FLAGS, 0o600, dir_fd=fd), "wb") as file:
            file.write(data)
            if STEPS:
                os.fchmod(file.fileno(), mode)
        if _content(fd, name)[0] != now:
            return False
        if STEPS:
            os.replace(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
        else:
            paths.replace(Path(tmp), Path(name))
        return True
    finally:
        try:
            os.unlink(tmp, dir_fd=fd)
        except FileNotFoundError:
            pass


def _lines(data: bytes) -> list[str] | None:
    """The lines with their ends, or None for a file that is not text, or too long to be compared."""
    if len(data) > DIFF_BYTES or b"\0" in data:
        return None
    try:
        lines = data.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        return None
    lines = [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
    return lines if len(lines) <= DIFF_LINES else None


def _joined(before: bytes | None, now: bytes | None, wanted: bytes | None) -> bytes | None:
    """Both changes of a file together, or None when they touch each other."""
    if before is None or now is None or wanted is None:
        return None
    base, ours, theirs = _lines(before), _lines(now), _lines(wanted)
    if base is None or ours is None or theirs is None:
        return None

    def edits(lines: list[str]) -> list[tuple[int, int, list[str]]]:
        return [(a, b, lines[c:d]) for tag, a, b, c, d in difflib.SequenceMatcher(None, base, lines, autojunk=False).get_opcodes() if tag != "equal"]
    mine, others = edits(ours), edits(theirs)
    if any(a[0] <= b[1] and b[0] <= a[1] and a != b for a in mine for b in others):  # also side by side: the lines may belong together
        return None
    out, at = [], 0
    for start, end, lines in sorted(mine + [e for e in others if e not in mine], key=lambda e: e[:2]):
        out += base[at:start] + lines
        at = end
    return "".join(out + base[at:]).encode("utf-8")
