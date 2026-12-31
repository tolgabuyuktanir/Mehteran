"""Run with Playwright and local Chrome: python tests/mehteran_agents_browser.py [screenshot folder].

The user's own agents with the AI accounts on the Setup tab (ui/cards.js): one is added with its command, the trial shows the whole command and starts
only after the yes, its result says what the agent may do, and the chat then offers it and gets its answer. A changed command asks for a new trial, an
agent that never asks stays at chat, a card that cannot be read says so, and one is removed. On a wide screen and on a phone, without sideways
scrolling. The agent is a fake (mehteran_fake_agent.py).
"""

import json
import os
import shlex
import subprocess
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_config_toml, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
AGENT = Path(__file__).resolve().parent / "mehteran_fake_agent.py"
BAD_NAME = 'Helper <img src=x onerror="window.bad=1">'
line = subprocess.list2cmdline if os.name == "nt" else shlex.join

for width, locale, scheme in ((1280, "tr-TR", "light"), (390, "en-US", "dark"), (390, "ar", "light")):
    with TemporaryDirectory() as folder:
        home = Path(folder)
        os.environ["MEHTERAN_HOME"] = folder
        os.environ["MEHTERAN_CONFIG"] = str(fake_config_toml(home / "config.toml"))
        how, quiet = home / "how.json", home / "quiet.json"
        how.write_text(json.dumps({"slow": 1}), encoding="utf-8")
        quiet.write_text(json.dumps({"file": "talks", "command": "talks"}), encoding="utf-8")
        engine = Engine(home, None)
        engine.awake = False
        engine.tool_states = ready_tools
        app = App(engine)
        with Server(("127.0.0.1", 0), None) as server, sync_playwright() as p:
            port = server.server_address[1]
            server.RequestHandlerClass = make_handler(app, port)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": width, "height": 900}, locale=locale, color_scheme=scheme, reduced_motion="reduce")
            page.set_default_timeout(10000)
            errors = []
            page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))

            def shot(name, page=page, label=f"{width}-{locale}"):
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name} scrolls the page sideways"
                if SHOTS:
                    SHOTS.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=SHOTS / f"agents-{label}-{name}.png", full_page=True)

            def add(name, command, page=page):
                page.locator("[data-agent-add]").click()
                page.locator("#card-name").fill(name)
                page.locator("#agent-command").fill(command)
                page.locator("dialog[open] button[type=submit]").click()

            def confirm(page=page):
                page.locator("dialog[open] button[type=submit], dialog[open] button.primary, dialog[open] button.danger").last.click()

            def tried(card, page=page):
                page.wait_for_function("(id) => /\\d{4}-\\d\\d-\\d\\d/.test(document.querySelector(`#own-agents [data-card='${id}'] [data-card-state]`).textContent)",
                                       arg=card)

            command = line([sys.executable, str(AGENT), str(how)])
            page.goto(f"http://127.0.0.1:{port}/#setup/accounts")
            page.locator("[data-agent-add]").wait_for()
            shot("empty")
            # a key in the command: the window stays and says what to do, and nothing is saved
            add("Wrong", "opencode acp --api-key sk-ant-api03-" + "a1B2" * 12)
            page.locator("dialog[open] .problems, dialog[open] .warn-text, dialog[open] [role=alert]").first.wait_for()
            shot("key")
            assert not list((home / "configurations").glob("cards/*.json"))
            page.keyboard.press("Escape")
            add(BAD_NAME, command)
            row = page.locator("#own-agents [data-card]")
            row.first.wait_for()
            card = row.get_attribute("data-card")
            assert row.locator("h3").inner_text() == BAD_NAME and not page.evaluate("window.bad")
            assert row.locator(".card-command").inner_text() == command and page.locator("#own-models [data-card]").count() == 0
            shot("untried")
            # the whole command is on the screen before anything starts; "no" starts nothing
            row.locator("button.primary").click()
            page.locator("dialog[open] code.card-command").wait_for()
            assert page.locator("dialog[open] code.card-command").inner_text() == command
            shot("question")
            page.keyboard.press("Escape")
            assert not Path(f"{how}.log").exists(), "nothing starts before the yes"
            row.locator("button.primary").click()
            page.locator("dialog[open] code.card-command").wait_for()
            confirm()
            row.locator("[role=status] .spinner").wait_for()
            shot("trying")
            tried(card)
            shot("tried")
            # the chat offers it now, without a reload, and it answers
            page.wait_for_function("(id) => INFO.providers.some((p) => p.name === id)", arg=card)
            page.evaluate("go('chat')")
            page.locator("#chat-head-pick .chat-pick-btn").click()
            section = page.locator(".chat-pick-panel .chat-pick-sec").filter(has_text=BAD_NAME)
            section.wait_for()
            shot("picker")
            section.locator("button").first.click()
            page.keyboard.press("Escape")
            page.locator("#chat-input").fill("Hello there")
            page.locator("#chat-input").press("Enter")
            page.get_by_text("Agent: Hello there").first.wait_for()
            shot("chat")
            assert not page.evaluate("window.bad")
            # an agent that never asks: chat alone
            page.goto(f"http://127.0.0.1:{port}/#setup/accounts")
            add("Quiet", line([sys.executable, str(AGENT), str(quiet)]))
            other = page.locator("#own-agents [data-card=quiet]")
            other.locator("button.primary").click()
            page.locator("dialog[open] code.card-command").wait_for()
            confirm()
            tried("quiet")
            state = json.loads((home / "configurations" / "card-states.json").read_text(encoding="utf-8"))["quiet"]
            assert not state["agent"]["commands"] and "edit" not in state["agent"]["access"], state
            # another command: not tried any more
            other.locator("button").nth(1).click()
            page.locator("#agent-command").fill(line([sys.executable, str(AGENT), str(quiet), "--more"]))
            page.locator("dialog[open] button[type=submit]").click()
            other.locator("button.primary").wait_for()
            # a file that somebody broke is listed and can only be removed
            (home / "configurations" / "cards" / "broken.json").write_text('{"kind": "agent", "name": 1}', encoding="utf-8")
            page.reload()
            broken = page.locator("[data-card=broken]")
            broken.wait_for()
            assert broken.locator("button").count() == 1
            shot("list")
            page.locator("#own-agents [data-card=quiet] button.danger").click()
            confirm()
            page.wait_for_function("() => !document.querySelector('[data-card=quiet]')")
            assert not errors, errors
            page.wait_for_load_state("networkidle")
            browser.close()
            server.shutdown()
        print(f"{width} {locale} {scheme}: ok")
