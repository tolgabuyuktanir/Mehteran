"""Run with Playwright and local Chrome: python tests/mehteran_setup_browser.py [screenshot folder].

The Setup tab's "Local models": the installed models, a download from Ollama and one from Hugging Face (a link, search
words, a model that cannot be downloaded), its progress in the row, the chat with the new model, the delete question, and
the overview of the Setup tab (the search, and every part with its state) and each part with its link back, without sideways
scrolling, on a wide screen and on a phone. Ollama and huggingface.co are fakes.
"""

import os
import re
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_fake_ollama import FakeOllama
from mehteran import huggingface, localtools, ollama, settings
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
GB = 1024 ** 3
REPO = "some-publisher/A-Model-With-A-Long-Name-7B-Instruct-GGUF"
FILES = {"A-Model-With-A-Long-Name-7B-Instruct-" + tag + ".gguf": int(size * GB) for tag, size in
         (("Q2_K", 2.8), ("Q4_K_M", 4.4), ("Q5_K_M", 5.1), ("Q8_0", 7.6), ("f16", 14.2))}


def hugging_face(path):
    if path.startswith("/api/models?"):
        return [] if "nothing" in path else [{"id": REPO, "downloads": 1234567}, {"id": "other/Model-GGUF", "downloads": 12}]
    if path.startswith("/v2/"):
        return {"layers": [{"size": int(4.4 * GB)}]}
    if REPO in path or "gated/" in path:
        split = [{"rfilename": f"Model-BF16-0000{n}-of-00002.gguf", "size": GB} for n in (1, 2)]
        return {"gated": "gated/" in path, "siblings": [{"rfilename": n, "size": s} for n, s in FILES.items()] + split}
    raise huggingface.HuggingFaceError("Hugging Face: not found", 404)


