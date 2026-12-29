"""Run with Playwright and local Chrome: python tests/mehteran_skills_browser.py [screenshot folder].

The skills: a folder is looked into, the instructions are read before one is added, the user writes one and changes it, gives it to
a message in a chat, switches it off and removes it. Nothing is downloaded: the repository on GitHub is a fake.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import skills
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools
from tests.test_mehteran_skills import REPORT, archive

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    home = Path(tmp) / "home"
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    place = Path(tmp) / "agents" / "skills"
    (place / "tidy-notes").mkdir(parents=True)
    (place / "tidy-notes" / "SKILL.md").write_text("---\nname: tidy-notes\ndescription: Puts notes in order.\n---\nSort by date.", encoding="utf-8")
    skills.places = lambda: [{"path": str(place), "count": 1}]
    asked, prompts = [], []

    def download(*where):
        asked.append(where)
        return archive({"r-1/skills/weekly-report/SKILL.md": REPORT, "r-1/skills/weekly-report/scripts/make.py": "print(1)",
                        "r-1/skills/other/SKILL.md": REPORT.replace("weekly-report", "other"), "r-1/skills/broken/SKILL.md": "No head."})
    skills._download = download

    def call(where, turn, prompt, about, stem, **more):
        prompts.append(prompt)
        turn.result.write_text(json.dumps({"session": "s1", "tools": ["mcp__mehteran__read_skill"]}), encoding="utf-8")
        return "The report is ready."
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
                    page.screenshot(path=str(SHOTS / f"skills-{name}.png"))

            page.goto(f"http://127.0.0.1:{port}/#setup/skills")
            part, dialog = page.locator("#skills"), page.locator("#confirm-dialog")
            part.get_by_role("button", name="Look inside: On this computer").wait_for()
            shot("empty")

            # from GitHub: shown first, added when the user chose
            part.get_by_role("button", name="Look inside: GitHub").click()
            dialog.get_by_label("Address on GitHub").fill("https://evil.example/x/y")
            dialog.get_by_role("button", name="Look inside").click()
            dialog.get_by_text("Give an address such as").wait_for()
            dialog.get_by_label("Address on GitHub").fill("https://github.com/a/r/tree/main/skills")
            dialog.get_by_role("button", name="Look inside").click()
            found = dialog.locator('[data-found="weekly-report"]')
            found.wait_for()
            assert asked == [("a", "r", "main", "")]
            assert dialog.locator('[data-found="broken"] input').is_disabled()
            assert found.get_by_text("has scripts").count() == 1
            found.locator("summary").first.click()
            found.get_by_text("Three headings.").wait_for()
            found.locator('[data-file="scripts/make.py"] summary').click()  # every file that a model may read
            found.get_by_text("print(1)").wait_for()
            shot("found")
            dialog.get_by_role("button", name="Add the chosen ones").click()
            dialog.get_by_text("Choose at least one skill.").wait_for()
            assert not skills.load(home)
            found.locator("input").check()
            dialog.get_by_role("button", name="Add the chosen ones").click()
            card = part.locator('[data-skill="weekly-report"]')
            card.wait_for()
            assert not dialog.is_visible() and [s["name"] for s in skills.load(home)] == ["weekly-report"]
            card.locator("summary").first.click()
            card.get_by_text("Three headings.").wait_for()
            card.locator('[data-file="scripts/make.py"] summary').click()
            card.get_by_text("print(1)").wait_for()

            # the folder of another tool, already known
            part.get_by_role("button", name="Look inside: On this computer").click()
            dialog.locator('[data-found="tidy-notes"] input').wait_for()
            assert dialog.locator('[data-found="tidy-notes"] input').is_checked()  # the only one
            dialog.get_by_role("button", name="Add the chosen ones").click()
            part.locator('[data-skill="tidy-notes"]').wait_for()

            # an own one
            part.get_by_role("button", name="Write: Your own skill").click()
            dialog.get_by_label("Name", exact=True).fill("My Tone")
            dialog.get_by_label("When should a model use it?").fill("Every letter of mine")
            dialog.get_by_label("Instructions").fill("Be kind.")
            dialog.get_by_role("button", name="Save").click()
            dialog.get_by_text("small letters, digits and hyphens, at most").wait_for()
            dialog.get_by_label("Name", exact=True).fill("my-tone")
            shot("write")
            dialog.get_by_role("button", name="Save").click()
            part.get_by_role("button", name="Edit: my-tone").click()
            assert dialog.get_by_label("Instructions").input_value() == "Be kind."
            dialog.get_by_label("Instructions").fill("Be kind and short.")
            dialog.get_by_role("button", name="Save").click()
            dialog.wait_for(state="hidden")
            assert skills.detail(home, "my-tone")["text"] == "Be kind and short."
            part.locator('[data-skill="tidy-notes"]').get_by_label("Use in chats").uncheck()
            shot("list")

            # in a chat: the ones that are on; the chosen one goes with one message
            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.locator("#chat-input").wait_for()
            page.locator(".chat-plus").click()
            group = page.get_by_role("group", name="Skills")
            assert group.get_by_role("menuitemcheckbox").all_inner_texts() == ["my-tone", "weekly-report"]  # not the one that is off
            shot("menu")
            group.get_by_role("menuitemcheckbox", name="my-tone").click()
            page.locator(".chat-pill", has_text="my-tone").wait_for()
            page.locator("#chat-input").fill("Write to Ada.")
            page.locator("#chat-input").press("Enter")
            page.locator(".chat-msg.assistant:not(.streaming)").wait_for()
            assert "Be kind and short." in prompts[0] and "weekly-report: " in prompts[0]
            assert page.locator(".chat-pill", has_text="my-tone").count() == 0
            assert "my-tone" in page.locator(".chat-msg.user .chat-meta").inner_text()
            assert "Skills" in page.locator(".chat-used").inner_text()
            shot("chat")

            page.goto(f"http://127.0.0.1:{port}/#setup/skills")
            part.get_by_role("button", name="Remove: my-tone").click()
            dialog.get_by_role("button", name="Remove").click()
            part.locator('[data-skill="my-tone"]').wait_for(state="detached")
            assert "my-tone" not in [s["name"] for s in skills.load(home)]
            assert not errors, errors
            browser.close()
        server.shutdown()
print("skills browser: ok")
