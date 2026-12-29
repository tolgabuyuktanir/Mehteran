"""Run with Playwright and local Chrome: python tests/mehteran_tour_browser.py [screenshot folder] [part: later, desktop, phone or keyboard].

The guided first run as a new user meets it: the library offers it, the user presses the real buttons with the sample document up to
the finished file and the chat, also with the keyboard only, on a phone and from right to left; leaving the page keeps the tour, "Not
now" ends the offer for good. Then the one-time tips, and "Ask about Mehteran" in the chat and in the guide.
"""

import re
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else None
PART = sys.argv[2] if len(sys.argv) > 2 else ""
# The page's check of the tools: one that is ready. The real check starts the programs of this computer and may take long.
TOOLS = {"tools": [{"id": "claude", "name": "Claude Code", "provider": "claude", "installed": True, "version": "2.1", "signed_in": True,
                    "sign_in_info": "Claude subscription", "login_command": "claude auth login", "templates": ["Document summary"], "required": True}],
         "primary": "claude", "local": None}


def walk(browser, width: int, lang: str, keyboard: bool = False) -> None:
    with TemporaryDirectory() as tmp:
        engine = Engine(Path(tmp), fake_cfg())
        engine.awake, engine.tool_states = False, ready_tools
        app = App(engine)
        with Server(("127.0.0.1", 0), None) as server:
            port = server.server_address[1]
            server.RequestHandlerClass = make_handler(app, port)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            page = browser.new_context(locale=lang, viewport={"width": width, "height": 820}, reduced_motion="reduce").new_page()
            page.route("**/api/tools", lambda route: route.fulfill(json=TOOLS))
            page.set_default_timeout(8000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            card, ring, narrow = page.locator(".tour-card"), page.locator(".tour-ring"), width < 861
            name = f"{lang}-{width}"

            def shot(step):
                if SHOTS:
                    page.wait_for_timeout(350)
                    page.screenshot(path=str(SHOTS / f"tour-{name}-{step}.png"))

            def at(n, target=""):
                """Step n is shown, inside the window, and the ring stands around the target."""
                page.locator(".tour-head span", has_text=re.compile(rf"^\D*{n}\D")).wait_for()
                if target:
                    ring.wait_for()
                page.wait_for_timeout(350)
                box = card.bounding_box()
                assert box["x"] >= 0 and box["y"] >= 0 and box["x"] + box["width"] <= width and box["y"] + box["height"] <= 820, (n, box)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if target:
                    a, b = ring.bounding_box(), page.locator(target).first.bounding_box()
                    assert abs(a["x"] + 4 - b["x"]) < 2 and abs(a["width"] - 8 - b["width"]) < 2, (n, a, b)
                    if page.locator(target).first.evaluate("el => el.matches('button')"):  # the card never lies on the button to press
                        assert box["y"] >= b["y"] + b["height"] or box["y"] + box["height"] <= b["y"] or box["x"] >= b["x"] + b["width"] or box["x"] + box["width"] <= b["x"], (n, box, b)

            page.goto(f"http://127.0.0.1:{port}/#workflows")
            offer = page.locator("#tour-offer")
            offer.wait_for()
            shot("offer")
            offer.locator(".btn.primary").click()
            page.wait_for_url("**/run")
            at(1, ".run-form .run-field")
            assert "sample" in page.locator(".run-form .run-field").first.inner_text().lower() or lang != "en-US"
            assert offer.count() == 0
            shot("file")
            if keyboard:
                page.keyboard.press("Tab")  # from the card: "End the tour", then "Next"
                page.keyboard.press("Tab")
                page.keyboard.press("Enter")
            else:
                card.locator(".btn.primary").click()
            at(2, ".run-form button[type=submit]")
            shot("start")
            assert page.evaluate("document.activeElement.type") == "submit"  # the keyboard is on the real button
            page.keyboard.press("Enter") if keyboard else page.locator(".run-form button[type=submit]").click()
            page.wait_for_url("**/#runs/*")
            at(4, "#run .results-box")
            shot("result")
            if not keyboard:  # another page: the tour waits, and brings the user back
                page.locator(".tab[data-tab=setup]").click()
                card.locator(".btn.primary").wait_for()
                ring.wait_for(state="hidden")
                card.locator(".btn.primary").click()
                page.wait_for_url("**/#runs/*")
                at(4, "#run .results-box")
            card.locator(".btn.primary").click()
            at(5, ".tab[data-tab=chat]")
            page.keyboard.press("Enter") if keyboard else page.locator(".tab[data-tab=chat]").click()
            at(6, ".guide-start")
            shot("ask")
            page.keyboard.press("Escape") if keyboard else card.locator(".btn.primary").click()
            assert card.count() == 0 and ring.count() == 0

            # the tips: one the first time, never again after "Got it"; none at all after "Show no tips"
            page.reload()
            tip = page.locator(".tip")
            tip.wait_for()
            shot("tip")
            tip.locator(".btn").click()
            page.reload()
            page.locator(".guide-start").wait_for()
            page.wait_for_timeout(300)
            assert tip.count() == 0
            page.goto(f"http://127.0.0.1:{port}/#setup")
            tip.wait_for()
            tip.locator(".linkish").click()
            page.goto(f"http://127.0.0.1:{port}/#workflows/new")
            page.locator("#new-dialog").wait_for()
            page.wait_for_timeout(300)
            assert tip.count() == 0
            page.locator("#new-cancel").click()
            page.wait_for_url("**/#workflows")

            # a question about the app: the message carries the mark, and the reply names the guide
            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.locator(".guide-start").click()
            pill = page.locator(".chat-pill")
            pill.wait_for()
            page.locator(".chat-box textarea").fill("TASK:guide How do I undo a change?")
            page.locator(".chat-send:not(.chat-stop)").click()
            page.locator(".chat-used").wait_for()
            assert pill.count() == 0
            conv = app.chats.listing()[0] if hasattr(app.chats, "listing") else None
            conv = conv["id"] if conv else page.url.rsplit("/", 1)[-1]
            assert app.chats.messages(conv)[0]["guide"] is True
            shot("answer")
            if narrow:
                page.locator("#side-toggle").click()
            page.locator("#docs-open").click()
            page.locator("#guide-page h1").wait_for()
            page.locator("#reader-tools button").click()
            pill.wait_for()
            assert not page.locator("#reader").is_visible() and page.evaluate("document.activeElement.matches('.chat-box textarea')")

            # the offer came once; the side panel opens the tour again at any time
            page.goto(f"http://127.0.0.1:{port}/#workflows")
            page.locator("#template-grid .tpl").first.wait_for() if page.locator("#template-grid .tpl").count() else page.wait_for_timeout(500)
            assert offer.count() == 0
            if narrow:
                page.locator("#side-toggle").click()
            page.locator("#tour-open").click()
            at(1)
            page.keyboard.press("Escape")
            assert card.count() == 0
            assert not errors, errors
            page.context.close()

            # "Not now" on another browser that has not seen it: no offer once a run exists
            other = browser.new_context(locale=lang).new_page()
            other.route("**/api/tools", lambda route: route.fulfill(json=TOOLS))
            other.goto(f"http://127.0.0.1:{port}/#workflows")
            other.locator("#describe-box textarea").wait_for()
            other.wait_for_timeout(500)
            assert other.locator("#tour-offer").count() == 0
            other.context.close()


def later(browser) -> None:
    """"Not now" ends the offer for good. Without an AI tool the tour starts in Setup."""
    with TemporaryDirectory() as tmp:
        engine = Engine(Path(tmp), fake_cfg())
        engine.awake, engine.tool_states = False, ready_tools
        app = App(engine)
        with Server(("127.0.0.1", 0), None) as server:
            port = server.server_address[1]
            server.RequestHandlerClass = make_handler(app, port)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            page = browser.new_context(locale="en-US").new_page()
            page.route("**/api/tools", lambda route: route.fulfill(json=TOOLS))
            page.set_default_timeout(8000)
            page.goto(f"http://127.0.0.1:{port}/#workflows")
            page.get_by_role("button", name="Not now").click()
            assert page.evaluate("document.activeElement.matches('#describe-box textarea')")
            page.reload()
            page.locator("#describe-box textarea").wait_for()
            page.wait_for_timeout(500)
            assert page.locator("#tour-offer").count() == 0
            page.evaluate("state.ready = false; tourStart()")
            page.wait_for_url("**/#setup")
            page.get_by_text("First connect an AI tool here.").wait_for()
            assert page.locator(".tour-card").count() == 0
            page.context.close()


PARTS = {"later": later, "desktop": lambda b: walk(b, 1280, "en-US"), "phone": lambda b: walk(b, 390, "tr-TR"),
         "keyboard": lambda b: walk(b, 1280, "ar", keyboard=True)}
with sync_playwright() as p:
    chrome = p.chromium.launch(channel="chrome", headless=True)
    for part in [PART] if PART else PARTS:
        PARTS[part](chrome)
    chrome.close()
