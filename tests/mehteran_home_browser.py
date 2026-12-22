"""Run with Playwright and local Chrome: python tests/mehteran_home_browser.py [folder for screenshots].

The first screen has one place to start: what is written in it finds the ready workflows that fit, else a new one can be
built; the choices are one line and can be closed. The last runs are in sight without scrolling. A card says what a run
gives. The editor opens with the whole flow in sight, no two steps on each other.
"""

import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import templates, yamlio
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
FITS = {  # a sentence, and the workflow that must be among the ones found for it (None: nothing may be found)
    "Toplantı notlarını yüklerim; kararları tablo olarak çıkarsın": "meeting-minutes-actions",
    "kira sözleşmemdeki riskli maddeleri bul": "contract-risk-review", "tezimi değerlendir": "thesis-chapter-feedback",
    "belgeyi özetle": "document-summary", "KODUMU İNCELE": "code-review", "sat": "sat-math-solver",
    "summarize a pdf": "document-summary", "find a hotel in Rome": "stay-search",
    "köpeğime mama öner": None, "hava durumu": None, "what is the weather": None, "bana yardım et": None}
# The boxes outside the canvas or under its tools, and the pairs of boxes that lie on each other.
BOARD = """() => {
  const area = document.querySelector('.ed-stage .gcanvas').getBoundingClientRect(), tools = document.querySelector('.canvas-tools').getBoundingClientRect();
  const boxes = [...document.querySelectorAll('.ed-stage .gnode')].map((el) => el.getBoundingClientRect());
  const meet = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  return {count: boxes.length, zoom: Number(document.querySelector('.ed-stage .gcanvas').style.getPropertyValue('--zoom')),
    out: boxes.filter((b) => b.left < area.left || b.right > area.right || b.top < area.top || b.bottom > area.bottom || meet(b, tools)).length,
    laps: boxes.flatMap((a, i) => boxes.slice(i + 1).filter((b) => meet(a, b))).length};
}"""

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:  # a last request may still write its state
    home = Path(tmp)
    engine = Engine(home, fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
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
                    page = browser.new_page(locale="tr-TR", viewport={"width": width, "height": 800})
                    page.set_default_timeout(10000)
                    errors, runs = [], []
                    page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))
                    page.route("**/api/runs", lambda route: route.fulfill(json=runs))  # noqa: B023

                    def shot(name):
                        if SHOTS:
                            page.screenshot(path=SHOTS / f"home-{name}-{width}.png")

                    # a new user: one box, its choices in it, the templates under it
                    page.goto(base + "#workflows")
                    card = page.locator(".tpl-card", has_text="Sözleşme risk incelemesi").first
                    card.wait_for()
                    choices, box = page.locator("#welcome-line"), page.locator("#describe-box-text")
                    choices.get_by_role("button", name="Örnek belgeyle deneyin").wait_for()
                    assert page.locator("#library form").count() == 1
                    assert "Sonuç: Riskli hükümler raporu · Word, HTML, Markdown" in card.inner_text(), card.inner_text()
                    assert "model çağrısı" not in card.inner_text()
                    shot("new")

                    # the card's menu
                    menu = card.locator(".wf-more")
                    menu.locator("summary").click()
                    menu.get_by_role("menuitem", name="Görsel düzenleyicide aç").wait_for()
                    page.keyboard.press("Escape")
                    menu.get_by_role("menuitem", name="Görsel düzenleyicide aç").wait_for(state="hidden")

                    # a sentence: the ready workflows; the choices make room and come back
                    for text, wanted in FITS.items():
                        found = page.evaluate("(text) => fittingWorkflows(text).map((item) => item.id)", text)
                        assert len(found) <= 3 and (wanted in found if wanted else not found), (text, found)
                    box.fill("köpeğime mama öner")
                    page.get_by_text("Uyan hazır bir iş akışı bulunamadı").wait_for()
                    assert choices.is_hidden()
                    box.fill("kira sözleşmemdeki riskli maddeleri bul")
                    hint = page.locator(".describe-hint", has_text="Sözleşme risk incelemesi")
                    hint.wait_for()
                    shot("typed")
                    hint.click()
                    page.wait_for_url("**/#workflows/builtin/contract-risk-review/run")
                    page.go_back()
                    hint.wait_for()  # the text is kept
                    box.fill("")
                    choices.wait_for()
                    choices.get_by_role("button", name="Veri ya da tablo incele").click()
                    page.locator(".tpl-card", has_text="Tablo (CSV / Excel) analizi").wait_for()
                    assert page.locator(".tpl-card", has_text="Kod incelemesi").count() == 0

                    # a user who comes back: the last runs without scrolling, no sample document
                    runs[:] = [{"id": "old-run", "template": "builtin:document-summary", "created": 1700000000, "status": "succeeded",
                                "workflow_name": "Document summary", "main_input": "report.pdf"}]
                    page.reload()
                    recent = page.locator(".recent-item")
                    recent.wait_for()
                    choices.locator(".chip").first.wait_for()
                    assert recent.bounding_box()["y"] + 40 < 800, recent.bounding_box()
                    assert choices.get_by_role("button", name="Örnek belgeyle deneyin").count() == 0
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"
                    shot("back")
                    if width == 1280:  # closed for good, on the server
                        choices.get_by_role("button", name="Bir daha gösterme").click()
                        choices.locator(".chip").first.wait_for(state="detached")
                        page.reload()
                        recent.wait_for()
                        page.wait_for_timeout(500)
                        assert choices.locator(".chip").count() == 0

                    # the editor: long flows go in rows; a phone shows their beginning
                    flows = ["document-summary", "answer-key-verification", "question-variants-from-references", "ai-news-bulletin", "flashcards"]
                    for flow in flows:
                        page.goto(base + f"#workflows/edit/builtin/{flow}")
                        page.locator("#board-status", has_text="geçerli").wait_for()
                        page.wait_for_timeout(200)
                        board = page.evaluate(BOARD)
                        steps = len(yamlio.load(templates.read("builtin", flow, home))["nodes"])
                        assert board["count"] == steps and board["laps"] == 0 and board["zoom"] >= 0.75, (flow, board)
                        assert width < 1000 or board["out"] == 0, (flow, board)
                        assert not page.evaluate("Editor.dirty()"), "An automatic layout is not a change"
                    shot("editor")
                    assert not errors, errors
                    page.close()
                    print(f"{width}px: the box, its suggestions and choices, cards, last runs and editor passed", flush=True)
                browser.close()
        finally:
            server.shutdown()
            app.automation.stop()
