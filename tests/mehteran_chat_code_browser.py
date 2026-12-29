"""Run with Playwright and local Chrome: python tests/mehteran_chat_code_browser.py [folder for screenshots].

Python in a chat: the pictures and files that the code of a reply made, the card for packages that are missing, and the card for the sandbox
itself, which is installed after the question. The model, the sandbox and its installs are fakes.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_mehteran_pictures import png

from mehteran import needs, nodes, offers, pycode
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
CHART = Path(sys.argv[2]).read_bytes() if len(sys.argv) > 2 else png(640, 320)  # a real one for the screenshots
SVG = b'<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg" width="200" height="80"><rect width="200" height="80" fill="#277"/></svg>'

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    engine = Engine(Path(tmp), fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    state, started, answers = {}, [], []

    def ask(ctx, prompt, stem, **more):
        answer, files, missing = answers.pop(0)
        place = ctx.node_dir / "tools" / "python"
        (place / "files").mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            (place / "files" / name).write_bytes(content)
        if missing:
            (place / "missing.json").write_text(json.dumps(missing), encoding="utf-8")
        return answer

    def install(key, args):
        started.append((key, args))
        state["running"] = True
        return {"message": "Installing"}

    status, info = pycode.status, app.jobs.info
    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(nodes, "ask_model", ask), \
            mock.patch.object(pycode, "ready", lambda: state["installed"]), mock.patch.dict(needs.READY, {"python": lambda: state["installed"]}), \
            mock.patch.object(pycode, "status", lambda: {**status(), "installed": state["installed"]}), \
            mock.patch.object(pycode, "at_hand", lambda names: state["installed"] and set(names) <= state["packages"]), \
            mock.patch.object(app, "_local_job", install), mock.patch.object(offers, "missing_services", lambda home: []), \
            mock.patch.object(app.jobs, "info", lambda key: {"running": state["running"], "code": 0, "log": "Looking\nno such package"} if key == "local:python" and started else info(key)):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            for width, locale, scheme in ((1280, "en-US", "light"), (390, "en-US", "dark"), (1280, "ar", "light")):
                state.update(installed=True, running=False, packages={"pandas"})
                started.clear()
                context = browser.new_context(viewport={"width": width, "height": 1000}, locale=locale, color_scheme=scheme)
                context.set_default_timeout(8000)
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))

                def shot(name, page=page, label=f"{width}-{locale}"):
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"
                    if SHOTS:
                        SHOTS.mkdir(parents=True, exist_ok=True)
                        page.wait_for_timeout(300)
                        page.screenshot(path=SHOTS / f"python-{label}-{name}.png")

                def send(text, answer, page=page):
                    answers.append(answer)
                    page.locator("#chat-input").fill(text)
                    page.keyboard.press("Enter")

                page.goto(f"http://127.0.0.1:{port}/#chat")
                page.locator("#chat-input").wait_for()
                send("Draw the sales", ("The sales rose until July.\n\n![Sales](chart.png)", {"chart.png": CHART, "map <b>.svg": SVG, "sales.xlsx": b"PK" + bytes(900)}, None))
                made = page.locator(".chat-made")
                made.locator("img").nth(1).wait_for()
                page.wait_for_function("[...document.querySelectorAll('.chat-made img')].every((img) => img.complete && img.naturalWidth > 0)")
                assert "![" not in page.locator(".chat-msg.assistant").inner_text()
                assert made.locator("figure a[target]").count() == 1, "a drawing is not opened as a page"
                with page.expect_download() as got:
                    made.locator("a.btn", has_text="sales.xlsx").click()
                assert got.value.suggested_filename == "sales.xlsx" and Path(got.value.path()).read_bytes()[:2] == b"PK"
                headers = page.request.get(f"http://127.0.0.1:{port}" + made.locator("img").nth(1).get_attribute("src")).headers_array
                rules = [one["value"] for one in headers if one["name"].lower() == "content-security-policy"]
                assert "sandbox" in rules and any("default-src 'none'" in rule for rule in rules), rules
                shot("files")

                # a package is missing: nothing starts before the click, then the same question again
                send("Now with seaborn", ("The package seaborn is missing; the card below installs it.", {}, ["pandas", "seaborn"]))
                card = page.locator(".chat-offer")
                card.locator(".btn.primary").wait_for()
                assert "seaborn" in card.inner_text() and not started
                shot("packages")
                card.locator(".btn.primary").click()
                card.locator(".spinner").wait_for()
                assert started == [("python", ["python", "pandas\nseaborn"])], started
                state["running"] = False
                card.get_by_text("no such package").wait_for()  # it failed: why, and the button again
                card.locator(".btn.primary").click()
                card.locator(".spinner").wait_for()
                state.update(running=False, packages={"pandas", "seaborn"})
                card.get_by_text("✓").wait_for()
                shot("installed")
                answers.append(("Here it is.", {"seaborn.png": CHART}, None))
                card.locator(".btn.primary").click()
                page.locator(".chat-made img[alt='seaborn.png']").wait_for()
                assert page.locator(".chat-offer").count() == 0

                # the sandbox itself is missing: it comes with the usual packages, after the question
                state.update(installed=False, packages=set())
                started.clear()
                page.locator(".chat-new, [data-act=new]").first.click() if page.locator(".chat-new").count() else page.goto(f"http://127.0.0.1:{port}/#chat")
                send("Draw a chart", ("I can describe it in words.\n\nSUGGEST: tool python", {}, None))
                card = page.locator(".chat-msg.assistant").last.locator(".chat-offer")
                card.locator(".btn.primary").wait_for()
                shot("sandbox")
                card.locator(".btn.primary").click()
                page.locator("#confirm-dialog button.confirm-ok").wait_for()
                assert not started, "Nothing is installed before the question is answered"
                page.locator("#confirm-dialog button.confirm-ok").click()
                card.locator(".spinner").wait_for()
                assert started == [("python", ["python", "matplotlib\nnumpy\nopenpyxl\npandas"])], started
                state.update(installed=True, running=False, packages={"matplotlib", "numpy", "openpyxl", "pandas"})
                card.get_by_text("✓").wait_for()
                assert not errors, errors
                context.close()
            browser.close()
        server.shutdown()
    app.automation.stop()
print("OK")
