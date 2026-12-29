"""Run with Playwright and local Chrome: python tests/mehteran_library_browser.py."""

import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

with TemporaryDirectory() as folder:
    engine = Engine(Path(folder), fake_cfg())
    engine.tool_states = ready_tools
    app = App(engine)
    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                for locale, expected in (("tr-TR", "hukuki veya teknik bilgisi olmayan biri"),
                                         ("en-US", "a person with no legal or technical background"),
                                         ("de-DE", "a person with no legal or technical background")):
                    page = browser.new_page(locale=locale)
                    page.goto(f"http://127.0.0.1:{port}/#workflows/builtin/document-explainer/run")
                    assert page.locator("#in-reader").input_value() == expected
                    page.close()
                for width in (375, 1280):
                    page = browser.new_page(viewport={"width": width, "height": 800}, locale="tr-TR")
                    run = {"id": "old-run", "template": "builtin:document-summary", "created": 1700000000, "status": "succeeded",
                           "workflow_name": "Document summary", "main_input": "report.pdf"}
                    page.route("**/api/runs", lambda route: route.fulfill(json=[run]))
                    page.goto(f"http://127.0.0.1:{port}/#workflows")
                    page.wait_for_load_state("networkidle")
                    recent = page.locator(".recent-item")
                    recent.first.wait_for(timeout=10000)  # the library draws after the templates and runs load
                    assert recent.count() == 1
                    assert page.locator(".recent-item").get_by_role("button", name="Yeniden çalıştır").count() == 1, "A finished run offers Run again"
                    search = page.locator("#template-search")
                    if width < 861:  # the search and the views are in the drawer
                        page.locator("#side-toggle").click()
                    search.fill("document-summary")
                    assert recent.count() == 1, "Searching hides matching recent runs"
                    assert page.locator("#library-count").inner_text() == "", "Runs are not counted as workflows"
                    search.fill("no match here")
                    assert recent.count() == 0
                    page.locator(".view-tab").last.click()
                    search.fill("document")
                    page.locator("#template-grid .tpl-card").first.wait_for()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    print(f"{width}px OK")
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            app.automation.stop()
