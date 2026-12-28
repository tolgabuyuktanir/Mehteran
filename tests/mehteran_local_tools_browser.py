"""Run with Playwright and local Chrome: python tests/mehteran_local_tools_browser.py [screenshot folder].

A chat of a project with a model on this computer: a model that cannot call tools says so, one that can changes a file, and the
page shows the tool and the change. A connection's note says where its questions go. Setup marks the models with tools. Ollama
and the connection are fakes; the turn runs in the worker as always.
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
from mehteran import connections, projects, providers
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests import mehteran_mcp_fake as fake
from tests.mehteran_fake_ollama import FakeOllama
from tests.mehteran_support import adapter_cfg

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory() as tmp:
    home, root = Path(tmp) / "home", Path(tmp).resolve() / "Projects"
    root.mkdir()
    local = FakeOllama().start()
    local.models = {"plain:1b": 1_000_000_000, "qwen:7b": 4_700_000_000}
    local.capabilities = {"plain:1b": ["completion"], "qwen:7b": ["completion", "tools"]}
    local.answer = ["The rate is ", "0.20 now."]
    os.environ.update(MEHTERAN_HOME=str(home), MEHTERAN_OLLAMA_URL=local.url)
    cfg = adapter_cfg()
    cfg["providers"] = {"ollama": providers.spec("ollama", {"order": [], "providers": {}}), **cfg["providers"]}
    engine = Engine(home, cfg)
    engine.awake = False
    app = App(engine)
    project = projects.create(home, "Prices", root=str(root), directory="prices", model="ollama/plain:1b")
    code = Path(project["folder"]) / "rate.py"
    code.write_text("RATE = 0.18\n")
    connections.add(home, server=json.dumps({"mcpServers": {"Notes": {"command": sys.executable, "args": [fake.__file__, str(Path(tmp) / "mcp.log")]}}}))

    def asks(name, **arguments):
        return {"content": "", "tool_calls": [{"function": {"name": name, "arguments": arguments}}]}

    with Server(("127.0.0.1", 0), None) as server:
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
                    page.screenshot(path=str(SHOTS / f"local-tools-{name}.png"))

            def until(expression):  # wait_for_function needs eval, which the page's own rules refuse
                for _ in range(400):
                    if page.evaluate(expression):
                        return
                    page.wait_for_timeout(50)
                raise AssertionError(expression)

            page.goto(f"http://127.0.0.1:{port}/#chat/project/{project['id']}")
            page.locator("#chat-composer textarea").wait_for()
            until("(chat.noTools || []).length === 1")
            page.locator("#chat-composer").get_by_text("plain:1b cannot use tools: it only chats.").wait_for()
            shot("cannot")
            page.locator(".chat-plus").click()
            notes = page.locator("#chat-menu").get_by_role("menuitemcheckbox", name="Notes", exact=True)
            assert notes.get_attribute("aria-disabled") == "true"
            page.keyboard.press("Escape")

            projects.update(home, project["id"], {"model": "ollama/qwen:7b"})
            page.reload()
            page.locator("#chat-composer textarea").wait_for()
            until("(chat.noTools || []).length === 1 && chat.ui.settings().access === 'edit'")
            assert page.get_by_text("cannot use tools").count() == 0
            page.locator("#chat-head-pick button").first.click()
            page.get_by_text("What the model looks up in a connection goes to that service: Notes").wait_for()
            shot("note")
            page.keyboard.press("Escape")

            def send(text, number):
                page.locator("#chat-composer textarea").fill(text)
                page.locator("#chat-composer textarea").press("Enter")
                until(f"!chat.running && chat.messages.length === {number}")

            local.steps = [asks("read_file", path="rate.py"), asks("edit_file", path="rate.py", old_text="0.18", new_text="0.20")]
            send("Set the rate to 20 %.", 2)
            reply = page.locator(".chat-msg.assistant").last
            reply.get_by_text("The rate is 0.20 now.").wait_for()
            reply.get_by_text("edit_file").wait_for()
            reply.get_by_text("rate.py", exact=True).first.wait_for()
            assert code.read_text() == "RATE = 0.20\n"
            assert reply.locator(".local-tag").count() == 1
            shot("changed")
            local.steps = [asks("notes__notes_read")]
            send("What does the note say?", 4)
            reply = page.locator(".chat-msg.assistant").last
            reply.get_by_text("Notes: notes_read").wait_for()
            assert reply.locator(".local-tag").count() == 0, "the connection got a question"

            # a team led by a local model: the other models can be outside this computer, so the page asks first
            page.locator(".chat-plus").click()
            page.get_by_role("menuitemcheckbox", name="Team").click()
            until("chat.ui.team()")
            question = page.locator("dialog[open]", has_text="The team can give tasks to models outside this computer")
            page.locator("#chat-composer textarea").fill("Share the work.")
            page.locator("#chat-composer textarea").press("Enter")
            question.wait_for()
            shot("team")
            question.get_by_role("button", name="Cancel").click()
            question.wait_for(state="detached")
            assert page.evaluate("chat.messages.length") == 4 and not page.evaluate("chat.running || chat.sending")
            assert page.locator("#chat-composer textarea").input_value() == "Share the work."
            page.locator("#chat-composer textarea").press("Enter")
            question.get_by_role("button", name="Send and continue").click()
            until("!chat.running && chat.messages.length === 6")
            page.locator(".chat-retry .linkish").click()  # the same question for another try of a team's message
            page.locator(".chat-retry-pick").get_by_role("button").last.click()
            question.wait_for()
            question.get_by_role("button", name="Cancel").click()

            assert page.evaluate("[chatIsLocal('ollama/qwen:7b'), chatIsLocal('ollama/big:120b-cloud'), chatIsLocal('ollama/big:cloud'), chatIsLocal('claude')]") == [True, False, False, False]
            for status, asked in (("waiting", True), ("ok", False)):  # a task that was planned and not done sent nothing
                page.evaluate("""(status) => { chat.messages = [{id: 1, role: "assistant", status: "ok", model: "ollama/qwen:7b", asks: [{status, model: "claude"}]}];
                    window.answer = null; chatCloudOk("ollama/qwen:7b", true).then((ok) => { window.answer = ok; }); }""", status)
                if asked:
                    question.get_by_role("button", name="Cancel").click()
                until(f"window.answer === {str(not asked).lower()}")

            page.goto(f"http://127.0.0.1:{port}/#setup/models")
            row = page.locator(".model-list li", has_text="qwen:7b")
            row.get_by_text("tools", exact=True).wait_for()
            assert page.locator(".model-list li", has_text="plain:1b").get_by_text("tools", exact=True).count() == 0
            shot("setup")
            assert not errors, errors
            browser.close()
        server.shutdown()
    local.stop()
print("ok")
