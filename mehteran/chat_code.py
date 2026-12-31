"""Python code that a model runs in a chat: the tool run_python, in the sandbox of pycode.py.

- The code reaches nothing of this computer and no network. It gets copies: the files that the user attached in this chat, the files that
  earlier code of the chat made, and files of the chat's folder that the model names.
- What it prints goes to the model as data. The files that it saves are shown under the reply (chat.py takes them with made()).
- Nothing is downloaded by a call: for packages that are not there the reply gets a card, and the user decides (offer()).
"""

from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

from . import nodes, paths, pycode
from .localtools import ToolError
from .providers.folder_guard import inside

TOOL = "run_python"
SECONDS = 50                  # of one call: Codex ends a call after 60
ANSWER_CHARS = 20_000
MAX_FILES, MAX_BYTES = 20, 100 * 1024 * 1024  # that one reply shows
MAX_NAMED = 40                # files that the description names
USUAL = ["matplotlib", "numpy", "openpyxl", "pandas"]  # what the page installs with the sandbox from a chat
TABLES = {".csv", ".tsv", ".xlsx", ".xls", ".ods", ".json", ".jsonl", ".parquet", ".sqlite", ".db"}
# Words of a message that may need code, in the languages of the web interface: a model on this computer has little room for tools.
WANTED = re.compile(r"python|pandas|matplotlib|\bcode\b|calculat|comput|statistic|average|median|percent|\bsum\b|chart|graph|\bplot|histogram|spreadsheet|excel|\bcsv\b|simulat"
                    r"|\bkod|hesapla|istatisti|ortalama|yüzde|topla|grafi|çiz|tablo|berechn|statistik|durchschnitt|prozent|summe|diagramm|tabelle"
                    r"|calcul|estad[ií]stic|promedio|media\b|porcentaje|por ciento|gr[aá]fic|tabla|statistique|moyenne|pourcent|graphique|tableau"
                    r"|calcol|statistic|percentual|grafico|tabella|estat[ií]stic|m[eé]dia|porcent|tabela|izračun|prosjek|post[oa]t|grafikon|llogari|mesatar|përqind|tabel"
                    r"|hesabla|statisti|faiz|cədvəl|hitung|kira|purata|peratus|rata-rata|persen|carta|jadual|bagan"
                    r"|посчита|вычисл|рассчита|статисти|средн|процент|график|диаграмм|таблиц|код|احسب|حساب|إحصا|متوسط|نسبة|رسم بياني|مخطط|جدول"
                    r"|محاسبه|میانگین|درصد|نمودار|اوسط|فیصد|چارٹ|计算|統計|统计|平均|图表|表格|代码|計算|グラフ|表計算|コード", re.I)
SYSTEM = (f"You can run Python code with {TOOL}: for exact calculations, to work on the user's data files, and to make charts and files. "
          "The code runs in a sandbox without a network. Files that it saves in its current folder are shown to the user under your reply, pictures "
          "as pictures: write no link to them and no path. Say that you ran code or made a file only after the tool said so.")


def wanted(messages: list[dict]) -> bool:
    """May one of the user's last messages need code: by its words, or by a table that is attached."""
    last = [m for m in messages if m["role"] == "user"][-3:]
    return any(WANTED.search(m["text"]) or any(Path(f["name"]).suffix.lower() in TABLES for f in m["files"]) for m in last)


def given(folder: Path, messages: list[dict]) -> list[list[str]]:
    """[[name, path]] of the files of a conversation (its folder), the newest first. Of two files with one name the newer one counts."""
    out: dict[str, str] = {}
    for message in reversed(messages):
        for file in message["files"]:
            path = paths.inside(folder / "files" / str(message["id"]), file["name"])
            if path and path.is_file():
                out.setdefault(pycode.file_name(file["name"]), str(path))
    return [[name, path] for name, path in out.items()]


def place(folder: Path) -> Path:
    """Where the files of a turn wait for its reply: what its code saved, and the pictures of chat_media.py. folder: of the turn's tools."""
    return Path(folder) / "python" / "files"


def made(folder: Path) -> list[Path]:
    """The files that a turn made, in their order. folder: of the turn's tools."""
    try:
        return sorted(place(folder).iterdir(), key=lambda path: (path.stat().st_mtime_ns, path.name))
    except OSError:
        return []


def offer(folder: Path) -> list[dict]:
    """The card for packages that were missing, or []."""
    try:
        return [{"kind": "packages", "names": json.loads((Path(folder) / "python" / "missing.json").read_text(encoding="utf-8"))}]
    except (OSError, ValueError):
        return []


