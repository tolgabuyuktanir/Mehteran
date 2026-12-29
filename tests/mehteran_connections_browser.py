"""Run with Playwright and local Chrome: python tests/mehteran_connections_browser.py [screenshot folder].

Setup, "Connections": a service of the list is connected with one press, one with a token asks for it and says what is
wrong, a server of the user's own is added by its address, one that needs a program that is missing brings it first. Then the chat's menu switches one off for the chat, a project
leaves one out, and a card under a reply connects a service. The servers and the model call are fakes.
"""

import json
import os
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import connections, programs, projects
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests import mehteran_mcp_fake as fake
from tests.mehteran_support import adapter_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory() as tmp:
    home, root = Path(tmp) / "home", Path(tmp).resolve() / "Projects"
    root.mkdir()
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    free, closed = fake.serve(), fake.serve(token="tok-123456")
    catalogue = [{**e, "url": (closed if e.get("key") else free).url, "gh": False} for e in connections.CATALOGUE]
    project = projects.create(home, "Drum book", root=str(root), directory="drum-book", model="claude")
    asked, answers = [], ["Done.", "Done.", "I need your repositories.\nSUGGEST: connection github"]

    def call(where, turn, prompt, about, stem, **more):
        asked.append(json.loads(Path(about["tools"]["server"]["args"][-1]).read_text(encoding="utf-8"))["ids"] if about.get("tools") else [])
        turn.stream.write_text("Done.", encoding="utf-8")
        turn.result.write_text(json.dumps({"session": "s1", "tools": ["mcp__mehteran__exa__notes_read"]}), encoding="utf-8")
        return answers[len(asked) - 1]
    app.chats._call = call

    # A program that starts servers and is not here: the "install" puts it on the PATH.
    starter = Path(tmp) / "bin" / "starter"

    def install(key, args):
        starter.parent.mkdir()
        starter.write_text(f"#!/bin/sh\nexec '{sys.executable}' '{fake.__file__}' \"$@\"\n", encoding="utf-8")
        starter.chmod(0o755)
        return {"message": "started"}
    app._local_job = install
    os.environ["PATH"] += os.pathsep + str(starter.parent)
    programs.BRINGS["starter"] = "node"
    programs._missing = lambda what: what == "node" and not starter.exists()

    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(connections, "CATALOGUE", catalogue):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_context(locale="en-US", viewport={"width": 1180, "height": 860}).new_page()
            page.set_default_timeout(10000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))

            def shot(name):
                if SHOTS:
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(SHOTS / f"connections-{name}.png"))

            def until(expression):  # wait_for_function needs eval, which the page's own rules refuse
                for _ in range(200):
                    if page.evaluate(expression):
                        return
                    page.wait_for_timeout(50)
                raise AssertionError(expression)

            page.goto(f"http://127.0.0.1:{port}/#setup/connections")
            box, dialog = page.locator("#connections"), page.locator("#confirm-dialog")
            box.get_by_text("Connect a service once.").wait_for()
            assert box.locator(".rec-card").count() == len(catalogue) + 1
            shot("empty")
            box.locator('[data-service="exa"]').get_by_role("button").click()
            card = box.locator('[data-connection="exa"]')
            card.get_by_text("2 tools").wait_for()
            assert box.locator('[data-service="exa"]').count() == 0

            box.locator('[data-service="github"]').get_by_role("button").click()
            dialog.get_by_label("Access token").fill("wrong-token")
            dialog.get_by_role("button", name="Connect").click()
            dialog.get_by_text("GitHub did not accept the access token").wait_for()
            shot("token")
            dialog.get_by_role("button", name="Cancel").click()

            box.locator('[data-service="custom"]').get_by_role("button").click()
            shot("custom")
            dialog.get_by_label("Address, command or JSON").fill("http://a.example/mcp")
            dialog.get_by_role("button", name="Connect").click()
            dialog.get_by_text("Write an address that starts with https://").wait_for()
            dialog.get_by_label("Address, command or JSON").fill(free.url)
            dialog.get_by_label("Name (optional)").fill("Notes")
            dialog.get_by_role("button", name="Connect").click()
            notes = box.locator('[data-connection="notes"]')
            notes.wait_for()
            notes.get_by_label("May also change things").check()
            until("document.querySelectorAll('#connections input:disabled').length === 0")
            assert connections.get(home, "notes")["writes"] is True
            notes.locator("summary").click()
            notes.get_by_text("notes_write").wait_for()
            page.locator('#setup-nav [data-part="connections"]').get_by_text("2 connected").wait_for(state="attached")  # on the overview
            shot("two")

            # its program is missing, and it works in the folder of the chat
            box.locator('[data-service="custom"]').get_by_role("button").click()
            field = dialog.get_by_label("Address, command or JSON")
            field.fill("starter /mcp.log")
            field.evaluate("(el) => el.setSelectionRange(8, 8)")
            dialog.get_by_role("button", name="Add the project folder").click()
            assert field.input_value() == "starter ${PROJECT}/mcp.log", field.input_value()
            dialog.get_by_role("button", name="Connect").click()
            dialog.get_by_text("It needs starter, which is not installed").wait_for()
            shot("program")
            dialog.get_by_role("button", name="Install").click()
            files = box.locator('[data-connection="starter"]')
            files.get_by_text("Works in the chat's folder").wait_for()
            shot("folder")
            files.get_by_role("button", name="Remove").click()
            dialog.get_by_role("button", name="Remove").click()
            files.wait_for(state="detached")

            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.locator("#chat-composer textarea").wait_for()
            until("(chat.connections || []).length === 2")

            def choose(name):
                page.locator(".chat-plus").click()
                item = page.locator("#chat-menu").get_by_role("menuitemcheckbox", name=name, exact=True)
                shot("menu")
                was = item.get_attribute("aria-checked")
                item.click()
                return was

            def send(text, number):
                page.locator("#chat-composer textarea").fill(text)
                page.locator("#chat-composer textarea").press("Enter")
                until(f"!chat.running && chat.messages.length === {number}")

            assert choose("Notes") == "true"
            send("Hello", 2)
            assert asked == [["exa"]], asked
            page.get_by_text("Exa: notes_read").wait_for()
            assert choose("Notes") == "false"  # kept with the chat, and on again now
            send("Again", 4)
            assert asked[1] == ["exa", "notes"], asked
            send("Which issues are open?", 6)
            offer = page.locator(".chat-offer")
            offer.get_by_text("Your repositories, issues and pull requests.").wait_for()
            shot("offer")
            offer.get_by_role("button", name="Connect: GitHub").click()
            dialog.get_by_label("Access token").fill("tok-123456")
            dialog.get_by_role("button", name="Connect").click()
            offer.get_by_text("You can send your message again").wait_for()
            assert [c["id"] for c in connections.load(home)] == ["exa", "notes", "github"]
            assert "tok-123456" not in page.content()

            page.goto(f"http://127.0.0.1:{port}/#chat/project/{project['id']}")
            page.get_by_role("button", name="Project settings").first.click()
            dialog.get_by_text("Connections that the chats of this project use").wait_for()
            dialog.get_by_label("Notes").uncheck()
            shot("project")
            dialog.get_by_role("button", name="Save").click()
            dialog.wait_for(state="hidden")
            assert projects.get(home, project["id"])["tools_off"] == ["notes"]
            until("(projectNow().tools_off || []).length === 1")
            page.locator(".chat-plus").click()
            assert page.locator("#chat-menu").get_by_role("menuitemcheckbox", name="Notes", exact=True).count() == 0
            page.keyboard.press("Escape")

            page.set_viewport_size({"width": 390, "height": 800})
            page.goto(f"http://127.0.0.1:{port}/#setup/connections")
            page.locator('[data-connection="github"]').wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            shot("phone")
            page.locator('[data-connection="exa"]').get_by_role("button", name="Remove").click()
            dialog.get_by_role("button", name="Remove").click()
            page.locator('[data-service="exa"]').wait_for()
            assert not errors, errors
            browser.close()
        server.shutdown()
    free.shutdown()
    closed.shutdown()
print("ok")
