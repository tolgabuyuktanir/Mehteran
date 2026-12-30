"""Run with Playwright and local Chrome: python tests/mehteran_codex_acp_browser.py [screenshot folder].

Codex cannot open a project's files until Codex ACP is installed: the composer says so and installs it, a failed install
can be tried again, and then the next message goes to Codex with the project's folder. A chat without a project offers it
in the menu, and Setup lists it. The install and the model call are fakes.
"""

import json
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import codex_acp, projects
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory() as tmp:
    home, root = Path(tmp) / "home", Path(tmp).resolve() / "Projects"
    root.mkdir()
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    project = projects.create(home, "Drum book", root=str(root), directory="drum-book", model="codex")
    have, jobs, fails, asked = set(), {}, {"codex-acp"}, []

    def install(key, args):  # ends a moment later: failed at first, then installed
        jobs[f"local:{key}"] = time.monotonic() + 1.2
        return {"message": "Installing"}

    def info(key):
        if key not in jobs:
            return None
        running = time.monotonic() < jobs[key]
        if not running and "codex-acp" not in fails:
            have.add("codex-acp")
        return {"running": running, "code": None if running else int(bool(fails)), "log": "npm error"}

    def call(where, turn, prompt, about, stem, **more):
        asked.append((turn.model, about["access"], about["folder"]))
        turn.stream.write_text("Done.", encoding="utf-8")
        turn.result.write_text(json.dumps({"session": "s1", "tools": ["edit"]}), encoding="utf-8")
        return "Done."
    app.chats._call = call
    status = codex_acp.status

    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(app, "_local_job", install), mock.patch.object(app.jobs, "info", info), \
            mock.patch.object(codex_acp, "ready", lambda: "codex-acp" in have), \
            mock.patch.object(codex_acp, "status", lambda: {**status(), "installed": "codex-acp" in have, "node": "/usr/bin/node"}):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_context(locale="en-US", viewport={"width": 390, "height": 800}).new_page()
            page.set_default_timeout(10000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))

            def shot(name):
                if SHOTS:
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(SHOTS / f"codex-acp-{name}.png"))

            conv = app.chats.create(project=project["id"], model="codex")
            page.goto(f"http://127.0.0.1:{port}/#chat/{conv['id']}")
            page.get_by_text("needs a small add-on to open the project files").wait_for()
            shot("needed")
            addon, dialog = page.locator("#chat-addon"), page.locator("#confirm-dialog")
            addon.click()
            dialog.get_by_text(f"Codex ACP {codex_acp.VERSION}").wait_for()
            shot("ask")
            dialog.get_by_role("button", name="Cancel").click()
            assert not jobs
            addon.click()
            dialog.get_by_role("button", name="Install").click()
            page.get_by_text("Installing…").first.wait_for()
            page.get_by_text("The installation did not finish.").first.wait_for()
            assert addon.is_enabled() and addon.inner_text() == "Install"

            fails.clear()
            addon.click()
            dialog.get_by_role("button", name="Install").click()
            page.locator('#chat-composer .chat-mode[data-mode="accept"]').wait_for()
            assert not addon.is_visible() and not page.get_by_text("needs a small add-on").is_visible()
            page.locator("#chat-composer textarea").fill("Write the first chapter.")
            page.locator("#chat-composer textarea").press("Enter")
            page.get_by_text("Done.").first.wait_for()
            assert asked == [("codex", "edit", str(root / "drum-book"))], asked
            shot("ready")

            # where the project allows no commands Codex only reads, for it runs some without a question; the page says why
            projects.update(home, project["id"], {"commands": ""})
            page.reload()
            page.locator('#chat-composer .chat-mode[data-mode="read"]').wait_for()
            assert "Accept edits" not in page.locator(".chat-mode-select option").all_inner_texts()
            page.locator(".chat-pill", has_text="Commands are off in this project").wait_for()
            shot("commands-off")

            have.clear()
            jobs.clear()
            plain = app.chats.create(model="codex")  # without a project: nothing is said until the menu is opened
            page.goto(f"http://127.0.0.1:{port}/#chat/{plain['id']}")
            page.locator("#chat-composer textarea").wait_for()
            page.wait_for_function("() => chat.accessTool && chat.accessTool.codex")
            assert not addon.is_visible()
            page.get_by_role("button", name="More", exact=False).last.click()
            page.get_by_role("menuitem", name="Let Codex work in a folder…").click()
            dialog.get_by_text("Codex ACP").first.wait_for()
            dialog.get_by_role("button", name="Cancel").click()

            page.goto(f"http://127.0.0.1:{port}/#setup/tools")
            page.get_by_text("Codex in your folders").first.wait_for()
            shot("setup")
            assert not errors, errors
            browser.close()
print("ok")
