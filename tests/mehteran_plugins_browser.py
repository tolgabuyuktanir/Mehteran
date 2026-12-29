"""Run with Playwright and local Chrome: python tests/mehteran_plugins_browser.py [screenshot folder].

The plugins: a directory is searched, a plugin is read and installed with a skill and a program of its own, a server that needs a
value says so and is connected later, and all of it is removed together. Nothing is downloaded: the directory is a folder.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import connections, plugins, skills
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools
from tests.test_mehteran_plugins import parts

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    home, theirs = Path(tmp) / "home", Path(tmp) / "theirs"
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    listed = [{"name": "report-kit", "source": "./plugins/report-kit", "description": "Weekly reports.", "category": "productivity"}] + [
        {"name": f"plugin-{n}", "source": "./plugins/report-kit", "description": "Another one, for reports too." if n == 5 else "Another one."} for n in range(100)]
    files = {f"plugins/report-kit/{rel}": text for rel, text in parts(home).items()} | {".claude-plugin/marketplace.json": json.dumps({"name": "The list", "plugins": listed})}
    for rel, text in files.items():
        (theirs / rel).parent.mkdir(parents=True, exist_ok=True)
        (theirs / rel).write_text(text, encoding="utf-8")
    plugins.DIRECTORY = str(theirs)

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
                    page.screenshot(path=str(SHOTS / f"plugins-{name}.png"))

            page.goto(f"http://127.0.0.1:{port}/#setup/plugins")
            part, dialog = page.locator("#plugins"), page.locator("#confirm-dialog")
            part.get_by_role("button", name="Look inside: Plugin directory", exact=True).click()
            dialog.get_by_text("60 of 101 shown").wait_for()
            dialog.get_by_label("Search").fill("report")
            dialog.get_by_text("2 of 2 shown").wait_for()
            assert dialog.locator("[data-listed]").first.get_attribute("data-listed") == "report-kit"  # its name fits, not only its text
            shot("directory")
            dialog.locator('[data-listed="report-kit"]').click()
            dialog.get_by_role("button", name="Look inside").click()

            # what it has, before anything is kept
            notes, far = dialog.locator('[data-server="notes"]'), dialog.locator('[data-server="far"]')
            notes.wait_for()
            assert notes.get_by_text("runs a program on this computer").count() == 1
            assert notes.get_by_text("PIN=${user_config.pin}").count() == 1
            assert dialog.locator('[data-server="socket"] input').is_disabled()
            assert dialog.get_by_text("Left out, because they work only in their own tool: hooks", exact=True).count() == 1
            dialog.get_by_text("Files that its program uses").click()
            dialog.locator('[data-file="server.py"] summary').click()
            dialog.get_by_text("notes_read").first.wait_for()
            shot("found")
            skill = dialog.locator('[data-found="weekly-report"]')
            skill.locator("summary").first.click()
            skill.locator('[data-file="references/tone.md"] summary').click()
            skill.get_by_text("Be short.").wait_for()
            dialog.locator('[data-found="send"] input').uncheck()
            far.locator("input[type=checkbox]").uncheck()
            assert not far.get_by_label("FAR_TOKEN").is_visible()
            assert notes.get_by_label("PIN").get_attribute("type") == "password"
            assert not skills.load(home) and not plugins.listing(home)["plugins"]
            dialog.get_by_role("button", name="Install").click()  # without the value that it needs

            card = part.locator('[data-plugin="report-kit"]')
            card.get_by_text('Fill in "Team".').wait_for()
            assert not dialog.is_visible() and [s["name"] for s in skills.load(home)] == ["weekly-report"]
            shot("installed")
            card.get_by_role("button", name="Connect: notes").click()
            dialog.get_by_label("Team").fill("Blue")
            dialog.get_by_role("button", name="Connect").click()
            card.get_by_text("connected as notes").wait_for()
            assert [c["plugin"] for c in connections.load(home)] == ["report-kit"]
            assert card.get_by_text('Fill in "Team".').count() == 0
            shot("connected")

            page.goto(f"http://127.0.0.1:{port}/#setup/connections")
            page.locator("#connections").get_by_text("from the plugin report-kit").wait_for()
            page.set_viewport_size({"width": 390, "height": 800})
            page.goto(f"http://127.0.0.1:{port}/#setup/plugins")
            card.wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "the page scrolls sideways"
            shot("narrow")
            card.get_by_role("button", name="Remove: Report kit").click()
            dialog.get_by_role("button", name="Remove").click()
            card.wait_for(state="detached")
            assert not skills.load(home) and not connections.load(home)
            assert not errors, errors
            browser.close()
        server.shutdown()
print("plugins browser: ok")
