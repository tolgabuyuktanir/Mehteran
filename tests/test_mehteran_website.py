"""The animations of the website show what Mehteran's own code does: the order and the reasons for a request
(website/src/components/RequestPlayer.js), and how the changes of several writers come into one folder (FolderPlayer.js).

These tests run the code again, so the page cannot say anything else. After a change: python -m tests.test_mehteran_website --write
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mehteran import checkpoints, codex_acp, copies, i18n, ollama
from mehteran.engine import Engine
from mehteran.request import Request

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "website" / "src" / "data"
READY = {"installed": True, "signed_in": True}
TOOLS = {"claude": READY, "codex": READY, "antigravity": READY, "ollama": {**READY, "models": ["qwen3:8b"]}}
ORDER = ["claude", "codex", "antigravity", "ollama"]
# What each example sends, and the tools whose usage limit is reached.
EXAMPLES = {
    "message": (Request(access="edit"), {}),
    "limit": (Request(access="edit"), {"claude": 9e9}),
    "local": (Request(privacy="local"), {}),
    "night": (Request(origin="schedule"), {}),
}


def asked() -> dict:
    """{example: {"order": the models that can do the work, best first, "refused": {tool: {language: reason}}}}"""
    out: dict = {}
    with tempfile.TemporaryDirectory() as tmp, mock.patch.object(codex_acp, "ready", lambda: True), \
            mock.patch.object(ollama, "can_use_tools", lambda model: True):  # whatever is installed on this computer
        engine = Engine(Path(tmp))
        engine.tool_states = lambda: TOOLS
        for name, (request, limited) in EXAMPLES.items():
            with mock.patch.object(engine, "known_limits", lambda *_, now=limited: now):
                order = [tool for model in engine.choose(request, "auto")[0] if (tool := model.split("/")[0]) not in limited]  # as Chats._successor
            refused: dict = {}
            for lang in ("en", "tr"):
                i18n.set_request(lang)
                for tool in ORDER:
                    if why := engine.refusal(request, "ollama/qwen3:8b" if tool == "ollama" else tool):
                        refused.setdefault(tool, {})[lang] = why
            out[name] = {"order": order, "refused": refused}
    i18n.set_request(None)
    return out


# --- several writers in one folder ---------------------------------------------------------------------------------------------------

# A small shop. Each writer's edits are written here, in place of a model; the copies and the joining are Mehteran's.
SHOP = {
    "index.html": ["<title>Shop</title>", "<h1>Welcome</h1>", "<p>Fresh from the mill</p>", "<nav>", "  <a>Products</a>", "  <a>Cart</a>", "</nav>"],
    "product.html": ["<title>Product</title>", "<h1>Olive oil</h1>", "<img src=oil.jpg>", "<p>Cold pressed</p>", "<button>Add</button>"],
    "cart.html": ["<title>Cart</title>", "<h1>Your cart</h1>", "<ul id=items></ul>", "<p id=total></p>", "<button>Pay</button>"],
    "styles.css": ["body { margin: 0 }", "h1 { font-size: 2rem }", "nav { display: flex }", "img { width: 100% }", "ul { padding: 0 }", "button { color: navy }"],
    "prices.json": ["{", '  "oil": 12,', '  "soap": 4,', '  "olives": 6,', '  "jam": 5', "}"],
    "messages.json": ["{", '  "add": "Add to cart",', '  "pay": "Pay now",', '  "empty": "Your cart is empty",', '  "thanks": "Thank you",', '  "error": "Try again"', "}"],
    "cart.js": ["let items = []", "function add(id) {", "  items.push(id)", "}", "function total() {", "  return items.length", "}"],
    "pay.js": ["function pay(cart) {", "  const sum = cart.total()", "  return send(sum)", "}"],
    "search.js": ["function search(text) {", "  return all", "}"],
    "test_cart.js": ["test('add', () => {", "  add('oil')", "  equal(total(), 1)", "})"],
    "test_pay.js": ["test('pay', () => {", "  pay(cart)", "})"],
    "README.md": ["# Shop", "", "Start it with npm start.", "", "Run the tests with npm test."],
}
FOLDER = "lead"  # the chat that works in the folder itself
EDITS = {  # writer: [(file, {line: new lines})], in the order of its work
    "lead": [("prices.json", {1: ['  "oil": 14,']}), ("index.html", {2: ["<p>New harvest, new prices</p>"]}), ("README.md", {2: ["Start it with npm run dev."]})],
    "codex": [("cart.js", {5: ["  return items.reduce(sum, 0)"]}), ("test_cart.js", {2: ["  equal(total(), 14)"]}), ("messages.json", {1: ['  "add": "Put in the cart",']})],
    "antigravity": [("styles.css", {0: ["body { margin: 2rem auto }"], 3: ["img { max-width: 30rem }"]}), ("product.html", {2: ["<img src=oil.webp alt=Oil>"]}), ("index.html", {4: ["  <a href=product.html>Oil</a>"]})],
    "ollama": [("messages.json", {3: ['  "empty": "Nothing here yet",'], 5: ['  "error": "Please try again"']}), ("README.md", {4: ["Run the tests with npm test.", "Translate messages.json."]})],
    "chat": [("search.js", {1: ["  return all.filter(has(text))"]}), ("styles.css", {5: ["button { color: teal }"]}), ("prices.json", {1: ['  "oil": 11,'], 4: ['  "jam": 6']})],
}
# Who does the next step: all write at the same time, and each one's changes come in when it has ended.
ORDER_OF_WORK = ["lead", "codex", "antigravity", "ollama", "chat", "codex", "antigravity", "lead", "ollama", "ollama+", "codex", "chat", "codex+", "antigravity", "antigravity+", "lead", "chat", "chat+"]
HEADERS = {name: {0: [f"/* {name}, new header */", lines[0]]} for name, lines in SHOP.items()}  # the second example: one task changes every file
STOP = 5  # files that are in when the process is killed
KILLED = """
import json, os, sys
from pathlib import Path
from mehteran import checkpoints, copies
home, folder, copy, stop = Path(sys.argv[1]), sys.argv[2], copies.Copy.again(Path(sys.argv[3]), sys.argv[2]), int(sys.argv[4])
put, done = copies._put, []
def one(*args):
    if len(done) == stop:
        os._exit(9)
    done.append(1)
    return put(*args)
