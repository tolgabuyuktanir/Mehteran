"""Run with Playwright and local Chrome: python tests/mehteran_refine_browser.py [folder for screenshots].

The "Check and correct" step: added in the editor with its two models, the models in the estimate, the notice with the
problems that are left on the run page, and the model that checks switched while it waits for its usage limit.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import yamlio
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import ai, fake_cfg, ready_tools, workflow

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
PASSED = '{"passed": true, "issues": []}'
FOUND = json.dumps({"passed": False, "issues": ["Tarih kaynakta 2024, metinde 2025."]}, ensure_ascii=False)

with TemporaryDirectory() as tmp:
    home = Path(tmp)
    (home / "templates").mkdir()
    reviews = home / "reviews"
    config = {"provider": "fake", "review_provider": "claude",
              "prompt": f"TASK:text {{{{inputs.topic}}}} ANSWER=First ONFIX=Corrected REVIEW={reviews.as_posix()}"}
    inputs = "  - {id: topic, type: text, default: rain}\n"
    (home / "templates" / "checked.yaml").write_text(
        workflow(f"  - {{id: r, type: ai.refine, label: {{tr: Özet, en: Summary}}, config: {json.dumps(config)}}}\n", [], inputs=inputs)
        .replace("id: test-flow", "id: checked"), encoding="utf-8")
    engine = Engine(home, fake_cfg(), quota_delay=120)
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                for width in (375, 1280):
                    plain = home / "templates" / "plain.yaml"
                    plain.write_text(workflow(ai("a", "Write about {{inputs.topic}}", "\"{{inputs.model}}\""), [],
                                              inputs=inputs + "  - {id: model, type: provider, default: fake}\n")
                                     .replace("id: test-flow", "id: plain"), encoding="utf-8")
                    page = browser.new_page(locale="tr-TR", viewport={"width": width, "height": 900})
                    page.set_default_timeout(10000)
                    errors = []
                    page.on("pageerror", lambda err: errors.append(str(err)))

                    def shot(name):
                        if SHOTS:
                            page.screenshot(path=SHOTS / f"{name}-{width}.png", full_page=True)

                    def fits():
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"

                    # the estimate: both models, two calls
                    page.goto(f"http://127.0.0.1:{port}/#workflows/user/checked/run")
                    estimate = page.locator(".run-estimate")
                    estimate.locator(".estimate-steps").wait_for(state="attached")
                    page.evaluate("document.querySelectorAll('details').forEach((d) => { d.open = true; })")
                    estimate.get_by_text("(denetleyen model)").wait_for()
                    assert estimate.locator(".estimate-models li").count() == 2
                    shot("estimate")
                    fits()

                    # problems that are left: a notice over the result, and the list to read
                    reviews.write_text("\n".join([FOUND] * 3), encoding="utf-8")
                    run_id = engine.start((home / "templates" / "checked.yaml").read_text(encoding="utf-8"))
                    assert engine.wait(run_id, 60) == "succeeded", engine.get(run_id)["nodes"]
                    page.goto(f"http://127.0.0.1:{port}/#runs/{run_id}")
                    notice = page.locator(".refine-left")
                    notice.wait_for()
                    page.wait_for_timeout(300)
                    shot("left")
                    fits()
                    notice.get_by_role("button", name="Oku").click()
                    page.locator("#reader").get_by_text("Tarih kaynakta 2024").wait_for()
                    page.locator("#reader-close").click()

                    # nothing left: no notice
                    reviews.write_text(PASSED, encoding="utf-8")
                    run_id = engine.start((home / "templates" / "checked.yaml").read_text(encoding="utf-8"))
                    assert engine.wait(run_id, 60) == "succeeded", engine.get(run_id)["nodes"]
                    page.goto(f"http://127.0.0.1:{port}/#runs/{run_id}")
                    page.locator(".results-box").wait_for()
                    assert page.locator(".refine-left").count() == 0

                    # the editor: the step from the palette, its criteria and its second model, saved
                    if width > 1000:
                        page.goto(f"http://127.0.0.1:{port}/#workflows/edit/user/plain")
                        page.locator(".gnode, [data-id=a]").first.wait_for()
                        page.locator("#palette .pal-add").click()
                        page.locator('#palette [data-type="ai.refine"]').click()
                        box = page.locator(".node-settings.simple")
                        box.get_by_text("Denetim ölçütleri").wait_for()
                        area = box.locator("textarea")
                        area.nth(0).fill("Kısalt.")
                        area.nth(1).fill("En çok 200 kelime.")
                        box.locator("fieldset.role-pick", has_text="Denetleyen model").locator("select").first.select_option("claude")
                        page.wait_for_timeout(500)
                        shot("editor")
                        page.locator("#ed-save").click()
                        for _ in range(50):
                            saved = [n for n in yamlio.load(plain.read_text(encoding="utf-8"))["nodes"] if n["type"] == "ai.refine"]
                            if saved:
                                break
                            page.wait_for_timeout(100)
                        assert saved and saved[0]["config"] == {"provider": "{{inputs.model}}", "prompt": "Kısalt.",
                            "criteria": "En çok 200 kelime.", "review_provider": "claude", "max_checks": 3}, saved

                    # the model that checks is at its limit: the page names it, and only it is changed (last: the limit stays known)
                    if width > 1000:
                        reviews.write_text(f"QUOTA\n{PASSED}", encoding="utf-8")
                        run_id = engine.start((home / "templates" / "checked.yaml").read_text(encoding="utf-8"))
                        page.goto(f"http://127.0.0.1:{port}/#runs/{run_id}")
                        waiting = page.locator(".quota-row")
                        waiting.wait_for()
                        assert "claude" in waiting.inner_text(), waiting.inner_text()
                        assert page.locator(".timeline .parts").count() == 0, "A check is not a part of a loop"
                        waiting.get_by_role("button").click()
                        page.locator("#node-panel .switch-pick select").select_option("fake/large")
                        shot("switch")
                        page.locator("#node-panel .switch-go").click()
                        if page.locator("#confirm-dialog").is_visible():
                            page.locator("#confirm-dialog button[type=submit]").click()
                        assert engine.wait(run_id, 60) == "succeeded", engine.get(run_id)["nodes"]
                        assert engine.get(run_id)["providers"] == {"r": "fake", "r:review": "fake/large"}, engine.get(run_id)["providers"]
                    assert not errors, errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
print("ok")