with TemporaryDirectory() as folder:
    fake = FakeOllama().start()
    fake.pull_delay = 0.1
    os.environ["MEHTERAN_HOME"] = folder
    cfg = fake_cfg()
    cfg["providers"].update(settings.own_providers())  # Ollama, as in the real program
    engine = Engine(Path(folder), cfg)
    engine.tool_states = ready_tools
    app = App(engine)
    with Server(("127.0.0.1", 0), None) as server, \
            mock.patch.dict(os.environ, {"MEHTERAN_OLLAMA_URL": fake.url}), \
            mock.patch.object(huggingface, "_get", hugging_face), \
            mock.patch.object(localtools, "memory", return_value=16 * GB), mock.patch.object(ollama, "memory", return_value=16 * GB):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                for width, locale, scheme in ((1280, "tr-TR", "light"), (390, "en-US", "dark"), (390, "ar", "light")):
                    fake.models["doomed:1b"] = GB
                    page = browser.new_page(viewport={"width": width, "height": 850}, locale=locale, color_scheme=scheme)
                    errors = []
                    page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))

                    def shot(name, page=page, label=f"{width}-{locale}"):
                        if SHOTS:
                            SHOTS.mkdir(parents=True, exist_ok=True)
                            page.locator(".models-section").screenshot(path=SHOTS / f"setup-{label}-{name}.png")

                    # The chat was open before, with something unsent: "Chat" on a model must still choose that model.
                    page.goto(f"http://127.0.0.1:{port}/#chat")
                    page.locator("#chat-input").fill("my draft")
                    page.goto(f"http://127.0.0.1:{port}/#setup/unknown")  # an address nobody knows: the overview
                    # the links to the parts: in the side panel; on a phone (the panel is a drawer) on the overview
                    links = "#setup-nav [data-part{}]" if width < 861 else "#side-setup [data-side-part{}]"
                    nav, parts = page.locator("#setup-nav a" if width < 861 else "#side-setup a:not([data-side-part=''])"), page.locator("#setup .setup-part")
                    back, find = page.locator("#setup-back"), page.locator("#setup-find input")
                    nav.first.wait_for()
                    assert nav.count() == 10 and parts.count() == 11, "the search opens the eleventh part"
                    assert page.locator("#setup-nav").is_visible() is (width < 861), "the parts are listed once"
                    assert find.is_visible() and not back.is_visible() and page.locator("#setup .setup-part:visible").count() == 0
                    page.wait_for_function("() => [...document.querySelectorAll('#setup-nav .setup-state')].every(e => e.textContent.trim())", timeout=15000)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "the overview scrolls the page sideways"
                    if SHOTS:
                        SHOTS.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=SHOTS / f"setup-{width}-{locale}-overview.png", full_page=True)
                    for i, part in enumerate(("accounts", "models", "workflows", "connections", "skills", "plugins", "hooks", "tools", "background", "keys")):
                        nav.nth(i).click()
                        page.locator(f"#setup .setup-part[data-part={part}]").wait_for()
                        assert page.locator("#setup .setup-part:visible").count() == 1 and not find.is_visible(), "one part at a time"
                        if part == "tools":
                            page.locator(".tool-list .local-tool[data-id=browser]").wait_for()
                            assert page.locator(".tool-list .local-tool").count() == 12, "the PDF reader and the eleven small tools"
                            assert page.locator(".tool-list .local-tool[data-id=ollama]").count() == 0
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{part} scrolls the page sideways"
                        back.click()  # the focus goes to the link of the part that was open
                        page.wait_for_function("link => document.activeElement.matches(link)", arg=links.format("=" + part))
                    nav.nth(0).focus()
                    page.keyboard.press("Enter")
                    page.wait_for_function("() => location.hash === '#setup/accounts' && scrollY === 0 && document.activeElement.matches('[data-part=accounts] > h2')")
                    back.focus()
                    page.keyboard.press("Enter")
                    page.wait_for_function("link => location.hash === '#setup' && document.activeElement.matches(link)", arg=links.format("=accounts"))
                    page.goto(f"http://127.0.0.1:{port}/#setup/models")
                    folds = page.locator("#local-models .setup-tab")
                    tab = page.locator("#local-models .setup-seg button")
                    folds.first.wait_for(timeout=15000)
                    assert folds.count() == tab.count() == 3, "installed, from Ollama, from Hugging Face"
                    assert page.locator("#local-models .setup-tab:visible").count() == 1 and folds.nth(0).is_visible(), "the installed models are in sight"
                    assert page.locator("#local-models .pull-box").count() == 0, "a download that ended earlier is not shown again"
                    shot("folded")

                    tab.nth(1).click()
                    assert tab.nth(1).get_attribute("aria-pressed") == "true" and not folds.nth(0).is_visible()
                    assert page.locator("a[href='https://ollama.com/library']").is_visible()
                    custom = folds.nth(1).locator(".custom-model input")
                    for name, valid in (("qwen2.5:7b", True), ("hf.co/user/repo:Q4_K_M", True), ("evil.example/user/repo", False)):
                        custom.fill(name)
                        assert custom.evaluate("e => e.checkValidity()") is valid, name
                    shot("ollama")

                    tab.nth(2).click()
                    field, found = folds.nth(2).locator("input"), page.locator(".hf-found")
                    field.fill("nothing")
                    field.press("Enter")
                    found.get_by_text("nothing").wait_for()
                    field.fill("a long model")
                    field.press("Enter")
                    found.locator(".hf-repo").first.wait_for()
                    assert found.locator(".hf-repo").count() == 2
                    shot("results")
                    found.locator(".hf-repo").first.click()
                    rows = found.locator("tr")
                    rows.first.wait_for()
                    assert field.input_value() == REPO
                    assert "Q4_K_M" in rows.first.inner_text(), "the usual file is offered first"
                    assert rows.first.locator("button.primary").count() == 1
                    found.locator("summary").click()
                    assert rows.count() == 5 and found.locator("tr.too-big").count() == 1, "f16 needs more than 16 GB"
                    shot("files")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "the page scrolls sideways"
                    for row in (rows.first, rows.last):  # readable, and the button reachable without scrolling sideways
                        assert row.bounding_box()["height"] < 200, "a file name is broken into single letters"
                        box = row.locator("button").bounding_box()
                        assert box["x"] >= 0 and box["x"] + box["width"] <= width, "the download button is off the screen"

                    rows.first.locator("button").click()
                    page.locator(".pull-box").wait_for()
                    assert rows.first.locator("[data-pull]").count() == 1, "the row that was clicked shows the progress"
                    page.wait_for_timeout(1300)  # one poll later
                    assert re.search("[1-9٠-٩]", rows.first.locator("[data-pull]").inner_text())
                    shot("download")
                    found.locator("tr .badge.good").wait_for(timeout=15000)  # the card was drawn again: the list is still there
                    assert f"hf.co/{REPO}:Q4_K_M" in fake.models
                    assert field.input_value() == REPO

                    field.fill("https://huggingface.co/gated/model-GGUF")
                    field.press("Enter")
                    found.locator(".notice").wait_for()
                    assert found.locator("button").count() == 0, "a model that asks for permission has no download button"
                    shot("gated")

                    # Deleting asks in the page's own dialog.
                    tab.nth(0).click()
                    folds.nth(0).locator("li", has_text="doomed").locator(".btn.danger").click()
                    page.locator("#confirm-dialog .confirm-ok").click()
                    folds.nth(0).locator("li", has_text="doomed").wait_for(state="detached")
                    assert "doomed:1b" not in fake.models

                    # The next step after a download: a new conversation with that model.
                    page.locator(".pull-box button").click()
                    page.locator("#chat-head-pick .chat-pick-btn").wait_for()
                    assert "#chat" in page.url and REPO in page.locator("#chat-head-pick .chat-pick-btn").get_attribute("aria-label")
                    assert page.locator("#chat-input").input_value() == "my draft"
                    assert not errors, errors
                    fake.models.pop(f"hf.co/{REPO}:Q4_K_M")
                    page.close()
                    print(f"{width}px {locale} OK")

                # A new copy: the first question stands on the overview, before the search; it leaves when all is ready.
                page = browser.new_page(viewport={"width": 1280, "height": 850}, locale="en-US")
                ready = page.request.get(f"http://127.0.0.1:{port}/api/tools", headers={"X-Token": app.token}).json()
                answer = [{**ready, "primary": "", "tools": [{**tool, "signed_in": False} for tool in ready["tools"]]}]
                page.route("**/api/tools", lambda route: route.fulfill(json=answer[0]))
                page.goto(f"http://127.0.0.1:{port}/")
                page.locator("#setup-start .primary-choice").first.wait_for()
                assert page.url.endswith("#setup") and page.locator(".primary-choice").count() == 4
                assert page.locator("#setup-start").bounding_box()["y"] < page.locator("#setup-find").bounding_box()["y"]
                if SHOTS:
                    page.screenshot(path=SHOTS / "setup-first.png", full_page=True)
                page.locator("#side-setup [data-side-part=accounts]").click()
                page.locator("[data-part=accounts] .primary-choice").first.wait_for()  # the part is not empty then
                page.locator("#setup-back").click()
                page.locator("#setup-start .primary-choice").first.wait_for()
                answer[0] = ready
                page.locator("#tools-refresh").click()
                page.locator("#setup-start:empty").wait_for(state="attached")
                page.close()
                print("first start OK")
                browser.close()
        finally:
            server.shutdown()
            app.automation.stop()
            fake.stop()