copies._put = one
checkpoints.land(home, folder, "chat", 1, copy.put_in, copy.planned)
"""


def write(folder: Path, name: str, lines: list[str]) -> None:
    (folder / name).write_bytes(("\n".join(lines) + "\n").encode())


def read(folder: Path) -> dict:
    return {name: (folder / name).read_bytes().decode().splitlines() for name in SHOP}


def edit(folder: Path, name: str, changes: dict) -> None:
    lines = read(folder)[name]
    for at in sorted(changes, reverse=True):
        lines[at:at + 1] = changes[at]
    write(folder, name, lines)


class Recording:
    """The files as the page draws them: [length of the line, who wrote it] for each line of a file. Only what changed is written down."""

    def __init__(self, tmp: Path) -> None:
        self.home, self.folder = tmp / "home", tmp / "shop"
        self.home.mkdir(parents=True)
        self.folder.mkdir()
        for name, lines in SHOP.items():
            write(self.folder, name, lines)
        self.steps: list[dict] = []
        self.seen: dict = {}
        self.wrote: dict[str, set] = {}  # writer: {(file, line)}

    def edit(self, writer: str, folder: Path, name: str, changes: dict) -> None:
        edit(folder, name, changes)
        self.wrote.setdefault(writer, set()).update((name, line) for lines in changes.values() for line in lines if line not in SHOP[name])

    def files(self, sheet: str, folder: Path) -> dict:
        """The files of this sheet (the folder or a copy) that are not as the page last saw them."""
        now = {name: [[len(line), next((who for who, lines in self.wrote.items() if (name, line) in lines), "")] for line in lines] for name, lines in read(folder).items()}
        before, self.seen[sheet] = self.seen.get(sheet, {}), now
        return {name: lines for name, lines in now.items() if before.get(name) != lines}

    def step(self, what: str, sheet: str, folder: Path, **more) -> None:
        self.steps.append({"what": what, "sheet": sheet, "files": self.files(sheet, folder), **more})


def together(tmp: Path) -> list[dict]:
    """One chat and its three tasks, and a second chat, all in one folder."""
    run = Recording(tmp)
    lead = checkpoints.begin(run.home, str(run.folder), "a", 1)
    work = {who: run.folder if who == FOLDER else copies.Copy(run.home, str(run.folder)) for who in EDITS}
    run.step("start", "folder", run.folder)
    for who, copy in work.items():
        if who != FOLDER:
            run.files(who, copy.work)  # a copy begins as the folder is
    todo = {who: list(edits) for who, edits in EDITS.items()}
    for who in ORDER_OF_WORK:
        writer = who.removesuffix("+")
        if who != writer:  # it has ended: its changes come in
            before, copy = read(run.folder), work[writer]
            left: list = []
            checkpoints.land(run.home, str(run.folder), "b" if writer == "chat" else "a", 1, lambda note, copy=copy, left=left: left.extend(copy.put_in(note)), copy.planned)
            out, files = [item["path"] for item in left], {name for name, _ in EDITS[writer]}
            run.step("land", "folder", run.folder, by=writer, left=out, joined=sorted(name for name in files if name not in out and before[name] != SHOP[name]))
            copy.drop()
            continue
        name, changes = todo[writer].pop(0)
        place = run.folder if writer == FOLDER else work[writer].work
        run.edit(writer, place, name, changes)
        run.step("write", "folder" if writer == FOLDER else writer, place, by=writer)
    checkpoints.end(run.home, str(run.folder), lead)
    return run.steps


def stopped(tmp: Path) -> list[dict]:
    """The process is killed while the changes of a copy come in, and the next start completes them."""
    run = Recording(tmp)
    run.step("start", "folder", run.folder)
    copy = copies.Copy(run.home, str(run.folder))
    run.files("chat", copy.work)
    for name, changes in HEADERS.items():
        run.edit("chat", copy.work, name, changes)
    run.step("write", "chat", copy.work, by="chat")
    ended = subprocess.run([sys.executable, "-c", KILLED, str(run.home), str(run.folder), str(copy.root), str(STOP)], cwd=ROOT, timeout=60)
    plan = json.loads(next((run.home / "checkpoints").glob(f"*/{checkpoints.LANDING}")).read_text(encoding="utf-8"))
    run.step("killed", "folder", run.folder, by="chat", code=ended.returncode, plan=sorted(plan["files"]))
    copies.finish(run.home)
    run.step("finished", "folder", run.folder, by="chat", plans=len(list((run.home / "checkpoints").glob(f"*/{checkpoints.LANDING}"))))
    return run.steps


def recorded() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        return {"together": together(Path(tmp, "one")), "stopped": stopped(Path(tmp, "two"))}


WRITTEN = {"requests.json": asked, "folder.json": recorded}


class WebsiteTests(unittest.TestCase):
    def test_the_page_shows_what_the_code_decides(self):
        self.assertEqual(json.loads((DATA / "requests.json").read_text(encoding="utf-8")), asked())

    def test_the_page_shows_how_the_changes_come_together(self):
        now = recorded()
        self.assertEqual(json.loads((DATA / "folder.json").read_text(encoding="utf-8")), now)
        # What the page says in words.
        lands = {step["by"]: step for step in now["together"] if step["what"] == "land"}
        self.assertEqual({who: (step["joined"], step["left"]) for who, step in lands.items()}, {
            "ollama": ([], []), "codex": (["messages.json"], []), "antigravity": (["index.html"], []), "chat": (["styles.css"], ["prices.json"])})
        _, _, killed, finished = now["stopped"]
        self.assertEqual((killed["code"], len(killed["files"]), len(killed["plan"])), (9, STOP, len(SHOP)))
        self.assertEqual((len(finished["files"]), finished["plans"]), (len(SHOP) - STOP, 0))


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        DATA.mkdir(parents=True, exist_ok=True)
        for name, make in WRITTEN.items():
            (DATA / name).write_text(json.dumps(make(), ensure_ascii=False, indent=None if name == "folder.json" else 2) + "\n", encoding="utf-8")
    else:
        unittest.main()
