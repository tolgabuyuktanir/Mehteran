"""Run with Playwright and local Chrome: python tests/mehteran_handover_browser.py [screenshot folder].

A usage limit in the middle of a reply, in the page: the line that says who took over, while the reply is written and after it; the text and
the steps of the first model, folded; one undo for the files of both; a step that may have taken effect, which nobody takes over; a task of
a team; and the setting for a model that was chosen by name. The tools are the script of test_mehteran_handover.py, run as real processes.
"""

import json
import os
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran import codex_acp, projects, providers, team, web
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools
from tests.test_mehteran_handover import TOOL

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
ORDER = ["claude/opus", "codex", "antigravity"]
HALF = "The price list had **two** mistakes. I corrected the rate and"
WHOLE = "The price list is correct now. The rate was corrected before me; I also corrected the rounding."

with TemporaryDirectory() as tmp:
    home, root, tool = Path(tmp) / "home", Path(tmp).resolve() / "Projects", Path(tmp) / "tool.py"
    root.mkdir()
    tool.write_text(TOOL, encoding="utf-8")
    os.environ["MEHTERAN_FAKE_PROMPTS"] = str(Path(tmp) / "prompts")
    os.environ["MEHTERAN_HOME"] = str(home)
    codex_acp.ready = lambda: True  # whatever is installed on this computer
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    for provider, name in (("claude", "one"), ("codex", "two"), ("antigravity", "three")):
        engine.provider_cfg["providers"][provider] = {"adapter": "claude", "program": [sys.executable, str(tool), name], "concurrency": 1}
    engine.choose = lambda request, kind: ([name for name in ORDER if not engine.refusal(request, name)], {})
    engine.known_limits = lambda exclude=None: {}  # each message of this test meets the limit again
    team.roster = lambda engine, request: [{"name": n, "label": n, "note": "", "local": False} for n in ORDER]
    facts, names = web._provider_facts, {"codex": "Codex CLI", "antigravity": "Antigravity CLI"}  # all three run the adapter of Claude Code here
    web._provider_facts = lambda name, spec: {**facts(name, spec), **({"label": names[name]} if name in names else {})}
    app = App(engine)
    project = projects.create(home, "Prices", root=str(root), directory="prices", model="auto")
    folder = Path(project["folder"])
    (folder / "prices.txt").write_text("start\n")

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
                    page.screenshot(path=str(SHOTS / f"handover-{name}.png"))

            def send(*lines):
                before = page.locator(".chat-msg.assistant:not(.streaming)").count()
                page.locator("#chat-input").fill("\n".join(lines))
                page.keyboard.press("Enter")
                return page.locator(".chat-msg.assistant:not(.streaming)").nth(before)

            def new_chat():  # the script does every line of its prompt, so each part has a chat of its own
                page.goto("about:blank")
                page.goto(f"http://127.0.0.1:{port}/#chat/project/{project['id']}")
                page.locator("#chat-input").wait_for()

            new_chat()
            # while the reply is written: the line comes, and the text begins again with the new model
            done = send("@one STEP Read|prices.txt|done", "@one STEP Bash|python check.py|done", f"@one SAY {HALF}", "@one WRITE prices.txt one", "@one SLEEP 2.5", "@one LIMIT",
                        "@two SAY The price list is", "@two WRITE prices.txt two", "@two SLEEP 3", f"@two SAY {WHOLE}")
            running = page.locator(".chat-msg.streaming")
            running.get_by_text("two mistakes").wait_for()
            tail = running.locator(".chat-step-tail")  # the end of the command's output
            tail.wait_for(state="attached")
            assert tail.text_content() == "fine"
            if SHOTS:
                running.locator("details:has(.chat-step-tail) > summary").first.click()
                shot("steps")
            line = running.locator(".chat-handover")
            line.wait_for()
            assert "reached its usage limit after" in line.inner_text() and "took over and went on from there" in line.inner_text(), line.inner_text()
            running.get_by_text("The price list is", exact=True).wait_for()
            assert "two mistakes" not in running.locator(".chat-md").last.inner_text()
            assert "took over" in page.locator("#chat-live").text_content()
            shot("live")

            # after it: folded, with what the first model did
            done.wait_for()
            fold = done.locator("details.chat-handover")
            assert not fold.evaluate("el => el.open") and WHOLE in done.inner_text() and "two mistakes" not in done.inner_text()
            assert done.inner_text().startswith("Codex CLI"), done.inner_text()
            fold.locator("summary").click()
            assert "two mistakes" in fold.inner_text()
            assert [" ".join(step.split()) for step in fold.locator(".chat-step").all_inner_texts()] == ["✓ Read prices.txt", "✓ Bash python check.py"]
            assert fold.locator(".chat-handover-files").inner_text() == "Changed files: prices.txt"
            shot("done")
            assert (folder / "prices.txt").read_text() == "start\none\ntwo\n"
            done.locator(".chat-changes").get_by_role("button", name="Undo").click()
            page.locator("dialog[open]").get_by_role("button", name="Undo").click()
            page.locator(".chat-changes.undone").wait_for()
            assert (folder / "prices.txt").read_text() == "start\n"

            # a step that may have taken effect: nobody takes over, and the step is named as text
            new_chat()
            done = send("@one STEP Bash|npm publish <b>now</b>|", "@one LIMIT", "@two SAY Not me.")
            done.wait_for()
            note = done.locator(".chat-unsure")
            assert "Bash: npm publish <b>now</b>" in note.inner_text() and done.locator(".chat-handover").count() == 0
            assert "Not me." not in done.inner_text()
            shot("unsure")

            # a task of a team
            new_chat()
            page.get_by_role("button", name="Add files and more").click()
            page.get_by_role("menuitemcheckbox", name="Team").click()
            tasks = [{"model": "codex", "title": "Check the rounding", "files": "read", "task": "@two STEP Read|prices.txt|done\n@two SAY Line 1 is right.\n@two LIMIT\n@three SAY All lines are right."}]
            done = send("@one GIVE " + json.dumps(tasks))
            done.wait_for()
            if not done.locator(".chat-team-sum").evaluate("el => el.open"):
                done.locator(".chat-team-sum > summary").click()
            task = done.locator('[data-task="1"]')
            line = task.locator(".chat-handover > summary").inner_text()
            assert line.startswith("Codex CLI") and "Antigravity CLI took over" in line, line
            task.locator(".chat-handover > summary").click()
            assert "Line 1 is right." in task.locator(".chat-handover").inner_text()
            task.locator(".chat-handover").scroll_into_view_if_needed()
            shot("task")
            page.emulate_media(color_scheme="dark")
            shot("task-dark")
            page.set_viewport_size({"width": 390, "height": 800})
            page.wait_for_timeout(200)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "wider than the screen"
            task.locator(".chat-handover").scroll_into_view_if_needed()
            shot("task-390")
            page.set_viewport_size({"width": 1180, "height": 900})
            page.emulate_media(color_scheme="light")

            # a plan that another lead wrote says so too
            conv = app.chats.create()["id"]
            plan = {"mode": "team", "note": "One look.", "tasks": [{"id": "a", "title": "Look", "model": "antigravity", "instruction": "Look.", "needs": []}]}
            app.chats.send(conv, "@one SLEEP 1\n@one LIMIT\n@two SAY " + json.dumps(plan), "auto", team_mode=True)
            page.goto(f"http://127.0.0.1:{port}/#chat/{conv}")
            page.locator(".chat-plan").wait_for()
            assert "Codex CLI took over" in page.locator(".chat-msg.assistant .chat-handover").inner_text()
            shot("plan")

            # the setting for a model that was chosen by name
            assert providers.read_settings(home)["handover"] is False
            page.goto(f"http://127.0.0.1:{port}/#setup/workflows")
            box = page.get_by_label("Hand over in a chat also when I chose the model by name")
            box.wait_for()
            assert not box.is_checked()
            with page.expect_response(lambda r: r.url.endswith("/api/providers") and r.request.method == "PUT"):
                box.check()
            assert providers.read_settings(home)["handover"] is True
            box.scroll_into_view_if_needed()
            shot("setting")
            assert not errors, errors
            browser.close()
print("handover browser: ok")
