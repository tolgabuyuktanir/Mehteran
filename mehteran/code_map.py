"""The map of a project's code, for a model that answers in one of its chats: who calls a function, what a change touches, how one
part reaches another. One tool of the MCP server "mehteran", code_map, which only reads.

The map is made by graphify (PyPI graphifyy, Apache 2.0) on this computer: it reads the code with tree-sitter, without a model
and without the network. It is one of the local tools: installed only when the user asks (the Setup tab, `mehter install-local
code-map`), at the versions and SHA-256 sums of code_map_lock.txt, into <code folder>/.runtime/code-map, an environment of its own.

- <data>/databases/code/<project id>/ holds the map of a project; nothing is written into the project's folder. It is made at
  the first question and brought up to date before each later one, which takes a moment. It is deleted with the project and when
  the user switches it off (forget()).
- graphify has many commands and an MCP server with 13 tools. A model gets one tool with a few questions, whose answers are
  short lines with file and line: a small model finds its way too.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from . import doc_search, nodes, paths, projects
from .common import system
from .i18n import t
from .localtools import ToolError, dir_size, disk_free, run

NAME, VERSION = "graphify", "0.9.137"
LOCK = Path(__file__).with_name("code_map_lock.txt")
DOWNLOAD_SIZE = 45_000_000  # the packages, about
OLDEST = (3, 11, 5)  # the Python that graphify needs
INSTALL_SECONDS, MAKE_SECONDS, ASK_SECONDS = 900, 900, 30
WAIT_SECONDS = 35  # that a question waits for the map (Codex ends a call after 60 seconds)
ANSWER_CHARS = 10_000
TOOL = "code_map"
CODE = {".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".java", ".kt", ".kts", ".scala", ".groovy", ".go", ".rs", ".c", ".h", ".cc", ".cpp",
        ".hpp", ".cs", ".rb", ".php", ".swift", ".m", ".mm", ".lua", ".jl", ".ex", ".exs", ".zig", ".ps1", ".sh", ".vue", ".svelte", ".f90", ".v", ".sv"}
# What the model asks: (graphify's command, what "name" is, how the model is told).
ASKS = {
    "overview": ("", "", "the central parts of the code and its import cycles"),
    "where": ("def", "name", "where a function or class is"),
    "callers": ("callers", "name", "who calls it, also the tests"),
    "calls": ("callees", "name", "what it calls"),
    "affected": ("affected", "name", "what a change of it may touch, also over other functions"),
    "path": ("chain", "name", 'the calls from "name" to "to"'),
    "file": ("outline", "file", "the functions and classes of a file"),
    "importers": ("importers", "file", "which files import a file"),
    "about": ("query", "question", "the parts of the code that fit a question in words"),
}
SYSTEM = (f'The project has code, and Mehteran keeps a map of it. The tool {TOOL} {{"ask": "callers", "name": "a function"}} answers in one '
          "step what a text search only guesses: who calls something, what a change touches, how one part reaches another. Ask it before you "
          "change a function that others may use, and when the user asks how the code hangs together. Then open the lines that it names.")
TOOLS = [{
    "name": TOOL, "description": "The map of the code in this project's folder: who calls a function, what a change touches, how one part reaches another. "
                                 "It answers with files and lines.",
    "inputSchema": {"type": "object", "required": ["ask"], "properties": {
        "ask": {"type": "string", "enum": list(ASKS), "description": "; ".join(f"{key}: {about}" for key, (_, _, about) in ASKS.items())},
        "name": {"type": "string", "description": "A function or class (Class.method and file.py:name work too). For file and importers: a path. For about: a question."},
        "to": {"type": "string", "description": "Only for path: the function at the end."}}},
    "annotations": {"readOnlyHint": True}}]


# --- the local tool ------------------------------------------------------------------------------------------------------

def prefix() -> Path:
    return paths.runtime() / "code-map"


def program() -> Path:
    return prefix() / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def installed_version() -> str | None:
    try:
        return (prefix() / "version").read_text(encoding="utf-8").strip() if program().is_file() else None
    except OSError:
        return None


def ready() -> bool:
    return installed_version() == VERSION


def status() -> dict:
    version = installed_version()
    return {"id": "code-map", "name": NAME, "installed": version == VERSION, "source": "mehteran" if version else None, "version": version,
            "pinned_version": VERSION, "path": str(program()) if version else None, "size": dir_size(prefix()), "download_size": DOWNLOAD_SIZE,
            "install_dir": str(prefix()), "disk_free": disk_free(prefix())}


def install() -> None:
    if sys.version_info < OLDEST:
        raise ToolError(t("code_map_python", version=".".join(map(str, OLDEST))))
    target = prefix()
    if target.exists():
        shutil.rmtree(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    print(t("tool_downloading", name=NAME, version=VERSION, file="pypi.org"), flush=True)
    code, errors = run([sys.executable, "-I", "-m", "venv", str(target)], None, INSTALL_SECONDS)
    if code == 0:
        # Only finished packages (--only-binary): no code of a package runs while it is installed.
        code, errors = run([str(program()), "-I", "-m", "pip", "install", "--require-hashes", "--no-deps", "--only-binary=:all:", "--disable-pip-version-check",
                            "--no-input", "-r", str(LOCK)], None, INSTALL_SECONDS)
    if code != 0:
        shutil.rmtree(target, ignore_errors=True)
        raise ToolError(t("tool_install_failed", name=NAME) + (f"\n{errors.strip()}" if errors.strip() else ""))
    (target / "version").write_text(VERSION, encoding="utf-8")
    print(t("tool_installed", name=NAME, version=VERSION, path=target), flush=True)


# --- the map of a project ------------------------------------------------------------------------------------------------

def mapped(project: dict | None) -> bool:
    return bool(project) and project.get("code_map") is not False


def offered(project: dict | None) -> bool:
    """Does a chat of this project get the tool: it is installed and on, and there is code."""
    return mapped(project) and ready() and next(doc_search.files(project["folder"], CODE), None) is not None


def _folder(home: Path, project: str) -> Path:
    return Path(home) / "databases" / "code" / project


def forget(home: Path, project: str) -> None:
    shutil.rmtree(_folder(home, project), ignore_errors=True)


def _env(folder: Path) -> dict:
    """No key or token for it, no log of the questions, no page with a drawing; and git runs nothing that the project's own settings name."""
    env = {key: value for key, value in os.environ.items() if not re.search(r"KEY|TOKEN|SECRET|PASSWORD|^GRAPHIFY_|^GIT_", key.upper())}
    return {**env, "GRAPHIFY_OUT": str(folder), "GRAPHIFY_QUERY_LOG_DISABLE": "1", "GRAPHIFY_NO_TIPS": "1", "GRAPHIFY_VIZ_NODE_LIMIT": "0",
            "GRAPHIFY_MAX_WORKERS": str(max(1, (os.cpu_count() or 2) // 2)), "PYTHONUTF8": "1",
            "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.fsmonitor", "GIT_CONFIG_VALUE_0": "false"}


class Client:
    """The tool for one turn (connections.Calls)."""
    tools = TOOLS
    names = {TOOL}

    def __init__(self, home: Path, project: str) -> None:
        self.home, self.project = Path(home), project
        self.lock, self.stop = threading.Lock(), threading.Event()
        self.thread: threading.Thread | None = None
        self.problem = ""

    def close(self) -> None:
        self.stop.set()

    def call(self, name: str, arguments: dict) -> tuple[str, bool]:
        project = projects.find(self.home, self.project)
        if not mapped(project) or not ready():
            return "The user switched the code map off.", True
        ask, given, to = (str(arguments.get(key) or "").strip()[:500] for key in ("ask", "name", "to"))
        if ask not in ASKS:
            return f'"ask" must be one of: {", ".join(ASKS)}.', True
        command, kind, _ = ASKS[ask]
        if kind in ("file", "name"):
            given = given.replace("\\", "/").removeprefix("./")
        if kind == "name":  # file.py:name, which only one of the commands writes with two colons
            given = re.sub(r":+", "::" if command == "affected" else ":", given)
        if kind and not given or ask == "path" and not to:
            return f'"{ask}" needs "name"' + (' and "to".' if ask == "path" else f": a {kind}."), True
        if given.startswith("-") or to.startswith("-"):
            return "A name cannot begin with a hyphen.", True
        folder = _folder(self.home, self.project)
        if not self._made(folder, project["folder"]):
            return "The map of the code is still being made. Go on with your other tools and ask again later.", False
        if not (folder / "graph.json").is_file():
            return f"The map of the code could not be made. {self.problem}".strip(), True
        if ask == "overview":
            parts = [self._run(folder, ["god-nodes", "--top", "20"]), self._run(folder, ["cycles", "--top", "10"])]
            return self._answer("\n\n".join(text for text, _ in parts)), False
        text, code = self._run(folder, [command, given, *([to] if ask == "path" else [])])
        return self._answer(text or "Nothing was found."), code not in (0, 3, 4, 120)

    @staticmethod
    def _answer(text: str) -> str:
        """Without the hints about graphify's own commands."""
        lines = [line for line in text.splitlines() if "graphify " not in line and "rg cross-check" not in line and "(CLI: " not in line]
        text = "\n".join(lines).strip().replace("path::symbol", "path:symbol").replace("<path>::", "<path>:")
        return nodes.wrap_data("map of the code", text if len(text) <= ANSWER_CHARS else text[:ANSWER_CHARS].rpartition("\n")[0] + "\n[There is more.]")

    def _run(self, folder: Path, words: list[str]) -> tuple[str, int]:
        try:
            done = subprocess.run([str(program()), "-I", "-m", "graphify", *words, "--graph", str(folder / "graph.json")], cwd=folder, env=_env(folder),
                                  stdin=subprocess.DEVNULL, capture_output=True, timeout=ASK_SECONDS, **system.hidden_window())
        except (OSError, subprocess.SubprocessError) as e:
            return f"The question could not be answered: {type(e).__name__}.", 1
        return (done.stdout.decode("utf-8", "replace").strip() or done.stderr.decode("utf-8", "replace").strip()[-600:]), done.returncode

    def _made(self, folder: Path, code: str) -> bool:
        """Brings the map up to date and waits a little for it; the thread goes on while the model works."""
        with self.lock:
            if self.thread is None or not self.thread.is_alive():
                self.thread = threading.Thread(target=self._make, args=(folder, code), daemon=True, name="code map")
                self.thread.start()
            thread = self.thread
        thread.join(WAIT_SECONDS)
        return not thread.is_alive()

    def _make(self, folder: Path, code: str) -> None:
        try:
            folder.mkdir(parents=True, exist_ok=True)
            with open(folder / "making", "a+") as handle:
                while not system.try_lock(handle):  # another turn makes it
                    if self.stop.wait(0.2):
                        return
                try:
                    status, errors = run([str(program()), "-I", "-m", "graphify", "update", os.path.realpath(code)], self.stop, MAKE_SECONDS, cwd=folder, env=_env(folder))
                    self.problem = "" if status == 0 else errors.strip()[-300:]
                finally:
                    system.unlock(handle)
        except InterruptedError:
            pass
        except (OSError, ToolError) as e:
            self.problem = str(e)[:300]
