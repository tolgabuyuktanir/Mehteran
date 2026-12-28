"""A copy of a chat's folder for a task that changes files (asks.py), so that several models can write at the same time.

make() copies the files twice into <data>/copies/<token>/: the task works in one, the other stays as it was. put_in() compares
them and brings the task's changes into the folder, file by file:
- The folder has the file as the copy got it: the task's file takes its place.
- Both changed it: the changes are joined line by line when they are in different places of the file.
- The same lines, a file that is not text, or one that a side deleted: nothing is put in. The file is named, with the task's change
  as a diff, and the lead decides.

Not copied: what the undo does not look into (checkpoints.SKIP, caches), files over BIG, and links, except that installed packages are
linked, so that a program of the task can read them. A link that the task makes is not put in, and nothing is read through it. The copies hold the user's files:
only the user may read them, and drop() removes them when the task ends (sweep() after a crash).
"""

from __future__ import annotations

import difflib
import filecmp
import os
import secrets
import shutil
import stat
from pathlib import Path

from . import paths
from .checkpoints import BIG, DIFF_BYTES, DIFF_LINES, MIN_FREE, PACKAGES, SKIP, is_cache

MAX_FILES = 20_000
MAX_BYTES = 500 * 1024 * 1024
DIFF_CHARS = 6000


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
                if item.name in PACKAGES and item.is_dir(follow_symlinks=False):
                    yield rel, "package", None
                elif item.name in SKIP:
                    continue
                elif item.is_symlink():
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


def fits(home: Path, folder: str) -> bool:
    """Is the folder small enough for copies? Else a task that changes files works in the folder itself, alone."""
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


def sweep(home: Path) -> None:
    shutil.rmtree(Path(home) / "copies", ignore_errors=True)


class Copy:
    def __init__(self, home: Path, folder: str) -> None:
        self.folder = Path(folder)
        copies = Path(home).resolve() / "copies"
        copies.mkdir(mode=0o700, exist_ok=True)
        self.root = copies / secrets.token_hex(6)
        self.base, self.work = self.root / "before", self.root / "work" / (self.folder.name or "folder")
        try:
            self.root.mkdir(mode=0o700)
            self.base.mkdir()
            self.work.mkdir(parents=True)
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
                        shutil.copy2(self.folder / rel, self.base / rel)
                    except (FileNotFoundError, PermissionError):
                        (self.base / rel).unlink(missing_ok=True)
                        continue
                    shutil.copy2(self.base / rel, self.work / rel)  # from the first copy: the user may save the file meanwhile
        except BaseException:
            self.drop()
            raise

    def drop(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)

    def _changed(self) -> list[str]:
        before = {rel: info for rel, kind, info in _walk(self.base) if kind == "file"}
        after = {rel: info for rel, kind, info in _walk(self.work) if kind == "file"}

        def same(rel: str) -> bool:
            a, b = before.get(rel), after.get(rel)
            return a is not None and b is not None and a.st_size == b.st_size and \
                (a.st_mtime_ns == b.st_mtime_ns or filecmp.cmp(self.base / rel, self.work / rel, shallow=False))
        return [rel for rel in sorted({*before, *after}) if not same(rel)]

    def put_in(self) -> list[dict]:
        """Brings the task's changes into the folder. Returns those that were not put in: [{path, diff}]."""
        left = []
        for rel in self._changed():
            try:
                done = any(self._one(rel) for _ in range(3))  # again when the file was saved in between
            except (OSError, ValueError):
                done = False
            if not done:
                left.append({"path": rel, "diff": self._diff(rel)})
        return left

    def _one(self, rel: str) -> bool:
        """One file. False: it was not put in."""
        if not (_plain(self.folder, rel) and _plain(self.work, rel)):
            return False
        target, work = self.folder / rel, self.work / rel
        before, now, wanted = _read(self.base / rel), _read(target), _read(work)
        if wanted is not None and len(wanted) > BIG:
            return False
        if now == wanted:
            return True
        if now != before:
            wanted = _joined(before, now, wanted)
            if wanted is None:
                return False
        if wanted is None:
            if _read(target) != now:
                return False
            target.unlink()
            return True
        target.parent.mkdir(parents=True, exist_ok=True)
        mode = stat.S_IMODE((target if now is not None else work).stat().st_mode)
        tmp = target.with_name(f".{secrets.token_hex(6)}.tmp")
        try:
            tmp.write_bytes(wanted)
            os.chmod(tmp, mode)
            if _read(target) != now:
                return False
            paths.replace(tmp, target)
        finally:
            tmp.unlink(missing_ok=True)
        return True

    def _diff(self, rel: str) -> str:
        """The task's change of one file, for the lead; "" when it is not text or cannot be read."""
        if not _plain(self.work, rel):
            return ""
        try:
            before, after = _lines(_read(self.base / rel) or b""), _lines(_read(self.work / rel) or b"")
        except OSError:
            return ""
        if before is None or after is None:
            return ""
        lines = difflib.unified_diff([x.rstrip("\r\n") for x in before], [x.rstrip("\r\n") for x in after], f"a/{rel}", f"b/{rel}", lineterm="")
        text = "\n".join(lines)
        return text if len(text) <= DIFF_CHARS else text[:DIFF_CHARS] + "\n[The rest was cut here.]"


def _plain(root: Path, rel: str) -> bool:
    """Is it a file or nothing, with no link on the way? A link would lead out of the folder, and a pipe would never end."""
    at = root
    for part in rel.split("/"):
        at = at / part
        if at.is_symlink():
            return False
    return at.is_file() or not at.exists()


def _read(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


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
