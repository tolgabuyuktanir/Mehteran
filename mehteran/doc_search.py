"""The documents of a project, for a model that answers in one of its chats: two tools of the MCP server "mehteran", which only read.

search_documents finds the parts of the documents that fit a question, read_document gives the text around one. A model could
open the files itself, but not a hundred of them, and many tools cannot read a Word or an Excel file.

- The index: <data>/databases/documents/<project id>.sqlite3, the text of the documents in pieces. It is made at the first
  search and brought up to date at each later one: only a file with another size or time is read again. It holds a copy of the
  user's texts, so it is deleted with the project and when the search is switched off (forget()).
- Two ways to find a piece: by its words (always), and by its meaning when Ollama runs with an embedding model. The model turns
  a piece into a list of numbers, and the pieces with the nearest numbers fit best. Both run on this computer, so a chat with
  "Only models on this computer" has them too. Plain Python compares 50,000 pieces in less than a second: no vector database.
- Reading comes first, then the numbers. A search waits a little for both and answers with what is there; it says what is
  missing. go_on() finishes the rest in Mehteran after the turn.
- A small model on this computer seldom calls the tool by itself, so its message already comes with what a search finds (given()).
"""

from __future__ import annotations

import array
import json
import math
import os
import re
import sqlite3
import threading
import time
from collections import Counter
from contextlib import closing
from pathlib import Path

from . import nodes, ocr, ollama, pandoc, projects, qpdf
from . import providers as adapters
from .common import system
from .project_chats import _start, _terms, plain
from .providers.folder_guard import UNSEEN, inside

SEARCH, READ = "search_documents", "read_document"
TEXTS = {".md", ".markdown", ".txt", ".rst", ".org", ".tex"}
KINDS = TEXTS | {".pdf", ".docx", ".pptx", ".xlsx", ".csv", ".tsv", ".epub", ".odt", ".rtf"}
OWN = {projects.RULES, projects.STATUS}  # they are in every message of the project (projects.block)
PIECE = 1000            # characters of a piece, about
FOUND = 8               # pieces in one answer
OF_ONE = 3              # of them from one file
READ_CHARS = 12_000     # of an answer of read_document
MAX_FILES = 5000
MAX_PIECES = 60_000
MAX_BYTES = {True: 5_000_000, False: 100_000_000}  # of a file: is it a plain text?
MAX_CHARS = 2_000_000   # of a file's text
READ_SECONDS = 35       # that a search waits for the texts (Codex ends a call after 60 seconds)
MEANING_SECONDS = 8     # and then for the numbers
GIVEN_SECONDS = 15      # that a message to a local model waits (given)
FILE_SECONDS = 120      # for one file: a scanned book needs OCR
TRIES = 3
BATCH = 32
# The best first. The others that Ollama has follow. (before a question, before a text): what the model was trained with.
EMBEDDERS = (("embeddinggemma", "task: search result | query: ", "title: none | text: "), ("bge-m3", "", ""),
             ("qwen3-embedding", "Instruct: Given a question, find the passages that answer it\nQuery: ", ""),
             ("snowflake-arctic-embed2", "query: ", ""), ("nomic-embed-text", "search_query: ", "search_document: "))
SCHEMA = """
CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, size INTEGER, time INTEGER, state TEXT, tries INTEGER DEFAULT 0, why TEXT);
CREATE TABLE IF NOT EXISTS pieces (id INTEGER PRIMARY KEY AUTOINCREMENT, path TEXT, line INTEGER, last INTEGER, heading TEXT, text TEXT, plain TEXT, vector BLOB);
CREATE INDEX IF NOT EXISTS pieces_path ON pieces (path);
CREATE TABLE IF NOT EXISTS facts (name TEXT PRIMARY KEY, value TEXT);
"""
SYSTEM = (f"The project's folder has documents (such as PDF, Word, Excel or notes). When the answer may stand in one of them, call the tool "
          f'{SEARCH} {{"query": "a question or a few words"}} before you open files one by one: it looks in all of them at once. Then '
          f'{READ} {{"file": "its path", "line": number}} gives the text around a place, also of a Word or Excel file. Name the file that '
          "an answer comes from. When nothing fits, say so and do not guess.")
