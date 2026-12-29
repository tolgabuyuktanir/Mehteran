"""Run with Playwright and local Chrome: python tests/mehteran_step_tools_browser.py [screenshot folder].

A workflow whose AI step names two services and a skill: "Start" says what is not here, adds one with a click and sees what was added in
another tab; then it asks once whether the workflow may read from them. The editor shows them as a choice. The services are fakes.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import connections, skills
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests import mehteran_mcp_fake as fake
from tests.mehteran_support import adapter_cfg, ready_tools, workflow

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
FLOW = workflow("  - {id: look, type: ai.cli, label: Look it up, config: {provider: claude, connections: [deepwiki], skills: [house-style], "
                "prompt: 'Read about the project. TOOL=mcp__mehteran__deepwiki__notes_read'}}\n"
                "  - {id: compare, type: ai.cli, label: Compare, config: {provider: claude, connections: [team-notes], prompt: 'Compare it with the note.'}}\n", [["look", "compare"]])

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    home = Path(tmp) / "home"
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    (home / "templates").mkdir(parents=True, exist_ok=True)
    (home / "templates" / "compare.yaml").write_text(FLOW.replace("id: test-flow", "id: compare", 1), encoding="utf-8")
    service = fake.serve()
    catalogue = [{**e, "url": f"http://127.0.0.1:{service.server_address[1]}/mcp"} if e["id"] == "deepwiki" else e for e in connections.CATALOGUE]
    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(connections, "CATALOGUE", catalogue):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_context(locale="en-US", viewport={"width": 1280, "height": 860}).new_page()
            page.set_default_timeout(15000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            dialog = page.locator("#confirm-dialog")

            def shot(name):
                if SHOTS:
                    SHOTS.mkdir(parents=True, exist_ok=True)
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(SHOTS / f"step-{name}.png"))

            def start():
                page.goto("about:blank")
                page.goto(f"http://127.0.0.1:{port}/#workflows/user/compare/run")
                page.locator(".run-start button").click()

            start()
            dialog.locator("[data-id=house-style]").wait_for()
            assert dialog.locator(".need-row").count() == 3
            assert dialog.locator("[data-id=team-notes] a").get_attribute("href") == "#setup/add"
            shot("needs")
            dialog.locator("[data-id=deepwiki] button").click()
            dialog.locator("[data-id=deepwiki]").wait_for(state="detached")
            connections.add(home, server=json.dumps({"mcpServers": {"Team notes": {"command": sys.executable, "args": [fake.__file__, str(Path(tmp) / "mcp.log")]}}}))
            skills.write_own(home, "house-style", "How we write.", "Write in short lines.", True)
            page.evaluate("dispatchEvent(new Event('focus'))")  # back from the other tab
            dialog.get_by_role("heading", name="Allow these connections?").wait_for()
            assert dialog.locator(".need-row b").all_inner_texts() == ["DeepWiki", "Team notes"]
            shot("allow")
            dialog.locator("button", has_text="Cancel").click()
            assert engine.store.runs() == []
            start()
            dialog.locator(".confirm-ok").click()
            page.wait_for_url("**/#runs/**")
            page.locator(".log", has_text="Used: DeepWiki: notes_read").first.wait_for(state="attached")
            shot("run")
            assert len(engine.store.runs()) == 1
            start()  # it is asked once
            page.wait_for_url("**/#runs/**")
            assert not dialog.is_visible()

            page.goto("about:blank")
            page.goto(f"http://127.0.0.1:{port}/#workflows/edit/user/compare")
            page.locator('[data-node="look"], [data-id="look"]').first.click()
            field = page.locator("#inspector fieldset[data-where$='.config.connections']")
            field.wait_for()
            assert field.locator("input:checked").count() == 1
            shot("editor")
            field.locator("label", has_text="Team notes").click()
            assert field.locator("input:checked").count() == 2
            assert not errors, errors
            browser.close()
        server.shutdown()
    service.shutdown()
    service.server_close()
    app.automation.stop()
print("OK")
