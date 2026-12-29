"""Python code of a workflow step (code.python), in a sandbox: local tool "python".

The code may come from a template of somebody else or from a model, so it gets nothing of this computer:
- Python runs as WebAssembly (Pyodide) in one Deno process per call (pycode_run.mjs). Pyodide alone is no border: Python code can call
  JavaScript there. The border is Deno: the process has no right to the network, to programs, to the environment or to writing, and it gives
  back its right to read files before the code starts. Do not add a right here without reading that file.
- The code sees copies of the files that it is given. What it prints and the files that it makes come back as lines on the output, and are data.
- Packages: only finished wheels, with the SHA-256 sum of Pyodide's own list or of PyPI. No setup.py runs, here or anywhere. prepare() downloads
  them after the user agreed (needs.py); run() downloads nothing. A list of packages is resolved once and kept ("sets"), so that a workflow
  keeps its versions.

Everything is in <code folder>/.runtime/python: deno/, pyodide/, wheels/, sets/.
"""

from __future__ import annotations

import ast
import base64
import binascii
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Callable

from . import paths
from .i18n import t
from .localtools import ToolError, dir_size, disk_free, download_verified, exe, install_archive, platform_key

DENO = "2.9.10"
DENO_RELEASE = f"https://github.com/denoland/deno/releases/download/v{DENO}/"
DENO_FILES = {  # with the sums that the release publishes
    ("darwin", "arm64"): ("deno-aarch64-apple-darwin.zip", "ca251cc3a3e5372d6e3e45fe897f618b85b810996d23397d5c07c2581e7d0b85"),
    ("darwin", "x64"): ("deno-x86_64-apple-darwin.zip", "23cf3f22b41bed39eb3b417f75420125241a6813f82d2e13c582b3d7da54f26c"),
    ("linux", "arm64"): ("deno-aarch64-unknown-linux-gnu.zip", "1bd35139f9c0834e9b79d251584109cbe645954262f6378de313dae527d98e2c"),
    ("linux", "x64"): ("deno-x86_64-unknown-linux-gnu.zip", "8ce63c0f2940d01c56d01c24669876398f2308ace98791f0648e882e09cb2b63"),
    ("windows", "arm64"): ("deno-aarch64-pc-windows-msvc.zip", "e596785f62cff5b634258f31b09bb13dc4ed5d545e8a6daad387d48821ca009f"),
    ("windows", "x64"): ("deno-x86_64-pc-windows-msvc.zip", "a450f28de01bcad49005eb4a1963883e871c19a0a1f642292882e5d079f3482d"),
}
PYODIDE = "314.0.8"  # Python 3.14
PYODIDE_URL = f"https://github.com/pyodide/pyodide/releases/download/{PYODIDE}/pyodide-core-{PYODIDE}.tar.bz2"
PYODIDE_SUM = "ff3e5f9d9bc8e98ff30b99515535fc24d375994f47a978c61975d653e162ca37"
WHEELS_URL = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE}/full/"  # the packages of its list
PYPI_FILES = "https://files.pythonhosted.org/"
DOWNLOAD_SIZE = 52_000_000

MAX_PACKAGES = 30
REQUIREMENT = re.compile(r"([A-Za-z0-9](?:[A-Za-z0-9._-]{0,98}[A-Za-z0-9])?)(?:\[[A-Za-z0-9._, -]{1,100}\])?\s*"
                         r"(?:(?:==|~=|!=|>=|<=|<|>)\s*[A-Za-z0-9.*+!_-]{1,40}(?:\s*,\s*(?=[=~!<>])|\s*\Z)){0,5}\Z")
IN_BYTES = 200 * 1024 * 1024    # the files that the code gets
OUT_BYTES = 60 * 1024 * 1024    # the files that it gives back
MAX_FILES = 20
TEXT_CHARS = 2_000_000          # what it prints
RESOLVE_SECONDS = 240
_installing = threading.Lock()


class CodeError(ToolError):
    """The code itself failed; the message is Python's."""


def _base() -> Path:
    return paths.runtime() / "python"


def _deno() -> Path:
    return _base() / f"deno-{DENO}" / exe("deno")


def _pyodide() -> Path:
    return _base() / f"pyodide-{PYODIDE}"


def ready() -> bool:
    return _deno().is_file() and (_pyodide() / "pyodide.mjs").is_file()


def status() -> dict:
    base = _base()
    return {"id": "python", "name": "Python (Pyodide, Deno)", "installed": ready(), "source": "mehteran" if ready() else None,
            "version": PYODIDE if ready() else None, "pinned_version": PYODIDE, "path": str(_deno()) if ready() else None,
            "size": dir_size(base), "download_size": DOWNLOAD_SIZE, "install_dir": str(base), "disk_free": disk_free(paths.runtime())}