GIVEN = ("Mehteran searched the documents of the project for the user's last message. The parts below fit best; not all of them have to be "
         "about it. When the answer is in them, answer from them and name the file. When it is not, use your tools.")
TOOLS = [
    {"name": SEARCH, "description": "Finds the parts of the documents in this project's folder (PDF, Word, Excel, PowerPoint, notes) that fit a question or a few words. Not for source code.",
     "inputSchema": {"type": "object", "required": ["query"], "properties": {
         "query": {"type": "string", "description": "A question or a few words, in the language of the documents."},
         "path": {"type": "string", "description": "Only in this subfolder or file."}}},
     "annotations": {"readOnlyHint": True}},
    {"name": READ, "description": f"Gives the text of one document of this project, around a line that {SEARCH} named.",
     "inputSchema": {"type": "object", "required": ["file"], "properties": {
         "file": {"type": "string", "description": "The path of the document, as the search named it."},
         "line": {"type": "integer", "description": "A line of its text. Without it: the beginning."}}},
     "annotations": {"readOnlyHint": True}}]
_going: set[str] = set()  # the projects that go_on() works on


def searched(project: dict | None) -> bool:
    return bool(project) and project.get("search_documents") is not False


def files(folder: str, kinds: set[str]):
    """The files of the folder with these endings: (path in it with "/", whole path). No link, no hidden folder, nothing that the undo does
    not see."""
    for at, folders, files in os.walk(folder):
        folders[:] = sorted(f for f in folders if f.lower() not in UNSEEN and not f.startswith("."))
        if "CACHEDIR.TAG" in files:
            folders[:] = []
            continue
        for name in sorted(files):
            whole = os.path.join(at, name)
            rel = os.path.relpath(whole, folder).replace(os.sep, "/")
            if os.path.splitext(name)[1].lower() in kinds and not name.startswith((".", "~$")) and not os.path.islink(whole):
                yield rel, whole


def documents(folder: str):
    return (found for found in files(folder, KINDS) if found[0] not in OWN)


def offered(project: dict | None) -> bool:
    """Does a chat of this project get the tools: the search is on and there is a document."""
    return searched(project) and next(documents(project["folder"]), None) is not None


# --- the index -------------------------------------------------------------------------------------------------------

def _file(home: Path, project: str) -> Path:
    return Path(home) / "databases" / "documents" / f"{project}.sqlite3"


def forget(home: Path, project: str) -> None:
    for name in ("", "-journal", ".reading", ".meaning"):
        try:
            Path(f"{_file(home, project)}{name}").unlink(missing_ok=True)
        except OSError:  # Windows: a search has it open; the next one finds the project gone and deletes it
            pass


def embedder() -> tuple[str, str, str] | None:
    """(model, before a question, before a text) of the best embedding model in the running Ollama."""
    there = [m["name"] for m in ollama.installed_models()
             if ("embedding" in m["capabilities"] if m["capabilities"] is not None else "embed" in m["name"] or "bge-" in m["name"])
             and adapters.destination("ollama", m["name"])["local"]]
    for start, question, text in EMBEDDERS:
        for name in there:
            if name.rpartition("/")[2].startswith(start):
                return name, question, text
    return (there[0], "", "") if there else None


def _tools() -> str:
    """Which programs for scans and other formats are there."""
    return " ".join(str(bool(there)) for there in (ocr.pdftotext(), ocr.tesseract(), pandoc.binary()[0], qpdf.binary()[0]))


def _numbers(model: str, texts: list[str], timeout: float = 60) -> list[array.array]:
    """Each text as numbers with the length 1."""
    with ollama._open("/api/embed", {"model": model, "input": texts, "truncate": True}, timeout=timeout) as res:
        rows = json.loads(res.read()).get("embeddings")
    if not isinstance(rows, list) or len(rows) != len(texts):
        raise ValueError("embeddings")
    out = []
    for row in rows:
        size = math.sqrt(sum(x * x for x in row)) or 1.0
        out.append(array.array("f", [x / size for x in row]))
    return out


def _near(a, b) -> float:
    return math.sumprod(a, b) if hasattr(math, "sumprod") else sum(map(float.__mul__, a, b))  # sumprod: Python 3.12


