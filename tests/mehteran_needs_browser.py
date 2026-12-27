"""Run with Playwright and local Chrome: python tests/mehteran_needs_browser.py [screenshot folder].

A workflow whose steps need tools that are not installed: "Start" names them first, installs them after the user agreed
and then starts the run; "Cancel" starts nothing, "Start without them" starts at once, a failed install can be tried
again, and a run that failed for a missing tool gets it from its own page and goes on. The installs are fakes.
"""

import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import needs, pandoc
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools, workflow

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
FLOW = workflow("  - {id: read, type: document.extract, label: Read the report, config: {file: \"{{inputs.doc}}\"}}\n"
                "  - {id: save, type: document.export, label: Save the book, config: {formats: [epub, pdf]}}\n",
                [("read", "save")], inputs="  - {id: doc, type: file, label: Report}\n")

with TemporaryDirectory() as tmp:
    home = Path(tmp) / "home"
    engine = Engine(home, fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    (home / "templates").mkdir(parents=True, exist_ok=True)
    (home / "templates" / "book.yaml").write_text(FLOW, encoding="utf-8")
    report = Path(tmp) / "report.txt"
    report.write_text("# Drums\n\nThey are loud.\n", encoding="utf-8")
    have, jobs, log, fails = set(), {}, [], set()

    def install(key, args):  # ready a moment later, or failed
        log.append(key)
        jobs[f"local:{key}"] = time.monotonic() + 1.2
        return {"message": "Installing"}

    def info(key):
        if key not in jobs:
            return None
        running, name = time.monotonic() < jobs[key], key.partition(":")[2]
        if not running and name not in fails:
            have.add(name)
        return {"running": running, "code": None if running else int(name in fails), "log": "no space left on device"}

    fake = {name: (lambda name=name: name in have) for name in needs.READY}
    with Server(("127.0.0.1", 0), None) as server, mock.patch.dict(needs.READY, fake), mock.patch.object(app, "_local_job", install), \
            mock.patch.object(app.jobs, "info", info), mock.patch.object(pandoc, "export", lambda *a, **k: b"epub"), \
            mock.patch("mehteran.pandoc.binary", lambda: (Path("pandoc") if "pandoc" in have else None, None)), \
            mock.patch("mehteran.typst.binary", lambda: (Path("typst") if "typst" in have else None, None)), \
            mock.patch("mehteran.typst.to_pdf", lambda *a, **k: b"%PDF-1.4"):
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
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(SHOTS / f"needs-{name}.png"))

            def start():
                page.goto("about:blank")  # a fresh page: the form of the last run is not on it any more
                page.goto(f"http://127.0.0.1:{port}/#workflows/user/book/run")
                page.locator(".run-form input[type=file]").first.set_input_files(str(report))
                page.locator(".run-start button").click()

            # cancelled: nothing is installed, nothing runs, and "Start" can be pressed again
            start()
            dialog.locator(".need-row").first.wait_for()
            assert dialog.locator(".need-row b").all_inner_texts() == ["Save EPUB, read .odt and .rtf", "Save as PDF"]
            assert "Save the book" in dialog.locator(".need-row").first.inner_text()
            shot("ask")
            dialog.get_by_role("button", name="Cancel").click()
            page.locator(".run-start button:enabled").wait_for()
            assert not log and not engine.list()

            # one install fails: it says why, the other one stays, and a second try starts the run
            fails.add("typst")
            page.locator(".run-start button").click()
            dialog.get_by_role("button", name="Install and start").click()
            dialog.locator('[data-id="pandoc"] .spinner').wait_for()
            shot("installing")
            dialog.get_by_text("Not installed").wait_for()
            assert "no space left" in dialog.locator(".log").inner_text() and dialog.locator(".badge.good").count() == 1
            assert log == ["pandoc", "typst"] and not engine.list()
            shot("failed")
            fails.clear()
            dialog.get_by_role("button", name="Install and start").click()
            page.locator(".badge", has_text="Succeeded").first.wait_for()
            assert log == ["pandoc", "typst", "typst"] and len(engine.list()) == 1

            # nothing is missing: no question
            start()
            page.locator(".badge", has_text="Succeeded").first.wait_for()
            assert len(engine.list()) == 2 and len(log) == 3

            # without them: the step fails, and its own page installs the tool and goes on
            have.clear()
            jobs.clear()
            start()
            dialog.get_by_role("button", name="Start without them").click()
            page.locator(".fail-need").wait_for()
            shot("run-failed")
            page.locator(".fail-need").click()
            dialog.get_by_role("button", name="Install and resume").wait_for()
            assert dialog.locator(".need-row b").all_inner_texts() == ["Save EPUB, read .odt and .rtf"]
            assert dialog.get_by_role("button", name="Start without them").count() == 0
            dialog.get_by_role("button", name="Install and resume").click()
            page.locator(".fail-need").wait_for(state="detached")
            page.locator(".fail-need").wait_for()  # the same step needs the second tool now
            page.locator(".fail-need").click()
            dialog.get_by_role("button", name="Install and resume").click()
            page.locator(".badge", has_text="Succeeded").first.wait_for()
            assert log[3:] == ["pandoc", "typst"], log
            assert errors == [], errors
            browser.close()
        server.shutdown()
print("ok")
