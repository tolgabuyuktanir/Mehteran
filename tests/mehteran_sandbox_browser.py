"""Run with Playwright and local Chrome: python tests/mehteran_sandbox_browser.py [folder for screenshots].

The card under a reply whose command the sandbox stopped (docs/decisions/0002-command-sandbox.md): it turns the sandbox off for the chat, or
for the project that has it on, and "Go on" sends a message. The model is a fake, and the system counts as one that has the sandbox.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import nodes, projects
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    root = Path(tmp).resolve()
    home, work = root / "data", root / "work"
    home.mkdir()
    work.mkdir()
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    chats, asked = app.chats, []

    def ask(ctx, prompt, stem, **more):
        chat = more["chat"]
        asked.append((prompt.read_text(encoding="utf-8"), chat.get("sandbox")))
        Path(chat["result"]).write_text(json.dumps({"session": "", "resume_failed": False, "tools": ["Bash"], "steps": [],
                                                    **({"blocked": True} if chat.get("sandbox") else {})}), encoding="utf-8")
        return "The push did not work." if chat.get("sandbox") else "Pushed."

    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(nodes, "ask_model", ask), mock.patch.object(projects, "SANDBOXED", True):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            for width, locale, scheme in ((1280, "en-US", "light"), (390, "tr-TR", "dark"), (1280, "ar", "light")):
                for whole in (False, True):
                    context = browser.new_context(viewport={"width": width, "height": 900}, locale=locale, color_scheme=scheme)
                    context.set_default_timeout(8000)
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))

                    def shot(name, page=page, label=f"{width}-{locale}-{'project' if whole else 'chat'}"):
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"
                        if SHOTS:
                            SHOTS.mkdir(parents=True, exist_ok=True)
                            page.screenshot(path=SHOTS / f"sandbox-{label}-{name}.png")

                    text = lambda key, page=page: page.evaluate("(key) => S(key)", key)  # noqa: E731
                    folder = work / f"{width}-{locale}-{whole}"  # a folder is one project
                    folder.mkdir()
                    project = projects.create(home, "Site", folder=str(folder), commands="ask") if whole else None
                    conv = chats.create(project=project["id"]) if whole else chats.create(access="edit", folder=str(folder), commands="ask")
                    page.goto(f"http://127.0.0.1:{port}/#chat/{conv['id']}")
                    page.locator("#chat-input").fill("Push it")
                    page.keyboard.press("Enter")
                    card = page.locator(".chat-sandbox-off:visible")
                    card.wait_for()
                    assert text("chat_sandbox_stopped") in card.inner_text(), card.inner_text()
                    button = card.locator(".btn")
                    assert button.inner_text() == text("chat_sandbox_off_project" if whole else "chat_sandbox_off_chat")
                    assert chats.get(conv["id"])["sandbox"] is True, "Nothing changes before the click"
                    box = page.locator(".chat-box").bounding_box()
                    for part in page.locator(".chat-mode, .chat-box-pick, .chat-send.idle").all():
                        at = part.bounding_box()
                        assert at["x"] >= box["x"] and at["x"] + at["width"] <= box["x"] + box["width"] + 1, f"Out of the message box: {at} {box}"
                    shot("stopped")

                    page.locator("#chat-input").fill("a draft")
                    button.click()
                    card.get_by_text(text("chat_sandbox_is_off"), exact=True).wait_for()
                    assert chats.get(conv["id"])["sandbox"] is False
                    if whole:
                        assert projects.get(home, project["id"])["sandbox"] is False
                    assert page.locator("#chat-input").input_value() == "a draft"
                    assert not page.locator("#chat-sandbox").is_checked(), "The switch under the message box shows it too"
                    shot("off")

                    # turned on again and not sent yet: a new drawing of the screen keeps it, and the next message is sent with it
                    if not whole:
                        page.locator("#chat-sandbox").check()
                        page.evaluate("route()")
                        page.wait_for_function("chat.ui && chat.ui.settings().sandbox === true")
                        assert page.locator("#chat-sandbox").is_checked()
                        page.keyboard.press("Tab")
                        page.locator("#chat-input").press("Enter")
                        page.locator(".chat-msg.assistant").nth(1).wait_for()
                        assert asked[-1][1] is True and chats.get(conv["id"])["sandbox"] is True
                        card.locator(".btn").click()
                        card.get_by_text(text("chat_sandbox_is_off"), exact=True).wait_for()
                        page.locator("#chat-input").fill("a draft")

                    count = len(asked)
                    card.locator(".btn").click()
                    page.get_by_text("Pushed.").wait_for()
                    assert len(asked) == count + 1 and asked[-1][1] is False and text("chat_sandbox_go_text") in asked[-1][0], asked[-1]
                    assert page.locator(".chat-sandbox-off:visible").count() == 0, "Only the last reply shows the card"
                    assert page.locator("#chat-input").input_value() == "a draft"
                    assert not errors, errors
                    shot("went-on")
                    context.close()
            browser.close()
        server.shutdown()
print("ok")
