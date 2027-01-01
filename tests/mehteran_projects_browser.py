"""Run with Playwright and local Chrome: python tests/mehteran_projects_browser.py [screenshot folder].

Projects as a user meets them: the first one is made in a new folder, a chat starts in it, a reply that changes files
shows them with their lines, "Undo" names the files and puts them back, "Do it again" brings the changes back, the
project's rights narrow the composer, and removing the project leaves the folder and the chat. With a folder,
screenshots are saved there.
"""

import json
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import codex_acp, projects
from mehteran.chat import Turn
from mehteran.engine import Engine
from mehteran.request import Request
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory() as tmp:
    home, root = Path(tmp) / "home", Path(tmp).resolve() / "Projects"
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    projects.vscode = lambda: "/bin/code"
    codex_acp.ready = lambda: False  # whatever is installed on this computer
    opened = []
    projects.subprocess = type("P", (), {"DEVNULL": None, "Popen": staticmethod(lambda argv, **k: opened.append(argv))})
    folder = root / "davul-kitabi"
    (Path(tmp) / "Old songs" / "Marches").mkdir(parents=True)
    (Path(tmp) / "Old songs" / "list.txt").write_text("x", encoding="utf-8")

    def call(where, turn, prompt, about, stem, **more):  # the fake tools change no files
        if "Bring docs/status.md" in prompt.rsplit("chapter", 1)[-1]:
            (folder / "docs" / "status.md").write_text("# Status\n\n## Now\n\nThe first chapter is written.\n", encoding="utf-8")
        elif "BOTH" in prompt.rsplit("chapter", 1)[-1]:  # a second chat, in its copy, and the first one in the folder
            (folder / "chapter-1.md").write_text("# The drum\n\nIt is very loud.\n", encoding="utf-8")
            (Path(turn.place) / "chapter-1.md").write_text("# The drum\n\nIt is quiet.\n", encoding="utf-8")
            (Path(turn.place) / "horn.md").write_text("# The horn\n", encoding="utf-8")
            time.sleep(2)
        elif "change" in prompt:
            (folder / "chapter-1.md").write_text("# The drum\n\nIt is loud.\n", encoding="utf-8")
            rules = folder / "AGENTS.md"
            rules.write_text(rules.read_text(encoding="utf-8").replace("- Write the rules", "- Never use a dash. Write the rules"), encoding="utf-8")
        turn.stream.write_text("I wrote the first chapter.", encoding="utf-8")
        turn.result.write_text(json.dumps({"session": "s1", "tools": ["Write"]}), encoding="utf-8")
        return "I wrote the first chapter."
    app.chats._call = call

    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_context(locale="en-US", viewport={"width": 1280, "height": 860}).new_page()
            page.set_default_timeout(10000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))

            def shot(name):
                if SHOTS:
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(SHOTS / f"projects-{name}.png"))

            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.get_by_role("button", name="New project").click()

            # an existing folder is picked, not typed: it names the project, and gets no files unless the user asks
            page.get_by_label("An existing folder").check()
            assert page.locator("#project-folder").is_visible() and not page.locator("#project-root").is_visible()
            assert not page.locator("#project-docs").is_checked()
            picker, at = page.locator("#folder-dialog"), page.locator("#folder-path")
            page.locator("#project-folder").click()
            picker.get_by_role("button", name="Home", exact=True).wait_for()
            at.fill(str(root.parent))
            at.press("Enter")
            picker.get_by_role("button", name="Old songs").click()
            picker.get_by_role("button", name="Choose “Old songs”").wait_for()
            assert picker.locator(".folder-row").all_inner_texts() == ["Marches"]  # folders only, no files
            shot("picker")
            picker.locator(".folder-row").press("Enter")  # by keyboard too
            picker.get_by_text("There are no folders in here").wait_for()
            picker.get_by_role("button", name="One folder up").click()
            picker.get_by_role("button", name="Choose “Old songs”").click()
            assert not picker.is_visible() and page.locator("#confirm-dialog").is_visible()
            page.locator("#project-folder-path").get_by_text(str(root.parent / "Old songs"), exact=True).wait_for()
            assert page.locator("#project-name").input_value() == "Old songs"

            # Escape closes only the picker, and the choice stays
            page.locator("#project-folder").click()
            picker.get_by_role("button", name="Choose “Old songs”").wait_for()
            page.keyboard.press("Escape")
            assert not picker.is_visible() and page.locator("#confirm-dialog").is_visible()
            assert page.locator("#project-folder-path").inner_text().endswith("Old songs")

            # a new folder: its name comes from the project's name, its place is picked, also one that is made there
            page.get_by_label("A new folder").check()
            page.locator("#project-name").fill("Davul Kitabı")
            page.locator("#project-root").click()
            picker.locator(".folder-choose:enabled").wait_for()
            at.fill(str(root.parent / "none"))
            at.press("Enter")
            picker.get_by_text("The nearest one is shown").wait_for()
            assert at.input_value() == str(root.parent)
            picker.get_by_role("button", name="New folder").click()
            page.locator("#folder-new-name").fill("a/b")
            page.locator("#folder-new-name").press("Enter")
            picker.get_by_text("without these characters").wait_for()
            page.locator("#folder-new-name").fill("Projects")
            page.locator("#folder-new-name").press("Enter")
            picker.get_by_role("button", name="Choose “Projects”").click()
            page.get_by_text(f"This folder will be created: {folder}", exact=True).wait_for()
            assert root.is_dir()
            page.locator("#project-purpose").fill("A book on drums")
            shot("new")
            page.get_by_role("button", name="Create the project").click()

            # its start page
            page.locator(".project-start").wait_for()
            assert (folder / "docs" / "status.md").is_file()
            assert page.locator(".project-start h2").inner_text().strip() == "Davul Kitabı"
            page.locator(".project-start").get_by_role("button", name="Rules (AGENTS.md)").click()
            # what the project's memory has; the rules are prepared with a request that the user sends
            assert page.locator(".project-memory").inner_text() == "No rules yet · No status yet"
            prepare = page.get_by_role("button", name="Prepare the rules")
            prepare.click()
            prepare.click()
            assert page.locator("#chat-input").input_value().count("Prepare the AGENTS.md") == 1
            page.locator("#chat-input").fill("")
            assert page.locator(".chat-mode-select option:checked").inner_text() == "Accept edits"
            assert page.locator(".chat-pill.project-closed").count() == 0  # a new project allows commands, each with a question
            shot("start")

            # a new chat of the project; an unsent text stays with the project
            page.locator("#chat-input").fill("change the first chapter")
            page.locator("#chat-new").click()
            page.locator(".project-start").wait_for(state="detached")
            assert page.locator("#chat-input").input_value() == ""
            page.locator(".project-row .chat-row-open").click()
            page.locator(".project-start").wait_for()
            assert page.locator("#chat-input").input_value() == "change the first chapter"
            page.keyboard.press("Enter")
            card = page.locator(".chat-changes")
            card.wait_for()
            assert page.locator(".chat-row.in-project").count() == 1
            assert card.locator(".change-path").all_inner_texts() == ["AGENTS.md", "chapter-1.md"]
            assert "Every chat of this project" in card.inner_text()
            card.locator(".change-open").nth(1).click()
            card.locator(".change-diff .add").first.wait_for()
            assert "+# The drum" in card.locator(".change-diff .add").all_inner_texts()
            card.get_by_role("button", name="Open in VS Code: chapter-1.md").click()
            shot("changes")

            # undo names the files; then they are gone, and can come back
            card.get_by_role("button", name="Undo").click()
            dialog = page.locator("#confirm-dialog")
            dialog.get_by_text("AGENTS.md, chapter-1.md").wait_for()
            shot("undo")
            dialog.get_by_role("button", name="Undo").click()
            page.locator(".chat-changes.undone").wait_for()
            assert not (folder / "chapter-1.md").exists()
            assert "Never use a dash" not in (folder / "AGENTS.md").read_text(encoding="utf-8")
            page.get_by_role("button", name="Do it again").click()
            dialog.get_by_role("button", name="Do it again").click()
            page.locator(".chat-changes:not(.undone)").wait_for()
            assert (folder / "chapter-1.md").is_file()

            # "Update the status" sends its request; what stands in the field stays, and the button goes with the next reply
            page.locator("#chat-input").fill("A draft")
            card.get_by_role("button", name="Update the status").click()
            page.locator(".chat-changes").nth(1).wait_for()
            assert "Bring docs/status.md up to date" in page.locator(".chat-msg.user").nth(1).inner_text()
            assert page.locator("#chat-input").input_value() == "A draft"
            assert page.locator(".chat-changes").nth(1).locator(".change-path").all_inner_texts() == ["docs/status.md"]
            assert page.locator(".change-status:visible").count() == 0
            page.locator("#chat-input").fill("")
            page.locator(".project-chip").click()
            page.locator(".project-memory", has_text="The rules are written · Status changed today").wait_for()
            assert page.get_by_role("button", name="Prepare the rules").count() == 0
            shot("memory")
            page.locator(".chat-row.in-project .chat-row-open").click()

            # a tool that cannot open the folder says so
            page.locator("#chat-head-pick .chat-pick-btn").click()
            page.locator(".chat-pick-sec", has_text="Codex").locator(".chat-pick-opt").first.click()
            page.get_by_text("needs a small add-on to open the project files").wait_for()

            # "Auto" is in the list before the project allows it. In a project whose commands are off it opens the settings
            projects.update(home, projects.load(home)["projects"][0]["id"], {"commands": ""})
            page.reload()
            mode = page.locator(".chat-mode-select")
            mode.wait_for()
            before = mode.input_value()
            assert before != "auto"
            page.locator("#chat-input").fill("my draft")
            mode.select_option("auto")
            unasked = page.get_by_label("Run commands without asking")
            unasked.wait_for()
            assert not unasked.is_checked()  # the user ticks it
            assert page.locator("#project-access").input_value() == "run"
            dialog.get_by_role("button", name="Cancel").click()
            assert mode.input_value() == before
            assert projects.load(home)["projects"][0]["commands"] == ""
            # where the project runs commands, choosing it is enough. A note says once what it means
            projects.update(home, projects.load(home)["projects"][0]["id"], {"commands": "ask"})
            page.reload()
            mode.wait_for()
            page.locator("#chat-input").fill("my draft")
            mode.select_option("auto")
            page.locator('.chat-mode[data-mode="auto"]').wait_for()
            assert page.locator("#project-access").count() == 0
            note = page.locator(".chat-auto-warn")
            shot("auto-once")
            note.get_by_role("button", name="Got it").click()
            assert note.is_hidden()
            assert mode.input_value() == "auto" and page.locator("#chat-input").input_value() == "my draft"
            assert projects.load(home)["projects"][0]["commands"] == "auto"
            shot("auto")
            # the command "/auto" does the same
            projects.update(home, projects.load(home)["projects"][0]["id"], {"commands": "ask"})
            page.reload()
            page.locator('.chat-mode[data-mode="accept"]').wait_for()
            page.locator("#chat-input").fill("/auto")
            page.keyboard.press("Enter")
            page.locator('.chat-mode[data-mode="auto"]').wait_for()
            assert projects.load(home)["projects"][0]["commands"] == "auto"
            page.locator("#chat-input").fill("")

            # the project's rights narrow the chat
            page.reload()
            page.locator('.chat-mode[data-mode="accept"]').wait_for()
            page.locator(".chat-row.in-project.active").wait_for()  # its project is open in the list
            assert page.locator(".chat-list-note").count() == 0
            page.locator(".project-row").hover()
            page.get_by_role("button", name="Project settings: Davul Kitabı").click()
            page.locator("#project-access").select_option("read")
            assert page.get_by_label("Models may read the project's other chats").is_checked()
            page.get_by_label("Models may read the project's other chats").uncheck()
            assert page.get_by_label("Models may search the project's documents").is_checked()
            page.get_by_label("Models may search the project's documents").uncheck()
            assert page.get_by_label("Models may use the map of the code").is_checked()
            page.get_by_label("Models may use the map of the code").uncheck()
            shot("settings")
            dialog.get_by_role("button", name="Save").click()
            page.locator('.chat-mode[data-mode="read"]').wait_for()
            assert "Accept edits" not in mode.locator("option").all_inner_texts()
            assert projects.load(home)["projects"][0]["shared_chats"] is False
            assert projects.load(home)["projects"][0]["search_documents"] is False
            assert projects.load(home)["projects"][0]["code_map"] is False

            # another chat changes files in the folder: the message waits, and goes when that one ends, also while a third
            # chat is on the screen. It can be taken out of the queue
            own = projects.load(home)["projects"][0]["id"]
            projects.update(home, own, {"access": "edit", "commands": "ask"})
            first_chat = page.locator(".chat-row.in-project").get_attribute("data-id")
            field, waits = page.locator("#chat-input"), page.locator(".chat-queue li")
            other_turn = Turn("0" * 12, 1, "claude", Path(tmp) / "other", Request())
            other_turn.where, other_turn.edits = str(folder.resolve().parent), True  # one that holds the folder: no copy helps there
            app.chats.turns["0" * 12] = other_turn
            page.goto(f"http://127.0.0.1:{port}/#chat/project/{own}")
            page.reload()
            page.locator(".project-start").wait_for()
            for text in ("look at the drum", "and at the horn", "taken out"):
                field.fill(text)
                field.press("Enter")
                waits.filter(has_text=text).wait_for()
            waits.first.get_by_text("waits for another chat").wait_for()
            shot("folder-waits")
            made = page.evaluate("chat.id")
            assert made and field.input_value() == "" and page.locator(".chat-msg.user").count() == 0
            waits.filter(has_text="taken out").get_by_role("button", name="Remove").click()
            page.wait_for_timeout(3500)  # a new try, refused again
            assert waits.count() == 2 and app.chats.messages(made) == []
            page.goto(f"http://127.0.0.1:{port}/#chat/{first_chat}")
            page.locator(".chat-msg.user").first.wait_for()
            assert page.locator(".chat-queue").is_hidden()
            del app.chats.turns["0" * 12]
            end = time.time() + 10
            while len(app.chats.messages(made)) < 2 and time.time() < end:
                page.wait_for_timeout(100)
            assert [m["text"] for m in app.chats.messages(made) if m["role"] == "user"] == ["look at the drum\n\nand at the horn"]
            page.goto(f"http://127.0.0.1:{port}/#chat/{made}")
            page.locator(".chat-msg.assistant").wait_for()
            assert page.locator(".chat-queue").is_hidden()
            # the chat on the screen shows its reply by itself
            app.chats.turns["0" * 12] = other_turn
            field.fill("once more")
            field.press("Enter")
            waits.first.wait_for()
            del app.chats.turns["0" * 12]
            page.locator(".chat-msg.assistant").nth(1).wait_for()
            assert page.locator(".chat-queue").is_hidden()
            # "Try again" and "Edit" wait too: one of them at a time, before a message that was written later
            app.chats.turns["0" * 12] = other_turn
            page.get_by_role("button", name="Try again with").click()
            page.locator(".chat-retry-pick").get_by_role("button", name="Try again", exact=True).click()
            waits.filter(has_text="↻ once more").get_by_text("waits for another chat").wait_for()
            assert "Another chat" not in page.locator("#toast").text_content()
            field.fill("and then this")
            field.press("Enter")
            waits.filter(has_text="and then this").wait_for()
            page.locator(".chat-msg.user").last.hover()
            page.locator(".chat-edit:visible").click()
            page.locator(".chat-edit-text").fill("once more, edited")
            page.locator(".chat-edit-text").press("Enter")
            waits.filter(has_text="↻ once more, edited").wait_for()
            page.locator(".chat-edit-box").wait_for(state="detached")
            assert ["edited" in text for text in waits.locator(".chat-queued-text").all_inner_texts()] == [True, False]
            shot("retry-waits")
            page.wait_for_timeout(3500)  # a new try, refused again
            assert waits.count() == 2 and len(app.chats.messages(made)) == 4
            del app.chats.turns["0" * 12]
            page.locator(".chat-msg.assistant").nth(2).wait_for()
            end = time.time() + 10
            while (app.chats.busy(made) or len(app.chats.messages(made)) < 6) and time.time() < end:
                page.wait_for_timeout(100)
            assert [m["text"] for m in app.chats.messages(made) if m["role"] == "user"][1:] == ["once more, edited", "and then this"]
            assert page.locator(".chat-msg.user").count() == 3 and page.locator(".chat-queue").is_hidden()
            # a retry that waits goes away when the user tries again and that one is taken at once: one answer, not two
            again = page.locator(".chat-retry-pick").get_by_role("button", name="Try again", exact=True)
            app.chats.turns["0" * 12] = other_turn
            page.get_by_role("button", name="Try again with").click()
            again.click()
            waits.filter(has_text="↻ and then this").wait_for()
            page.get_by_role("button", name="Try again with").click()
            last = app.chats.messages(made)[-1]["id"]
            del app.chats.turns["0" * 12]
            again.click()
            page.wait_for_timeout(4500)
            assert page.locator(".chat-queue").is_hidden()
            assert [m["id"] for m in app.chats.messages(made)][-1] == last + 1, app.chats.messages(made)
            app.chats.delete(made)
            # another chat changes files in this very folder: the message does not wait, it works in a copy
            other_turn.where = str(folder.resolve())
            app.chats.turns["0" * 12] = other_turn
            page.goto(f"http://127.0.0.1:{port}/#chat/project/{own}")
            page.reload()
            page.locator(".project-start").wait_for()
            (folder / "chapter-1.md").write_text("# The drum\n\nIt is loud.\n", encoding="utf-8")
            field.fill("chapter: BOTH")
            field.press("Enter")
            page.locator(".streaming .chat-apart").wait_for()
            shot("apart-running")
            reply = page.locator(".chat-msg.assistant:not(.streaming)")
            reply.wait_for()
            assert page.locator(".chat-queue").is_hidden() and reply.locator(".chat-apart").count() == 1
            assert reply.locator(".chat-changes .change-path").all_inner_texts() == ["horn.md"]
            reply.locator(".chat-task-left summary").click()
            assert "+It is quiet." in reply.locator(".chat-task-left .change-diff .add").all_inner_texts()
            assert reply.locator(".chat-made a[download='chapter-1.md']").count() == 1
            shot("apart-left")
            assert (folder / "chapter-1.md").read_text(encoding="utf-8").endswith("very loud.\n") and (folder / "horn.md").is_file()
            del app.chats.turns["0" * 12]
            app.chats.delete(page.evaluate("chat.id"))
            page.goto(f"http://127.0.0.1:{port}/#chat/{first_chat}")
            page.reload()

            # removed from the list: the folder and the chat stay
            page.locator(".project-row").hover()
            page.get_by_role("button", name="Project settings: Davul Kitabı").click()
            dialog.get_by_role("button", name="Remove from the list").click()
            dialog.get_by_text("stay on your computer").wait_for()
            dialog.get_by_role("button", name="Remove from the list").click()
            page.locator(".project-row").wait_for(state="detached")
            assert page.locator(".chat-row[data-id]").count() == 1
            assert (folder / "chapter-1.md").is_file()
            assert opened == [["/bin/code", str(folder), "-g", f"{folder / 'AGENTS.md'}:1"],
                              ["/bin/code", str(folder), "-g", f"{folder / 'chapter-1.md'}:1"]], opened

            # a project that was made in another tab opens too, and not a plain chat in its place
            other = projects.create(home, "Songs", folder=str(Path(tmp) / "Old songs"), docs=False)
            page.goto(f"http://127.0.0.1:{port}/#chat/project/{other['id']}")
            page.locator(".project-start h2", has_text="Songs").wait_for()
            projects.remove(home, other["id"])

            # a plain chat that may read a folder asks for it at once; the results of a run too. Both pick, none types
            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.locator("#chat-head-pick .chat-pick").wait_for()
            page.locator(".chat-mode-select").select_option("read")
            picker.locator(".folder-choose:enabled").wait_for()
            at.fill(str(folder))
            picker.locator(".folder-choose").click()  # a pasted path, without Enter
            page.locator("#chat-folder-path").get_by_text(str(folder), exact=True).wait_for()
            shot("chat-folder")
            page.locator(".chat-mode-select").select_option("auto")
            page.locator('.chat-mode[data-mode="auto"]').wait_for()
            assert page.locator(".chat-auto-warn").is_hidden()  # read once is enough, in every chat
            page.goto(f"http://127.0.0.1:{port}/#workflows/builtin/writing-polish/run")
            page.locator(".run-models > summary").click()
            page.locator("#out-on").check()
            picker.locator(".folder-choose:enabled").wait_for()
            at.fill(str(folder))
            picker.locator(".folder-choose").click()
            page.locator("#out-dir-path").get_by_text(str(folder), exact=True).wait_for()
            shot("run-folder")
            assert errors == [], errors
            browser.close()
        server.shutdown()
print("ok")
