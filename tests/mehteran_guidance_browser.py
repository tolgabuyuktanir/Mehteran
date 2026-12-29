"""Run with Playwright and local Chrome: python tests/mehteran_guidance_browser.py [folder for screenshots].

What the pages tell a person: a template's step says in the page's language what it does, with its instruction folded
under it; a changed instruction takes that sentence away. A failed run names the step, the reason and the next action.
A screen that is opened starts at its top; "back" returns to the old place.
"""

import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import templates, yamlio
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import ai, fake_cfg, ready_tools, workflow

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None


def until(page, script):
    """Waits until script is true (page.wait_for_function needs eval, which the page's policy forbids)."""
    end = time.time() + 10
    while not page.evaluate(script):
        assert time.time() < end, (script, page.evaluate("[location.hash, scrollY, document.documentElement.scrollHeight]"))
        page.wait_for_timeout(50)


with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:  # a last request may still write its state
    home = Path(tmp)
    engine = Engine(home, fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    (home / "templates").mkdir(exist_ok=True)
    own = home / "templates" / "own-summary.yaml"

    def write_own():
        data = yamlio.load(templates.read("builtin", "document-summary", home))
        own.write_text(yamlio.dump_readable({**data, "id": "own-summary"}), encoding="utf-8")

    flow = workflow(ai("first", "TASK:first") + ai("second", f"TASK:second FAIL=99:{tmp}/count", retries=0),
                    [("first.text", "second")])
    failed = engine.start(flow, {}, template="user:gone")
    assert engine.wait(failed, 30) == "failed"
    app = App(engine)
    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{port}/"
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                for width in (375, 1280):
                    write_own()
                    page = browser.new_page(locale="tr-TR", viewport={"width": width, "height": 800})
                    errors = []
                    page.on("pageerror", lambda err: errors.append(str(err)))

                    def shot(name):
                        if SHOTS:
                            page.screenshot(path=SHOTS / f"{name}-{width}.png", full_page=True)

                    # the steps of a template
                    page.goto(base + "#workflows/builtin/document-summary/steps")
                    step = page.locator(".step-item", has_text="Özetleri yaz")
                    step.get_by_text("Belgeyi dört uzunlukta özetler").wait_for()
                    assert not step.get_by_text("Task: Act as an expert").is_visible(), "The English instruction is folded"
                    shot("steps")
                    step.get_by_text("Modele giden talimat").click()
                    assert step.get_by_text("Task: Act as an expert").is_visible()

                    # an own workflow: another instruction takes the sentence away, also in the file
                    page.goto(base + "#workflows/user/own-summary/steps")
                    step = page.locator(".step-item", has_text="Özetleri yaz")
                    step.get_by_role("button", name="Talimatı düzenle", include_hidden=True).wait_for(state="attached")
                    step.get_by_text("Modele giden talimat").click()
                    step.get_by_role("button", name="Talimatı düzenle").click()
                    step.locator("textarea").fill("Metni İngilizceye çevir.")
                    step.get_by_role("button", name="Kaydet").click()
                    step.locator(".step-about").wait_for(state="detached")
                    nodes = {n["id"]: n for n in yamlio.load(own.read_text(encoding="utf-8"))["nodes"]}
                    assert "description" not in nodes["summarise"] and nodes["verify"]["description"]["tr"]

                    # the visual editor: the same, and "Undo" brings the sentence back
                    if width > 1000:
                        page.goto(base + "#workflows/edit/user/own-summary")
                        page.locator(".canvas-tools").get_by_role("button", name="Sığdır").click()
                        page.locator("#workflow-editor .gnode[data-id=chapters]").click()
                        about = page.locator("#inspector .step-about")
                        about.get_by_text("Uzun belgenin her bölümünü").wait_for()
                        page.locator('#inspector [data-key="nodes.chapters.config.prompt"]').fill("Bölümü çevir.")
                        about.wait_for(state="detached")
                        page.locator("#ed-undo").click()
                        about.wait_for()
                        page.on("dialog", lambda dialog: dialog.accept())  # leaving with an unsaved copy

                    # a failed run
                    page.goto(base + f"#runs/{failed}")
                    notice = page.locator(".fail-notice")
                    notice.wait_for()
                    text = notice.inner_text()
                    assert "“second” adımı tamamlanamadı" in text and "fake failure" in text and "“Devam ettir”" in text, text
                    assert page.locator("#node-panel h3").first.inner_text() == "second", "The failed step is chosen"
                    shot("failed")
                    notice.get_by_role("button", name="Başka modelle devam et").click()
                    page.locator("#node-panel .switch-pick select").wait_for()
                    page.locator("#node-panel .icon-btn").click()  # closed by the user: it stays closed
                    page.get_by_text("Çizimde ya da ilerleme listesinde bir adım seçin").wait_for()
                    assert page.locator(".run-back").count() == 1

                    def unknown_model(route):
                        detail = route.fetch().json()
                        detail["nodes"]["second"].update(error="model_not_found", error_summary="model_not_found", error_help="model")
                        route.fulfill(json=detail)

                    page.route(f"**/api/runs/{failed}", unknown_model)
                    page.reload()
                    notice.get_by_text("Araç bu modeli tanımıyor").wait_for()
                    assert notice.get_by_role("button", name="Kuruluma git").count() == 0
                    page.unroute(f"**/api/runs/{failed}")

                    def signed_out(route):
                        detail = route.fetch().json()
                        detail["nodes"]["second"].update(error="Not logged in", error_summary="Not logged in", error_help="signin")
                        route.fulfill(json=detail)

                    page.route(f"**/api/runs/{failed}", signed_out)
                    page.reload()
                    notice.get_by_text("“Kurulum” sekmesinde").wait_for()
                    notice.get_by_role("button", name="Kuruluma git").click()
                    page.wait_for_url("**/#setup")

                    # the place on the page
                    page.goto(base + "#workflows")
                    if width < 861:  # the views are in the drawer
                        page.locator("#side-toggle").click()
                    page.locator(".view-tab").last.click()
                    if width < 861:
                        page.keyboard.press("Escape")
                    until(page, "document.documentElement.scrollHeight > 3000")
                    page.evaluate("scrollTo(0, 900)")
                    page.wait_for_timeout(200)  # as a person: the browser reports the scroll in its next frame
                    page.locator('.tab[data-tab="setup"]').click()
                    until(page, "location.hash === '#setup' && scrollY === 0")
                    page.go_back()
                    until(page, "location.hash === '#workflows' && Math.abs(scrollY - 900) < 60")
                    card = page.locator("#template-grid").get_by_role("button", name="Aç").last  # far down the list
                    card.scroll_into_view_if_needed()
                    page.wait_for_timeout(200)
                    low = page.evaluate("scrollY")
                    card.click()
                    until(page, "location.hash.endsWith('/run') && scrollY === 0")
                    page.go_back()
                    until(page, f"location.hash === '#workflows' && Math.abs(scrollY - {low}) < 60")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    assert not errors, errors
                    page.close()
                    print(f"{width}px: steps, changed instruction, failed run and place on the page passed", flush=True)
                browser.close()
        finally:
            server.shutdown()
            app.automation.stop()
