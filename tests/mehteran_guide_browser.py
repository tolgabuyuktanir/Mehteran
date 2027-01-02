"""Run with Playwright and local Chrome: python tests/mehteran_guide_browser.py [screenshot folder].

The footer and the user guide: the footer's links, every page of the guide in English and Turkish with each link to another
page (and to a heading in it), the search, the link to the website, and no sideways scrolling, on a wide screen and on a phone.
"""

import json
import os
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mehteran.engine import Engine
from mehteran.i18n import UI
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
SITE = "https://tolgabuyuktanir.github.io/Mehteran/"
REPO = "https://github.com/tolgabuyuktanir/Mehteran"
PAGES = ["README"] + [name for group in json.loads((ROOT / "docs/sidebar.json").read_text(encoding="utf-8")) for name in group["pages"]]
# The lead integrates these texts into the locale catalogs.
staged = ROOT / "scratchpad" / "i18n-bug-report.json"
if staged.exists():
    UI.update(json.loads(staged.read_text(encoding="utf-8")))
# Opens every page, then every link to another page; gives the links whose page or heading does not exist.
WALK = """() => {
  const bad = [];
  let links = 0;
  for (const id of guide.pages.keys()) {
    showGuidePage(id);
    const pane = document.querySelector("#guide-page");
    if (!pane.querySelector("h1") || pane.querySelector("a[href*='guide.invalid']")) bad.push(id);
    const prose = pane.querySelector(".docs-page").cloneNode(true);
    prose.querySelectorAll("code, pre").forEach((el) => el.remove());
    if (/\\]\\(|!\\[|\\*\\*|<img/.test(prose.textContent)) bad.push(id + ": raw Markdown");
    const count = pane.querySelectorAll(".docs-page .linkish").length;
    for (let i = 0; i < count; i++) {
      showGuidePage(id);
      const link = document.querySelectorAll("#guide-page .docs-page .linkish")[i];
      let asked = null;
      const real = showGuidePage;
      window.showGuidePage = (to, hash) => { asked = [to, hash]; };
      link.click();
      window.showGuidePage = real;
      links++;
      if (!asked || !guide.pages.has(asked[0])) { bad.push(`${id} -> ${asked}`); continue; }
      showGuidePage(...asked);
      if (asked[1] && ![...document.querySelectorAll("#guide-page [data-slug]")].some((el) => el.dataset.slug === asked[1])) bad.push(`${id} -> ${asked.join("#")}`);
    }
  }
  return {bad, links};
}"""