def pieces(text: str) -> list[tuple[int, int, str, str]]:
    """[(first line, last line, the heading above, text)]. The texts together are the whole text."""
    out: list[tuple[int, int, str, str]] = []
    heading, above, first, held, size = "", "", 1, [], 0

    def close(last: int) -> None:
        nonlocal held, size, first, above
        if held:
            out.append((first, last, above, "".join(held)))
        held, size, first, above = [], 0, last + 1, heading

    for number, line in enumerate(text.splitlines(keepends=True), 1):
        head = re.match(r"#{1,6}\s+(.+)", line)
        if size and (size + len(line) > PIECE * 1.3 or size > PIECE and not line.strip() or head and size > PIECE / 4):
            close(number - 1)
        if head:
            heading = head[1].strip()[:120]
            above = above if held else heading
        while len(line) > PIECE * 1.3:  # a paragraph of a PDF or Word file is one line
            cut = next((ends[-1] for mark in (r"[.!?…]\s+|[。！？]", r"\s") if (ends := [m.end() for m in re.finditer(mark, line[:PIECE])])
                        and ends[-1] > PIECE / 3), PIECE)
            held.append(line[:cut])
            close(number)
            first, line = number, line[cut:]
        held.append(line)
        size += len(line)
    close(len(text.splitlines()))
    return out