class Client:
    """The tool for one turn (connections.Calls). folder: of the turn's tools; files: what given() gave; where: the chat's folder, or ""."""
    names = {TOOL}

    def __init__(self, folder: str, files: list, where: str = "") -> None:
        self.folder, self.files, self.where = Path(folder) / "python", [(name, Path(path)) for name, path in files], where
        self.lock, self.stop, self.running = threading.Lock(), threading.Event(), None
        there = ", ".join(name for name, _ in self.files[:MAX_NAMED])
        there = f" These files of the chat are in its current folder: {there}. Open them by these names; never type their content into the code." if there else ""
        fields = {"code": {"type": "string", "description": "The whole program. Use print() for what you need to know; save files in the current folder. No call remembers the variables of another one."},
                  "packages": {"type": "array", "items": {"type": "string"}, "description": "Only packages that the code needs without importing them. Those that it imports are found by themselves."}}
        if where:
            fields["files"] = {"type": "array", "items": {"type": "string"}, "description": "Files of the user's folder that the code reads. A copy of each stands in the current folder, by its name without the path."}
        self.tools = [{"name": TOOL, "description": "Runs Python code in a sandbox and gives back what it prints. It has no network. The files that it saves are shown to the "
                       f"user.{there}",
                       "inputSchema": {"type": "object", "required": ["code"], "properties": fields}, "annotations": {"readOnlyHint": True}}]

    def close(self) -> None:
        self.stop.set()
        thread = self.running
        if thread and thread is not threading.current_thread():
            thread.join(3)  # it ends the sandbox

    def call(self, name: str, arguments: dict) -> tuple[str, bool]:
        end = time.monotonic() + SECONDS
        code = arguments.get("code")
        if not isinstance(code, str) or not code.strip():
            return '"code" is missing.', True
        if not self.lock.acquire(timeout=SECONDS):
            return "Other code of yours still runs. Try again later.", True
        try:
            self.running = threading.current_thread()
            return self._run(re.sub(r"\A\s*```\w*\n|\n```\s*\Z", "", code), arguments, end)
        except InterruptedError:
            return "The user stopped it.", True
        except pycode.CodeError as e:
            return self._failed(str(e)), True
        except (ToolError, OSError) as e:
            return "The code did not run to its end.\n" + nodes.wrap_data("reason", str(e)), True
        finally:
            self.running = None
            self.lock.release()

    @staticmethod
    def _failed(problem: str) -> str:
        """An error may quote a file, so it is data like the output."""
        found = re.search(r"No module named '([\w.]+)'|(?:Missing optional dependency|requires) '([\w-]+)'", problem)
        return "The code failed.\n" + nodes.wrap_data("error of the code", problem) + (
            f'\n\nThe package "{(found[1] or found[2]).partition(".")[0]}" is missing. Call again with its name on PyPI in "packages", or do it without.' if found else "")

    def _run(self, code: str, arguments: dict, end: float) -> tuple[str, bool]:
        asked = arguments.get("packages") or []
        packages = pycode.packages("\n".join(map(str, asked if isinstance(asked, list) else [asked])))
        named = {re.match(r"[a-z0-9-]*", one)[0] for one in packages}
        imported = pycode.imported(code)
        if "pandas" in imported and re.search(r"excel|\.xlsx", code, re.I):
            imported.append("openpyxl")
        packages = sorted({*packages, *(name for name in imported if name not in named)})
        if not pycode.at_hand(packages):
            self._keep_missing(packages)
            return ("This code did not run: not all of these Python packages are installed: " + ", ".join(packages) + ". The user sees a card under your reply to install "
                    "them, and can then ask again. Say so in a sentence. If the task can be done without them, do it.", True)
        files, left = self._files(arguments.get("files"))
        text, saved = pycode.run(code, {}, files, packages, max(1.0, end - time.monotonic()), self.stop)
        parts = [self._short(text)] if text.strip() else ["It printed nothing."]
        parts += [self._save(saved)] if saved else []
        parts += ["Not in the folder of the code, because all files together are too big: " + ", ".join(left)] if left else []
        return "\n\n".join(parts), False

    def _files(self, named) -> tuple[list[tuple[str, Path]], list[str]]:
        """(the files that the code gets, the names of those that do not fit). What this turn made comes before what the chat had."""
        found = {}
        for name in named if isinstance(named, list) and self.where else []:
            path = Path(self.where, str(name))
            if not inside(str(path), self.where) or not path.is_file():
                raise ToolError(f"There is no such file in the user's folder: {str(name)[:200]}")
            name = pycode.file_name(path.name)
            if found.get(name, path.resolve()) != path.resolve():
                raise ToolError(f"Two of these files have the name {name}. Read them in two calls.")
            found[name] = path.resolve()
        for name, path in [*((path.name, path) for path in reversed(made(self.folder.parent))), *self.files]:
            found.setdefault(name, path)
        files, left, room = [], [], pycode.IN_BYTES
        for name, path in found.items():
            size = path.stat().st_size if path.is_file() else room + 1
            files, left, room = ([*files, (name, path)], left, room - size) if size <= room else (files, [*left, name], room)
        return files, left

    def _save(self, saved: dict[str, bytes]) -> str:
        folder = self.folder / "files"
        folder.mkdir(parents=True, exist_ok=True)
        there = {path.name: path.stat().st_size for path in folder.iterdir()} | {name: len(content) for name, content in saved.items()}
        if len(there) > MAX_FILES or sum(there.values()) > MAX_BYTES:
            raise ToolError(f"A reply shows at most {MAX_FILES} files and {MAX_BYTES // 1024 ** 2} MB. Nothing of this call was kept.")
        for name, content in saved.items():
            (folder / name).write_bytes(content)
        return "The user sees these files under your reply: " + ", ".join(saved)

    def _keep_missing(self, packages: list[str]) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "missing.json").write_text(json.dumps(packages), encoding="utf-8")

    @staticmethod
    def _short(text: str) -> str:
        if len(text) > ANSWER_CHARS:
            half = ANSWER_CHARS // 2
            text = f"{text[:half]}\n[{len(text) - 2 * half} characters are left out here: print less.]\n{text[-half:]}"
        return nodes.wrap_data("output of the code", text)
