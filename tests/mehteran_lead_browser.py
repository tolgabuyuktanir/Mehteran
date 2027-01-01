"""Run with Playwright and local Chrome: python tests/mehteran_lead_browser.py [screenshot folder].

A team in a project: the chosen model starts at once and gives tasks to other models. The page shows who works, how much a task has
written, who may change files and what each one changed, during the reply and folded under it; one undo takes all of it back. Two tasks
write at the same time, each in a copy; a change of the same line is not put in and is shown. A model that cannot lead says so. The model calls are fakes; the tasks go the real way through asks.py.
"""

import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import asks, codex_acp, projects
from mehteran.connections import Calls
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory() as tmp:
    home, root = Path(tmp) / "home", Path(tmp).resolve() / "Projects"
    root.mkdir()
    codex_acp.ready = lambda: True  # whatever is installed on this computer
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    project = projects.create(home, "Prices", root=str(root), directory="prices", model="claude")
    folder = Path(project["folder"])
    (folder / "prices.py").write_text("RATE = 0.18\n")
    (folder / "names.py").write_text("NAME = ''\n")
    go = {name: threading.Event() for name in ("read", "led", "edit", "end")}
    meet = threading.Barrier(3)  # the lead and the two tasks that write: passed only when all three are at work

    def call(chat_folder, turn, prompt, chat, stem, model="", **more):
        if not model:  # the lead
            calls = Calls.of(chat["tools"]["list"])
            first = calls.call(asks.GIVE, {"tasks": [
                {"model": "codex", "title": "Find the bug in prices.py", "reason": "Good at <b>small</b> bugs.", "task": "Read prices.py and say what is wrong.", "files": "read",
                 "attachments": ["rates.txt"]},
                {"model": "claude/haiku", "title": "Find the bug in names.py", "task": "Read names.py and say what is wrong.", "files": "read"}]})[0]
            assert "The rate is old." in first, first
            (folder / "prices.py").write_text("RATE = 0.20\n")
            calls.call(asks.GIVE, {"tasks": [
                {"model": "codex", "title": "Correct names.py", "task": "Give NAME a value.", "files": "edit"},
                {"model": "claude/haiku", "title": "Write notes.md", "task": "Write notes.md and raise the rate.", "files": "edit"}], "wait": False})
            meet.wait(20)
            (folder / "prices.py").write_text("RATE = 0.21\n")
            go["led"].set()
            told = calls.call(asks.WAIT, {})[0]
            assert "+RATE = 0.22" in told, told
            calls.call(asks.GIVE, {"tasks": [{"title": "Say it shorter", "task": "In one word.", "continues": 1}]})
            go["end"].wait(20)
            text = "Both files are correct now. Codex corrected names.py."
            turn.stream.write_text(text, encoding="utf-8")
            turn.result.write_text('{"session": "s1", "tools": ["Read", "mcp__mehteran__give_tasks"]}', encoding="utf-8")
            return text
        stream = Path(chat["stream"])
        if chat["access"] == "edit":
            copy = Path(chat["folder"])
            assert copy != folder and (copy / "prices.py").read_text() == "RATE = 0.20\n"
            meet.wait(20)
            go["led"].wait(20)
            go["edit"].wait(20)
            if "notes.md" in prompt:
                (copy / "notes.md").write_text("The rate is new.\n")
                (copy / "prices.py").write_text("RATE = 0.22\n")
                return "The notes are written."
            (copy / "names.py").write_text("NAME = 'Ada'\n")
            return "NAME has a value now."
        if "In one word." in prompt:
            assert chat["access"] == "read" and "The rate is old." in prompt, prompt  # this fake keeps no session: it is told
            return "Old."
        if "prices.py" in prompt:
            assert "The rate is 0.20 from May on." in prompt, prompt
            return "The rate is old."
        assert "from May on" not in prompt
        stream.write_text("I read names.py now", encoding="utf-8")
        go["read"].wait(20)
        return "NAME is empty."
    app.chats._call = call

    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_context(locale="en-US", viewport={"width": 1180, "height": 900}).new_page()
            page.set_default_timeout(10000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))

            def shot(name):
                if SHOTS:
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(SHOTS / f"lead-{name}.png"))

            page.goto(f"http://127.0.0.1:{port}/#chat/project/{project['id']}")
            page.locator("#chat-input").wait_for()
            page.get_by_role("button", name="Add files and more").click()
            page.get_by_role("menuitemcheckbox", name="Team").click()
            assert page.locator("#chat-team-note").is_hidden()
            assert page.locator(".chat-pill", has_text="Team").get_attribute("title") is None  # nothing stands against it
            assert page.locator("#chat-head-pick .chat-pick-btn").get_attribute("aria-label").startswith("Mehterbaşı:")
            shot("composer")

            page.locator("input.file-native").set_input_files({"name": "rates.txt", "mimeType": "text/plain", "buffer": b"The rate is 0.20 from May on."})
            page.locator(".chat-files", has_text="rates.txt").wait_for()
            page.locator("#chat-input").fill("Correct both files.")
            page.keyboard.press("Enter")
            running = page.locator(".chat-msg.streaming")
            running.locator(".chat-task.s-ok").wait_for()
            assert "Attached files: rates.txt" in " ".join(running.locator('[data-task="1"]').inner_text().split())
            assert running.locator(".chat-plan").count() == 0  # no plan, nothing to start
            assert "Tasks of other models: 2" in running.inner_text()
            assert running.locator(".chat-task-why").all_inner_texts() == ["Good at <b>small</b> bugs."]  # only a task that has one; as text
            running.locator(".chat-task-tail").wait_for()
            assert running.locator(".chat-task-tail").inner_text() == "I read names.py now"
            shot("reading")
            go["read"].set()
            running.locator('[data-task="3"].s-running').wait_for()
            assert "may change files" in running.locator('[data-task="3"]').inner_text()
            running.locator('[data-task="4"].s-running').wait_for()
            assert running.locator(".chat-task-edits").count() == 2
            shot("writing")
            go["edit"].set()
            running.locator('[data-task="3"].s-ok').wait_for()
            assert "names.py" in running.locator('[data-task="3"] .chat-task-changed').inner_text()
            running.locator('[data-task="4"].s-ok').wait_for()
            assert (folder / "notes.md").exists() and (folder / "prices.py").read_text() == "RATE = 0.21\n"
            left = running.locator('[data-task="4"] .chat-task-left')
            left.locator("summary").click()
            assert "Not put in, because the file changed there too: prices.py" in left.inner_text()
            assert left.locator(".add", has_text="+RATE = 0.22").count() == 1
            shot("left")
            go["end"].set()

            done = page.locator(".chat-msg.assistant:not(.streaming)")
            done.wait_for()
            assert "Both files are correct now." in done.inner_text()
            assert done.locator(".chat-used").inner_text().split() == ["Used:", "Read"]  # give_tasks is not named: the tasks are shown
            if not done.locator(".chat-team-sum").evaluate("el => el.open"):
                done.locator(".chat-team-sum > summary").click()
            task = done.locator('[data-task="3"]')
            task.locator(".chat-task-said summary").click()
            assert "NAME has a value now." in task.inner_text()
            task.get_by_text("Instruction").click()
            assert "Give NAME a value." in task.inner_text()
            assert "follow-up to: Find the bug in prices.py" in done.locator('[data-task="5"]').inner_text()
            shot("done")

            # one undo for the files of the lead and of the task
            changes = done.locator(".chat-changes")
            assert "names.py" in changes.inner_text() and "prices.py" in changes.inner_text()
            changes.get_by_role("button", name="Undo").click()
            page.locator("dialog[open]").get_by_role("button", name="Undo").click()
            page.locator(".chat-changes.undone").wait_for()
            assert (folder / "prices.py").read_text() == "RATE = 0.18\n" and (folder / "names.py").read_text() == "NAME = ''\n"
            assert not (folder / "notes.md").exists() and not list((home / "copies").iterdir())

            # a tool that cannot use tools does not lead in a project: the note says so, and which ones can
            app.chats.tools_of = lambda name: name != "claude"
            page.reload()
            page.locator("#chat-team-note:not([hidden])").wait_for()
            assert "cannot lead a team" in page.locator("#chat-team-note").inner_text()
            assert "Codex CLI" in page.locator("#chat-team-note").inner_text()
            shot("cannot")
            assert not errors, errors
            browser.close()
print("lead browser: ok")