class Index:
    """The index of one project. Every method opens the file for itself: the threads and processes share only that."""

    def __init__(self, home: Path, project: dict) -> None:
        self.home, self.id, self.folder, self.path = Path(home), project["id"], os.path.realpath(project["folder"]), _file(home, project["id"])
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._open()) as db:
            db.executescript(SCHEMA)

    def _open(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        db.execute("PRAGMA busy_timeout=30000")
        return db

    def _alone(self, what: str, work, stop: threading.Event) -> bool:
        """Does the work when no other thread or process does it. False: another one does."""
        if not self.path.exists():  # forget() was here
            return True
        with open(f"{self.path}.{what}", "a+") as handle:
            if not system.try_lock(handle):
                return False
            try:
                with closing(self._open()) as db:
                    work(db, stop)
            finally:
                system.unlock(handle)
        return True

    def read(self, stop: threading.Event) -> bool:
        return self._alone("reading", self._read, stop)

    def understand(self, stop: threading.Event) -> bool:
        return self._alone("meaning", self._understand, stop)

    def _read(self, db: sqlite3.Connection, stop: threading.Event) -> None:
        there = {}
        for rel, whole in documents(self.folder):
            try:
                at = os.stat(whole)
            except OSError:
                continue
            there[rel] = (at.st_size, at.st_mtime_ns)
            if len(there) == MAX_FILES:
                break
        known = {row[0]: (row[1], row[2]) for row in db.execute("SELECT path, size, time FROM files")}
        db.execute("BEGIN IMMEDIATE")
        for rel in known.keys() - there.keys():
            db.execute("DELETE FROM pieces WHERE path=?", (rel,))
            db.execute("DELETE FROM files WHERE path=?", (rel,))
        for rel, state in there.items():
            if known.get(rel) != state:  # the pieces of the old text stay until the new one is read
                db.execute("INSERT OR REPLACE INTO files (path, size, time, state) VALUES (?,?,?,'new')", (rel, *state))
        tools = _tools()
        if db.execute("SELECT value FROM facts WHERE name='tools'").fetchone() != (tools,):  # a scan can be read once Tesseract is there
            db.execute("UPDATE files SET state='new', tries=0 WHERE state='bad'")
            db.execute("INSERT OR REPLACE INTO facts VALUES ('tools', ?)", (tools,))
        db.execute("COMMIT")
        count = db.execute("SELECT COUNT(*) FROM pieces").fetchone()[0]
        # The small ones first, and at the end a file that already held up a search.
        for rel, size, tries in db.execute("SELECT path, size, tries FROM files WHERE state='new' ORDER BY tries, size").fetchall():
            if stop.is_set() or not self.path.exists():
                return
            db.execute("UPDATE files SET tries=tries+1 WHERE path=?", (rel,))  # before: the process may end while it reads
            text, state, why = self._text(rel, size) if tries < TRIES else ("", "slow", "It takes too long to read.")
            found = pieces(text)
            if count + len(found) > MAX_PIECES:
                found, state, why = [], "full", "The project has too many documents."
            if state == "slow" and tries < TRIES:
                state = "new"
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM pieces WHERE path=?", (rel,))
            db.executemany("INSERT INTO pieces (path, line, last, heading, text, plain) VALUES (?,?,?,?,?,?)",
                           [(rel, *piece, plain(piece[3])) for piece in found])
            db.execute("UPDATE files SET state=?, why=? WHERE path=?", (state, why, rel))
            db.execute("COMMIT")
            count += len(found)

    def _text(self, rel: str, size: int) -> tuple[str, str, str]:
        """(text, state, why it could not be read): "read"; "bad" for one without a text; "slow"."""
        path, texts = Path(self.folder, rel), Path(rel).suffix.lower() in TEXTS
        if size > MAX_BYTES[texts] or not inside(str(path), self.folder):
            return "", "bad", "It is too large."
        abort = threading.Event()
        timer = threading.Timer(FILE_SECONDS, abort.set)
        timer.daemon = True
        timer.start()
        try:
            text = path.read_text(encoding="utf-8", errors="replace") if texts else nodes.read_file(path, None, "auto", abort=abort)
        except nodes.Aborted:
            return "", "slow", "It takes too long to read."
        except Exception as e:  # noqa: BLE001 - a damaged file must not end the search in the others
            return "", "slow" if abort.is_set() else "bad", str(e) if isinstance(e, nodes.NodeError) else type(e).__name__
        finally:
            timer.cancel()
        text = text[:MAX_CHARS].replace("\0", " ")
        return (text, "read", "") if text.strip() else ("", "bad", "It has no text.")

    def _understand(self, db: sqlite3.Connection, stop: threading.Event) -> None:
        found = embedder()
        if found is None:
            return
        model, _, before = found
        old = db.execute("SELECT value FROM facts WHERE name='embedder'").fetchone()
        if old != (model,):  # numbers of two models cannot be compared
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE pieces SET vector=NULL")
            db.execute("INSERT OR REPLACE INTO facts VALUES ('embedder', ?)", (model,))
            db.execute("COMMIT")
        while not stop.is_set() and self.path.exists():
            rows = db.execute("SELECT id, path, heading, text FROM pieces WHERE vector IS NULL LIMIT ?", (BATCH,)).fetchall()
            if not rows:
                return
            try:
                numbers = _numbers(model, [f"{before}{Path(path).stem} {heading}\n{text}" for _, path, heading, text in rows])
            except (OSError, ValueError, TypeError):  # Ollama ended, or the model does not fit the memory
                return
            db.execute("BEGIN IMMEDIATE")
            db.executemany("UPDATE pieces SET vector=? WHERE id=?", [(v.tobytes(), row[0]) for v, row in zip(numbers, rows)])
            db.execute("COMMIT")

    def unread(self) -> list[tuple[str, str]]:
        """[(path, why)] of the documents that could not be read."""
        with closing(self._open()) as db:
            return db.execute("SELECT path, why FROM files WHERE state IN ('bad', 'slow', 'full') ORDER BY path").fetchall()

    def missing(self) -> dict[str, int]:
        """How many files have which state, and "pieces" and "numbers": how many there are."""
        with closing(self._open()) as db:
            pieces, numbers = db.execute("SELECT COUNT(*), COUNT(vector) FROM pieces").fetchone()
            return {**dict(db.execute("SELECT state, COUNT(*) FROM files GROUP BY state")), "pieces": pieces, "numbers": numbers}

    def find(self, query: str, below: str = "") -> list[dict]:
        """The pieces that fit best: [{path, line, last, heading, text}]."""
        where, args = ("WHERE path=? OR substr(path, 1, ?)=?", (below, len(below) + 1, f"{below}/")) if below else ("", ())
        with closing(self._open()) as db:
            by_words = self._by_words(db.execute(f"SELECT id, path, heading, plain FROM pieces {where}", args), _terms(query), plain(query).strip(" ?!."))
            by_meaning = self._by_meaning(db, query, where, args)
            points: Counter = Counter()
            # The places count, not the two scales. A piece with all the words (a name, a number) beats one that only means the same;
            # one with nothing but the small words of a question does not.
            for place, (number, part) in enumerate(by_words):
                points[number] += 2 * part * part / (20 + place)
            for place, number in enumerate(by_meaning):
                points[number] += 1 / (20 + place)
            out: list[dict] = []
            files: Counter = Counter()
            for number, _ in points.most_common():
                row = db.execute("SELECT path, line, last, heading, text FROM pieces WHERE id=?", (number,)).fetchone()
                if row and files[row[0]] < OF_ONE:
                    files[row[0]] += 1
                    out.append(dict(zip(("path", "line", "last", "heading", "text"), row)))
                    if len(out) == FOUND:
                        break
            return out

    @staticmethod
    def _by_words(rows, terms: list[str], asked: str) -> list[tuple[int, float]]:
        """[(piece, how much of the question it has: 1 for all of it, word for word)]. A rare word counts more than one that is
        everywhere, and the whole word more than its start."""
        hits, seen, total = [], Counter(), 0
        for number, path, heading, text in rows:
            total += 1
            name = plain(f"{path} {heading}")
            has = {term: 3 if term in text else 2 if _start(term) in text else 1 if term in name else 0 for term in terms}
            if any(has.values()):
                hits.append((number, has, asked in text))
                seen.update(term for term, points in has.items() if points)
        weight = {term: math.log(1 + total / (seen[term] or 0.5)) for term in terms}
        whole = 3 * sum(weight.values()) or 1
        ranked = [(number, 1 if same else 0.8 * sum(points * weight[term] for term, points in has.items()) / whole) for number, has, same in hits]
        return sorted(ranked, key=lambda hit: (-hit[1], hit[0]))[:50]

    @staticmethod
    def _by_meaning(db, query: str, where: str, args: tuple) -> list[int]:
        old = db.execute("SELECT value FROM facts WHERE name='embedder'").fetchone()
        found = embedder() if old else None
        if found is None or old != (found[0],):
            return []
        try:
            asked = _numbers(found[0], [found[1] + query], READ_SECONDS / 2)[0]
        except (OSError, ValueError, TypeError):
            return []
        ranked = []
        for number, vector in db.execute(f"SELECT id, vector FROM pieces {where}", args):
            if vector and len(vector) == len(asked) * asked.itemsize:
                ranked.append((_near(asked, array.array("f", vector)), number))
        return [number for _, number in sorted(ranked, reverse=True)[:50]]

    def text(self, rel: str, line: int) -> tuple[str, int, int, int] | None:
        """(text, first line, last line, lines of the file) around a line."""
        with closing(self._open()) as db:
            rows = db.execute("SELECT line, last, text FROM pieces WHERE path=? ORDER BY id", (rel,)).fetchall()
        if not rows:
            return None
        at = next((n for n, row in enumerate(rows) if row[1] >= line), len(rows) - 1)
        first = last = at
        size = len(rows[at][2])
        while True:  # two pieces after it for each one before
            step = [n for n in (last + 1, last + 2, first - 1) if 0 <= n < len(rows)]
            taken = False
            for n in step:
                if size + len(rows[n][2]) <= READ_CHARS and n in (first - 1, last + 1):
                    size += len(rows[n][2])
                    first, last, taken = min(first, n), max(last, n), True
            if not taken:
                break
        return "".join(row[2] for row in rows[first:last + 1]), rows[first][0], rows[last][1], rows[-1][1]


def go_on(home: Path, project_id: str) -> None:
    """Finishes an index that a search began, in a thread of Mehteran. Nothing when none did."""
    project = projects.find(home, project_id)
    if not searched(project) or not _file(home, project_id).exists() or project_id in _going:
        return
    _going.add(project_id)

    def work() -> None:
        try:
            index, stop = Index(home, project), threading.Event()
            index.read(stop)
            index.understand(stop)
        except (OSError, sqlite3.Error):  # the project was removed meanwhile, or the disk is full: the next search says so
            pass
        finally:
            _going.discard(project_id)
            if not searched(projects.find(home, project_id)):
                forget(home, project_id)
    threading.Thread(target=work, daemon=True, name="documents").start()


def _shown(piece: dict) -> str:
    under = f", under: {piece['heading']}" if piece["heading"] else ""
    return nodes.wrap_data(f"{piece['path']}, lines {piece['line']} to {piece['last']}{under}", piece["text"].strip())


def given(home: Path, project: dict, messages: list[dict], chars: int) -> str:
    """What the documents have for the user's last message, for a model that answers on this computer: up to chars. A short message
    ("and the cleaning?") is looked up together with the one before it."""
    asked = [m["text"] for m in messages if m["role"] == "user"]
    query = "\n".join(asked[-2:] if len(_terms(asked[-1])) < 4 else asked[-1:])[:1000]
    client = Client(home, project["id"])
    try:
        index = Index(home, project)
        client._update(index, GIVEN_SECONDS)
        found = index.find(query)
    except (OSError, sqlite3.Error):
        return ""
    finally:
        client.close()
    parts: list[str] = []
    for piece in map(_shown, found):
        if sum(map(len, parts)) + len(piece) <= chars:
            parts.append(piece)
    return "\n\n".join([GIVEN, *parts]) if parts else ""


# --- the tools -------------------------------------------------------------------------------------------------------------

class Client:
    """The two tools for one turn (connections.Calls)."""
    tools = TOOLS
    names = {SEARCH, READ}

    def __init__(self, home: Path, project: str) -> None:
        self.home, self.project = Path(home), project
        self.lock, self.stop = threading.Lock(), threading.Event()
        self.thread: threading.Thread | None = None
        self.have_read = threading.Event()

    def close(self) -> None:
        self.stop.set()

    def call(self, name: str, arguments: dict) -> tuple[str, bool]:
        project = projects.find(self.home, self.project)
        if not searched(project):
            forget(self.home, self.project)
            return "The user switched this off for the project.", True
        try:
            index = Index(self.home, project)
            if name == SEARCH:
                return self._search(index, arguments)
            return self._read(index, arguments)
        except (OSError, sqlite3.Error) as e:
            return f"The index of the documents could not be used: {type(e).__name__}.", True

    def _update(self, index: Index, seconds: float) -> None:
        """Waits a little for the index; the thread goes on while the model writes."""
        with self.lock:  # two searches at once: one update
            if self.thread is None or not self.thread.is_alive():
                self.have_read = have_read = threading.Event()

                def work() -> None:
                    try:
                        while not index.read(self.stop) and not self.stop.wait(0.3):  # another process reads: then look what is left
                            pass
                        have_read.set()
                        index.understand(self.stop)
                    except (OSError, sqlite3.Error):
                        pass
                    finally:
                        have_read.set()
                self.thread = threading.Thread(target=work, daemon=True, name="documents")
                self.thread.start()
            thread, have_read = self.thread, self.have_read
        if have_read.wait(seconds):
            thread.join(MEANING_SECONDS)

    def _search(self, index: Index, arguments: dict) -> tuple[str, bool]:
        query = str(arguments.get("query") or "").strip()[:1000]
        if not query:
            return 'Give "query": a question or a few words.', True
        self._update(index, READ_SECONDS)
        below = str(arguments.get("path") or "").replace("\\", "/").removeprefix("./").strip("/")
        found = index.find(query, "" if below == "." else below)
        state = index.missing()
        notes = []
        if state.get("new"):
            notes.append(f"{state['new']} documents are not read yet: search again a little later.")
        unread = index.unread()
        if unread:
            notes.append(f"{len(unread)} documents could not be read. Tell the user when one of them may have the answer:\n" + nodes.wrap_data(
                "not read", "\n".join(f"{path}: {' '.join(str(why).split())[:200]}" for path, why in unread[:10])))
        if not found:
            return " ".join(["Nothing in the documents fits. Try other words, also in the language of the documents.", *notes]), False
        return "\n\n".join([*map(_shown, found), " ".join([f"The best ones come first; not all of them have to fit. {READ} gives the text around a line.", *notes])]), False

    def _read(self, index: Index, arguments: dict) -> tuple[str, bool]:
        rel = str(arguments.get("file") or arguments.get("path") or "").strip().replace("\\", "/").removeprefix("./")
        try:
            line = max(1, int(arguments.get("line") or 1))
        except (TypeError, ValueError):
            line = 1
        found = index.text(rel, line)
        if found is None:
            self._update(index, READ_SECONDS)
            found = index.text(rel, line)
        if found is None:
            return f"The index has no such document. {SEARCH} names them.", True
        text, first, last, lines = found
        more = f' For the next ones call {READ} with "line": {last + 1}.' if last < lines else ""
        return f"Lines {first} to {last} of {lines}.{more}\n{nodes.wrap_data(rel, text)}", False
