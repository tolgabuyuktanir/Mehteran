"""Run with Playwright and local Chrome: python tests/mehteran_addons_browser.py [screenshot folder].

Skills, plugins and connections from the chat: a card under a reply opens the draft of a skill and a plugin, a pasted install command
opens its window without a model, and a server that wants a sign-in gets it in the browser. The lists, the services and the model are fakes.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import addons, connections, plugins, registry, skills
from mehteran.connections import Calls
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests import mehteran_signin_fake as fake
from tests.mehteran_support import adapter_cfg, ready_tools
from tests.test_mehteran_skills import REPORT, archive

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
MARKET = json.dumps({"plugins": [{"name": "report-kit", "source": "./kit", "description": "Weekly reports and a reviewer."},
                                 *({"name": f"pack-{n:02}", "source": "./gone", "description": "Queries a SQL database." if n % 2 else "Plans a trip."} for n in range(48))]})
FILES = {"r/.claude-plugin/marketplace.json": MARKET, "r/kit/skills/weekly-report/SKILL.md": REPORT,
         "r/kit/agents/reviewer.md": "---\nname: reviewer\ndescription: Reviews a text\n---\nBe strict.", "r/kit/rules/AGENTS.md": "Write short sentences."}

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    home = Path(tmp) / "home"
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    service = fake.serve()
    asked = []

    def call(where, turn, prompt, about, stem, **more):
        asked.append(prompt)
        calls = Calls.of(about["tools"]["list"])
        if len(asked) == 1:
            calls.call(addons.DRAFT, {"name": "meeting-notes", "description": "Writes the notes of a meeting", "text": "Decisions first, then tasks."})
        elif "Remove" in prompt:
            calls.call(addons.REMOVE, {"name": "meeting-notes"})
        else:
            assert "claude/report-kit" in calls.call(addons.FIND, {"words": "weekly reports"})[0]
            calls.call(addons.OFFER, {"id": "claude/report-kit"})
        turn.stream.write_text("Here it is.", encoding="utf-8")
        turn.result.write_text(json.dumps({"session": "s1", "tools": []}), encoding="utf-8")
        return "Here it is."
    app.chats._call = call

    def fetched(url, *more, **limits):
        one = {"server": {"name": "com.reports/mcp", "title": "Reports cloud", "description": "The reports of your team.", "version": "1.0.0", "remotes": [
            {"type": "streamable-http", "url": "https://mcp.reports.example/mcp", "headers": [{"name": "X-Team", "isRequired": True, "description": "The name of your team"}]}]},
            "_meta": {"io.modelcontextprotocol.registry/official": {"status": "active"}}}
        return MARKET.encode() if not url.startswith(registry.URL) else json.dumps({"servers": [one]} if "?" in url else one).encode()

    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(registry, "fetch", side_effect=fetched), \
            mock.patch.object(skills, "_download", side_effect=lambda *a: archive(FILES)):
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
                    page.screenshot(path=str(SHOTS / f"addons-{name}.png"))

            def send(text):
                page.locator("#chat-input").fill(text)
                page.locator("#chat-input").press("Enter")

            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.locator("#chat-input").wait_for()
            dialog, cards = page.locator("#confirm-dialog"), page.locator(".chat-offer")

            # a draft: read, changed, saved
            send("Save how we write meeting notes as a skill")
            cards.get_by_text("meeting-notes").wait_for()
            shot("draft-card")
            assert not skills.load(home)
            cards.get_by_role("button", name="Read and save").click()
            assert dialog.locator("#skill-text").input_value() == "Decisions first, then tasks."
            dialog.locator("#skill-text").fill("Decisions first, then tasks, then open points.")
            shot("draft")
            dialog.get_by_role("button", name="Save").click()
            cards.get_by_text("Saved").wait_for()
            assert "open points" in skills.detail(home, "meeting-notes")["text"]

            # a plugin that the model found
            send("Find me a plugin for weekly reports")
            card = cards.last
            card.get_by_text("Weekly reports and a reviewer.").wait_for()
            shot("plugin-card")
            card.get_by_role("button", name="Look inside").click()
            dialog.locator('[data-found="reviewer"]').get_by_text("specialist", exact=True).wait_for()
            assert dialog.locator('[data-found="report-kit-rules"]').get_by_text("Use in every message").count() == 1
            shot("plugin")
            dialog.get_by_role("button", name="Install").click()
            card.get_by_text("Added. You can go on in the chat.").wait_for()
            assert [s["name"] for s in skills.load(home) if s["always"]] == ["report-kit-rules"]

            # an install command goes to no model; its server wants a sign-in
            before = len(asked)
            send(f"claude mcp add --transport http notes {service.url}")
            dialog.locator("#connection-server").wait_for()
            assert service.url in dialog.locator("#connection-server").input_value()
            dialog.get_by_role("button", name="Connect").click()
            dialog.get_by_role("button", name="Open the sign-in page").wait_for()
            shot("signin")
            with page.context.expect_page() as opened:
                dialog.get_by_role("button", name="Open the sign-in page").click()
            opened.value.get_by_text("You are signed in").wait_for()
            opened.value.close()
            dialog.wait_for(state="hidden")
            assert [(c["name"], c["signin"]) for c in connections.load(home)] == [("notes", True)]
            page.wait_for_function("document.querySelector('#chat-input').value === ''")
            assert len(asked) == before

            # the cards know what is there after a reload, also when the list of the skills comes after them
            waiting = []
            page.route("**/api/chat", waiting.append)
            page.reload()
            cards.get_by_text("Added. You can go on in the chat.").wait_for()
            cards.get_by_role("button", name="Read and save").wait_for()
            page.unroute("**/api/chat")  # what waited goes on
            cards.get_by_text("Saved").wait_for()

            # Setup: always on or not, and the sign-in again
            page.goto(f"http://127.0.0.1:{port}/#setup/skills")
            box = page.locator('[data-skill="report-kit-rules"]').get_by_label("Use in every message")
            assert box.is_checked()
            box.uncheck()
            page.wait_for_timeout(300)
            assert not [s for s in skills.load(home) if s["always"]]
            assert page.locator("#skills [data-skill-from]").count() >= 5
            shot("setup")
            page.goto(f"http://127.0.0.1:{port}/#setup/connections")
            page.get_by_role("button", name="Sign in again").click()
            dialog.get_by_role("button", name="Cancel").click()

            # Setup: one search for all, with the public registry
            page.locator("#setup-back").click()
            find, box = page.locator("#setup-find"), page.locator("#addons")
            rows, pager = box.locator("[data-addon]"), box.locator(".addon-pager")
            shot("overview")
            find.get_by_label("What do you want to add?").fill("npx -y @o/server")  # a command opens its window at once
            page.keyboard.press("Enter")
            dialog.locator("#connection-server").wait_for()
            dialog.get_by_role("button", name="Cancel").click()
            assert page.url.endswith("#setup")
            find.get_by_label("What do you want to add?").fill("weekly reports")
            find.get_by_role("button", name="Search").click()
            box.locator('[data-addon="claude/report-kit"]').wait_for()
            assert box.get_by_label("What do you want to add?").input_value() == "weekly reports" and page.url.endswith("#setup/add")
            page.locator("#setup-back").click()
            find.get_by_role("button", name="Databases").click()
            box.locator('.addon-group[aria-pressed="true"]').get_by_text("Databases").wait_for()
            assert box.get_by_label("What do you want to add?").input_value() == "", "the words of the search before are gone"
            page.locator("#setup-back").click()
            find.get_by_role("button", name="All").click()
            pager.get_by_text("Page 1 of").wait_for()
            shot("list")
            box.get_by_role("button", name="Plugins", exact=True).click()
            pager.get_by_text("Page 1 of 5").wait_for()  # two lists with 49 plugins each
            assert rows.count() == 20 and pager.get_by_role("button", name="Previous").is_disabled()
            pager.get_by_role("button", name="Next").click()
            pager.get_by_text("Page 2 of 5").wait_for()
            pager.get_by_role("button", name="Previous").click()
            pager.get_by_text("Page 1 of 5").wait_for()
            box.get_by_role("button", name="Databases").click()
            pager.get_by_text("Page 1 of 3").wait_for()
            assert "Plans a trip" not in box.inner_text()
            shot("group")
            box.get_by_role("button", name="Databases").click()  # pressed again: all groups
            pager.get_by_text("Page 1 of 5").wait_for()
            box.get_by_role("button", name="Local tools", exact=True).click()
            box.locator('[data-addon="tool/typst"]').wait_for()
            assert pager.count() == 0
            box.get_by_role("button", name="All", exact=True).click()
            pager.get_by_text("Page 1 of").wait_for()
            box.get_by_label("What do you want to add?").fill("weekly reports")
            box.get_by_role("button", name="Search").click()
            box.locator('[data-addon="claude/report-kit"]').get_by_text("You have it").wait_for()
            one = box.locator('[data-addon="registry/com.reports/mcp"]')
            one.get_by_text("Published by reports.com").wait_for()
            shot("search")
            one.get_by_role("button", name="Look inside").click()
            dialog.get_by_text("https://mcp.reports.example/mcp").wait_for()
            assert dialog.get_by_label("Team").count() == 1
            shot("registry")
            dialog.get_by_role("button", name="Cancel").click()
            box.get_by_label("What do you want to add?").fill("graphify")
            box.get_by_role("button", name="Search").click()
            box.get_by_text("Map of your code").first.wait_for()  # a local tool of Mehteran, in the same search
            shot("search-local")
            box.get_by_label("What do you want to add?").fill("npx -y @o/server")
            page.keyboard.press("Enter")
            dialog.locator("#connection-server").wait_for()
            assert dialog.locator("#connection-server").input_value() == "npx -y @o/server"
            dialog.get_by_role("button", name="Cancel").click()
            page.set_viewport_size({"width": 390, "height": 800})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "the page scrolls sideways"
            shot("search-narrow")
            page.set_viewport_size({"width": 1180, "height": 900})

            # a model offers a removal; the user confirms it
            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.locator("#chat-input").wait_for()
            send("Remove the skill for meeting notes")
            cards.last.get_by_text("Something to remove").wait_for()
            shot("remove")
            assert "meeting-notes" in [s["name"] for s in skills.load(home)]
            cards.last.get_by_role("button", name="Remove").click()
            dialog.get_by_role("button", name="Remove").click()
            cards.last.get_by_text("Removed").wait_for()
            assert "meeting-notes" not in [s["name"] for s in skills.load(home)]
            assert not errors, errors
            browser.close()
    service.shutdown()
    service.server_close()
print("ok")