# --- packages --------------------------------------------------------------------------------------------------------

def _plain(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def packages(text: str) -> list[str]:
    """The packages of a step, one per line ("pandas", "openpyxl>=3.1"), sorted. ToolError names a line that is none: no address, no option."""
    out = set()
    for line in (text or "").splitlines():
        line = line.partition("#")[0].strip()
        if line:
            found = REQUIREMENT.match(line)
            if not found:
                raise ToolError(t("python_package_bad", name=line[:80]))
            out.add(_plain(found[1]) + re.sub(r"\s", "", line[len(found[1]):]))
    if len(out) > MAX_PACKAGES:
        raise ToolError(t("python_packages_many", most=MAX_PACKAGES))
    return sorted(out)


def _set_file(wanted: list[str]) -> Path:
    return _base() / "sets" / f"{hashlib.sha256(json.dumps([PYODIDE, wanted]).encode()).hexdigest()[:32]}.json"


def _set(wanted: list[str]) -> dict | None:
    """The kept answer for these packages: {"info", "packages": {name: {"file_name", "sha256", "depends", …}}} as Pyodide reads it; None when it was
    never resolved or a file is missing."""
    try:
        found = json.loads(_set_file(wanted).read_text(encoding="utf-8"))
        return found if all((_base() / "wheels" / one["file_name"]).is_file() for one in found["packages"].values()) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def prepared(wanted: list[str]) -> bool:
    return ready() and (not wanted or _set(wanted) is not None)


def _core() -> dict:
    return json.loads((_pyodide() / "pyodide-lock.json").read_text(encoding="utf-8"))


def _with_needs(known: dict, names: list[str]) -> dict:
    out, todo = {}, list(names)
    while todo:
        name = todo.pop()
        if name not in out and name in known:
            out[name] = known[name]
            todo += known[name].get("depends") or []
    return out


def _keep(wanted: list[str], info: dict, found: dict) -> None:
    target = _set_file(wanted)
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(f".{secrets.token_hex(4)}.part")
    part.write_text(json.dumps({"info": info, "packages": found}), encoding="utf-8")
    paths.replace(part, target)


def at_hand(wanted: list[str]) -> bool:
    """Can run() have these packages without a download? Also when they are there for another list: then this one is kept as a set of its own."""
    if prepared(wanted):
        return True
    names = [_plain(REQUIREMENT.match(one)[1]) for one in wanted]
    if not ready() or names != wanted:  # a version: only the list that was asked for
        return False
    for file in [_pyodide() / "pyodide-lock.json", *sorted((_base() / "sets").glob("*.json"))]:
        try:
            known = json.loads(file.read_text(encoding="utf-8"))
            found = _with_needs(known["packages"], names)
            if set(names) <= set(found) and all((_base() / "wheels" / one["file_name"]).is_file() for one in found.values()):
                _keep(wanted, known["info"], found)
                return True
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
    return False


def imported(code: str) -> list[str]:
    """The packages that the code imports, as far as Pyodide's list or a kept set names them."""
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, RecursionError):
        return []  # the run says what is wrong
    names = {alias.name.partition(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {(node.module or "").partition(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and not node.level}
    out = set()
    for file in [_pyodide() / "pyodide-lock.json", *sorted((_base() / "sets").glob("*.json"))]:
        try:
            for name, one in json.loads(file.read_text(encoding="utf-8"))["packages"].items():
                if found := names & set(one.get("imports") or []):
                    out.add(_plain(name))
                    names -= found
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
    return sorted(out)


def _resolve(wanted: list[str], core: dict) -> tuple[dict, dict]:
    """(the packages with all that they need, {name: address}). Pyodide's own packages need no question to PyPI."""
    if all(name in core["packages"] for name in wanted):
        found = _with_needs(core["packages"], wanted)
    else:
        lines = _call({"resolve": wanted}, RESOLVE_SECONDS, None)[0]
        answer = next((line["set"] for line in lines if isinstance(line.get("set"), dict)), None)
        if answer is None:
            raise ToolError(t("python_package_failed", why=_last("".join(line["error"] for line in lines if isinstance(line.get("error"), str)))))
        found = _with_needs(answer["packages"], [_plain(name) for name in answer["names"]] + [_plain(REQUIREMENT.match(one)[1]) for one in wanted])
    out, addresses = {}, {}
    for name, one in found.items():
        own = core["packages"].get(name)
        if own and own["sha256"] == one["sha256"]:
            out[name], addresses[name] = own, WHEELS_URL + own["file_name"]
            continue
        address, file = str(one["file_name"]), str(one["file_name"]).rpartition("/")[2]
        if not address.startswith(PYPI_FILES) or not re.fullmatch(r"[A-Za-z0-9][\w.+!-]{0,200}\.whl", file) or not re.fullmatch(r"[0-9a-f]{64}", str(one["sha256"])):
            raise ToolError(t("python_package_failed", why=name))
        out[name], addresses[name] = {**one, "file_name": file}, address
    return out, addresses


def prepare(wanted: list[str]) -> None:
    """Downloads the packages with all that they need, once for all workflows."""
    with _installing:
        if not wanted or _set(wanted) is not None:
            return
        print(t("python_resolving", names=", ".join(wanted)), flush=True)
        core = _core()
        found, addresses = _resolve(wanted, core)
        wheels = _base() / "wheels"
        wheels.mkdir(parents=True, exist_ok=True)
        for name, one in found.items():
            if not (wheels / one["file_name"]).is_file():
                print(t("tool_downloading", name=name, version=one["version"], file=one["file_name"]), flush=True)
                with tempfile.TemporaryDirectory(dir=wheels) as tmp:
                    download_verified(addresses[name], Path(tmp) / one["file_name"], one["sha256"])
                    os.replace(Path(tmp) / one["file_name"], wheels / one["file_name"])
        _keep(wanted, core["info"], found)


def install(wanted: list[str] | None = None) -> None:
    """The sandbox, when it is missing, and these packages."""
    wanted = packages("\n".join(wanted or []))
    with _installing:
        if not _deno().is_file():
            name, checksum = DENO_FILES.get(platform_key(), ("", ""))
            if not name:
                raise ToolError(t("tool_install_failed", name="Deno"))
            print(t("tool_downloading", name="Deno", version=DENO, file=name), flush=True)
            install_archive(DENO_RELEASE + name, checksum, _deno().parent)
            _deno().chmod(0o755)
        if not (_pyodide() / "pyodide.mjs").is_file():
            print(t("tool_downloading", name="Pyodide", version=PYODIDE, file=PYODIDE_URL.rpartition("/")[2]), flush=True)
            install_archive(PYODIDE_URL, PYODIDE_SUM, _pyodide())
            one = _core()["packages"]["micropip"]  # it asks PyPI for the packages that Pyodide does not have
            download_verified(WHEELS_URL + one["file_name"], _pyodide() / one["file_name"], one["sha256"])
        if not ready():
            raise ToolError(t("tool_install_failed", name="Python"))
        for old in [*_base().glob("deno-*"), *_base().glob("pyodide-*")]:
            if old not in (_deno().parent, _pyodide()):
                shutil.rmtree(old, ignore_errors=True)
    prepare(wanted)
    print(t("tool_installed", name="Python", version=PYODIDE, path=_base()), flush=True)


# --- running ---------------------------------------------------------------------------------------------------------

def _last(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return next((line for line in reversed(lines) if re.match(r"\w*(?:Error|Exception)\b", line)), lines[-1] if lines else "")[:400]


def _call(job: dict, seconds: float, abort: threading.Event | None, files: list[tuple[str, Path]] = (), say: Callable[[str], None] | None = None) -> tuple[list[dict], str]:
    """One process with this job: (its lines, the end of its errors). It is stopped at the end of the time or when it writes too much."""
    from .common import system
    resolving = "resolve" in job
    with tempfile.TemporaryDirectory(prefix="mehteran-python-", ignore_cleanup_errors=True) as tmp:
        place = Path(tmp).resolve()
        (place / "in").mkdir()
        for name, path in files:
            shutil.copyfile(path, place / "in" / name)
        wheels = _base() / "wheels"
        wheels.mkdir(parents=True, exist_ok=True)
        (place / "job.json").write_text(json.dumps({**job, "names": [name for name, _ in files], "pyodide": str(_pyodide().resolve()) + os.sep,
                                                    "module": (_pyodide().resolve() / "pyodide.mjs").as_uri(), "wheels": str(wheels.resolve()) + os.sep}), encoding="utf-8")
        reads = [str(folder) for folder in (place / "in", place / "job.json", _pyodide().resolve(), wheels.resolve())]
        if odd := next((one for one in reads if "," in one), ""):  # Deno would read it as two folders, and open the wrong one
            raise ToolError(t("python_stopped", why=f'"," {odd}'))
        argv = [str(_deno()), "run", "--quiet", "--no-prompt", "--no-remote", "--no-npm", "--no-config", "--no-lock", "--no-code-cache", "--deny-import",
                f"--allow-read={','.join(reads)}", "--allow-net=pypi.org,files.pythonhosted.org" if resolving else "--deny-net",
                str(Path(__file__).resolve().with_name("pycode_run.mjs")), str(place / "job.json")]
        env = {"DENO_DIR": str(place / "deno"), "HOME": tmp, "USERPROFILE": tmp, "TMPDIR": tmp, "TEMP": tmp, "TMP": tmp, "NO_COLOR": "1", "DENO_NO_UPDATE_CHECK": "1",
               **({"SYSTEMROOT": os.environ["SYSTEMROOT"]} if sys.platform == "win32" and "SYSTEMROOT" in os.environ else {})}
        if sys.platform != "win32":  # code without an end does not go on when Mehteran is killed
            argv = ["/bin/sh", "-c", 'ulimit -t "$0"; exec "$@"', str(int(8 * seconds) + 60), *argv]
        # In the group of its parent, so that it ends with it.
        proc = subprocess.Popen(argv, cwd=place, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **system.hidden_window())
        lines, errors, size, over = [], [b""], [0], threading.Event()

        def read() -> None:
            while one := proc.stdout.readline(2 * OUT_BYTES):
                size[0] += len(one)
                if size[0] > 2 * OUT_BYTES + 8 * TEXT_CHARS:
                    over.set()
                    return
                try:
                    line = json.loads(one)
                except ValueError:
                    continue
                if isinstance(line, dict):
                    lines.append(line)
                    if say and isinstance(line.get("text"), str):
                        say(line["text"])

        def complain() -> None:
            while chunk := proc.stderr.read1(1 << 16):
                errors[0] = (errors[0] + chunk)[-4000:]
        readers = [threading.Thread(target=one, daemon=True) for one in (read, complain)]
        for reader in readers:
            reader.start()
        end = time.monotonic() + seconds
        try:
            while proc.poll() is None:
                if abort is not None and abort.is_set():
                    raise InterruptedError()
                if over.is_set():
                    raise ToolError(t("python_too_much"))
                if time.monotonic() > end:
                    raise ToolError(t("tool_timeout", name="Python", seconds=int(seconds)))
                time.sleep(0.05)
            for reader in readers:
                reader.join(20)
            if over.is_set():
                raise ToolError(t("python_too_much"))
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(10)
            for reader in readers:
                reader.join(5)
            proc.stdout.close()
            proc.stderr.close()
        return lines, errors[0].decode("utf-8", "replace")


def _own_part(problem: str) -> str:
    """A traceback without the frames of Pyodide that stand above the code."""
    first = problem.find('  File "code.py"')
    return "Traceback (most recent call last):\n" + problem[first:] if first > 0 else problem


def file_name(name: str) -> str:
    """The name of a file that the code gets or gives, without a path and safe on every system."""
    name = re.sub(r"[\x00-\x1f/\\:*?\"<>|]", "_", name).strip(" .")[-120:].strip(" .")
    return f"_{name}" if re.match(r"(?:con|prn|aux|nul|com\d|lpt\d)(?:\.|\Z)", name, re.I) else name or "file"


def run(code: str, data: dict, files: list[tuple[str, Path]], wanted: list[str], seconds: float, abort: threading.Event | None = None,
        say: Callable[[str], None] | None = None) -> tuple[str, dict[str, bytes]]:
    """(what the code printed, {name: content} of the files that it made). data: names that the code finds, with JSON values. files: [(name, path)],
    copies of which stand in its folder. CodeError: its own error."""
    if not ready():
        raise ToolError(t("python_missing"))
    chosen = _set(wanted) if wanted else {"packages": {}}
    if chosen is None:
        raise ToolError(t("python_packages_missing", names=", ".join(wanted)))
    if sum(path.stat().st_size for _, path in files) > IN_BYTES:
        raise ToolError(t("python_files_big", most=IN_BYTES // 1024 ** 2))
    lines, errors = _call({"code": code, "data": data, "set": chosen if wanted else None, "packages": sorted(chosen["packages"])}, seconds, abort, files, say)
    text = "".join(line["text"] for line in lines if isinstance(line.get("text"), str))
    problem = next((line["error"] for line in lines if isinstance(line.get("error"), str)), "")
    if problem:
        raise CodeError(_own_part(problem)[-4000:])
    if not any(line.get("done") is True for line in lines):
        raise ToolError(t("python_stopped", why=_last(errors) or "?"))
    if len(text) > TEXT_CHARS:
        raise ToolError(t("python_too_much"))
    made: dict[str, bytes] = {}
    for line in lines:
        if isinstance(line.get("file"), str) and isinstance(line.get("content"), str):
            try:
                content = base64.b64decode(line["content"], validate=True)
            except (binascii.Error, ValueError):
                continue
            made[file_name(line["file"])] = content
    if len(made) > MAX_FILES or sum(map(len, made.values())) > OUT_BYTES:
        raise ToolError(t("python_too_much"))
    return text, made