with TemporaryDirectory() as folder:
    os.environ["MEHTERAN_HOME"] = folder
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
                for width, locale, scheme in ((1280, "tr-TR", "light"), (390, "en-US", "dark"), (390, "ar", "light")):
                    page = browser.new_page(viewport={"width": width, "height": 850}, locale=locale, color_scheme=scheme)
                    errors = []
                    page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))

                    def shot(name, page=page, label=f"{width}-{locale}"):
                        if SHOTS:
                            SHOTS.mkdir(parents=True, exist_ok=True)
                            page.screenshot(path=SHOTS / f"guide-{label}-{name}.png")

                    page.goto(f"http://127.0.0.1:{port}/#setup")
                    foot = page.locator("#footer")
                    page.locator("#setup-find").wait_for()
                    if width < 861:  # the foot of the side panel, which is a drawer
                        page.locator("#side-toggle").click()
                    foot.locator("#about-open").click()
                    foot.locator(".about-links a").first.wait_for()
                    language = "tr" if locale == "tr-TR" else "en"
                    site = SITE + ("tr/" if language == "tr" else "")
                    assert foot.locator(".about-links a").evaluate_all("(all) => all.map((a) => a.href)") == [site, REPO]
                    assert folder in foot.locator(".foot-path").inner_text()
                    shot("footer")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "no sideways scrolling"

                    if locale == "en-US":
                        page.route("**/api/bug-report", lambda route: route.fulfill(json={"text": "## System\nFake details"}))
                        report_button = foot.locator("#bug-report-open")
                        report_button.focus()
                        report_button.press("Enter")
                        drawer = page.get_by_role("dialog", name="Report a problem")
                        happened = drawer.get_by_label("What happened?")
                        assert happened.evaluate("(el) => el === document.activeElement")
                        happened.fill("A step stopped.")
                        text = drawer.get_by_label("Report text")
                        text.fill("Edited details")
                        page.evaluate("""() => {
                          Object.defineProperty(navigator, "clipboard", {value: {
                            writeText: async (text) => { window.copiedReport = text; }
                          }});
                          window.open = (url) => { window.issueURL = url; };
                        }""")
                        drawer.get_by_role("button", name="Copy", exact=True).click()
                        expected = "## What happened?\n\nA step stopped.\n\nEdited details"
                        assert page.evaluate("window.copiedReport") == expected
                        issue = drawer.get_by_role("button", name="Open a GitHub issue")
                        issue.click()
                        assert page.evaluate("new URL(window.issueURL).searchParams.get('body')") == expected
                        assert page.evaluate("new URL(window.issueURL).pathname") == "/tolgabuyuktanir/Mehteran/issues/new"
                        text.fill("ç🚀" * 3000)
                        issue.click()
                        drawer.get_by_text("The GitHub draft is shortened.", exact=False).wait_for()
                        assert len(page.evaluate("window.issueURL")) <= 7000
                        assert page.evaluate("window.copiedReport").endswith("ç🚀" * 3000)
                        happened.press("Escape")
                        drawer.wait_for(state="hidden")
                        assert foot.locator("#about-open").evaluate("(el) => el === document.activeElement")
                        foot.locator("#about-open").click()

                    foot.locator(".about-links .linkish").first.click()
                    pane = page.locator("#guide-page")
                    pane.locator("h1").wait_for()
                    assert page.locator("#reader-tools a").get_attribute("href") == site + "docs/"
                    assert page.evaluate("[...guide.pages.keys()]") == PAGES
                    shot("home")
                    if width == 1280 or locale == "en-US":
                        walk = page.evaluate(WALK)
                        assert not walk["bad"] and walk["links"] > 100, walk

                    # The search names the pages that hold every word, in any case and without accents.
                    if width == 390:
                        page.locator(".guide-side summary").click()
                    search = page.locator("#guide-search")
                    search.fill("TYPST pandoc")
                    found = page.locator("#guide-nav .guide-link")
                    assert 1 < found.count() < len(PAGES) and "ypst" in found.first.inner_text()
                    shot("search")
                    found.first.click()
                    assert "ypst" in pane.inner_text()
                    if width == 390:
                        page.locator(".guide-side summary").click()
                    search.fill("qqqzzz")
                    page.locator("#guide-nav [role=status]").wait_for()
                    search.fill("")
                    page.locator("#guide-nav .guide-link", has_text="Python").first.click()
                    assert page.locator("#reader-tools a").get_attribute("href") == site + "docs/reference/python-steps/"
                    shot("page")
                    assert page.evaluate("document.querySelector('#guide-page').scrollWidth <= document.querySelector('#guide-page').clientWidth"), "the page fits"

                    # The figures of a page: drawn with their own colours, with a caption; on a phone only the figure scrolls sideways.
                    page.evaluate("showGuidePage('reference/architecture')")
                    widths = pane.locator(".guide-figure img").evaluate_all("(all) => Promise.all(all.map((img) => img.decode().then(() => img.naturalWidth)))")
                    assert widths == [760] * 2, widths
                    assert all(pane.locator(".guide-figure figcaption").all_inner_texts()) and all(pane.locator(".guide-figure img").evaluate_all("(all) => all.map((img) => img.alt)"))
                    assert page.evaluate("document.querySelector('#guide-page').scrollWidth <= document.querySelector('#guide-page').clientWidth"), "the page with figures fits"
                    pane.locator(".guide-figure").nth(1).scroll_into_view_if_needed()
                    shot("figure")

                    # The reader is the plain one again after the guide.
                    page.locator("#reader-close").click()
                    page.locator(".guide").wait_for(state="detached")

                    # A player of the band, on a step: it opens the page of the band, with every player and instrument.
                    page.goto(f"http://127.0.0.1:{port}/#workflows/builtin/document-explainer/steps")
                    page.locator(".step-head .band-open").first.click()
                    pane.locator(".guide-player").first.wait_for()
                    assert page.evaluate("guide.page") == "reference/the-band" and pane.locator(".guide-player").count() == 14
                    shot("band")
                    page.locator("#reader-close").click()
                    assert not errors, errors
                    page.close()
                    print(f"{width}px {locale} OK")
                browser.close()
        finally:
            server.shutdown()
