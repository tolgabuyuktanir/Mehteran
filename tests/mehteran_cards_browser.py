"""Run with Playwright and local Chrome: python tests/mehteran_cards_browser.py [screenshot folder].

The user's own models on the Setup tab (ui/cards.js): a ComfyUI workflow is added in two steps, its trial makes it "tried", a workflow with a node
that is not ComfyUI's own asks first, a workflow whose text Mehteran does not find has nothing chosen for the user, a file that is no workflow and a card that cannot be read say so, and one is removed. Then the editor offers
the models in an image step and a video step and keeps the choice. On a wide screen and on a phone, without sideways scrolling. ComfyUI is a fake.
"""

import json
import os
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_mehteran_comfyui import PICTURE, VIDEO, Comfy
from mehteran import comfyui
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools, workflow

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
ODD = {**PICTURE, "20": {"class_type": "SomebodysNode", "inputs": {}}}
# no link says which of the two texts is the wanted one
UNFOUND = {**PICTURE, "3": {"class_type": "KSampler", "inputs": {"seed": 5, "steps": 20, "latent_image": ["5", 0]}}}
BAD_NAME = 'Boat <img src=x onerror="window.bad=1">'

comfyui.POLL = 0.05
for width, locale, scheme in ((1280, "tr-TR", "light"), (390, "en-US", "dark"), (390, "ar", "light")):
    with TemporaryDirectory() as folder:
        comfy = Comfy()
        comfy.module["SomebodysNode"] = "custom_nodes.somebody"
        os.environ["MEHTERAN_HOME"] = folder
        engine = Engine(Path(folder), fake_cfg())
        engine.tool_states = ready_tools
        app = App(engine)
        with Server(("127.0.0.1", 0), None) as server, sync_playwright() as p:
            port = server.server_address[1]
            server.RequestHandlerClass = make_handler(app, port)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": width, "height": 900}, locale=locale, color_scheme=scheme)
            errors = []
            page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))

            def shot(name, page=page, label=f"{width}-{locale}"):
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name} scrolls the page sideways"
                if SHOTS:
                    SHOTS.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=SHOTS / f"cards-{label}-{name}.png", full_page=True)

            def add(name, workflow, page=page, url=comfy.url):
                page.locator("#own-models button.btn").last.click()
                page.locator("#card-name").fill(name)
                page.locator("#card-url").fill(url)
                page.locator("#card-file").set_input_files({"name": "x.json", "mimeType": "application/json", "buffer": json.dumps(workflow).encode()})
                page.locator("dialog[open] button[type=submit]").click()

            def confirm(page=page):
                page.locator("dialog[open] button[type=submit], dialog[open] button.primary, dialog[open] button.danger").last.click()

            page.goto(f"http://127.0.0.1:{port}/#setup/keys")
            page.locator("#own-models h3").first.wait_for()
            shot("empty")
            # a file in the normal save format of ComfyUI: the window stays and says what to do
            add("Wrong", {"nodes": [], "links": []})
            page.locator("dialog[open] .problems, dialog[open] .warn-text, dialog[open] [role=alert]").first.wait_for()
            shot("wrong-file")
            page.keyboard.press("Escape")
            # a picture model, whose name is no HTML
            add(BAD_NAME, PICTURE)
            page.locator("[data-card-look=local]").wait_for()
            shot("step-2")
            confirm()
            row = page.locator("#own-models [data-card]")
            row.first.wait_for()
            assert row.locator("h3").inner_text() == BAD_NAME and not page.evaluate("window.bad")
            shot("untried")
            comfy.go.clear()
            row.locator("button.primary").click()
            row.locator("[role=status] .spinner").wait_for()
            shot("trying")
            comfy.go.set()
            page.wait_for_function("() => /\\d{4}-\\d\\d-\\d\\d/.test(document.querySelector('#own-models [data-card-state]').textContent)", timeout=15000)
            # a node of somebody else: the window says it, and the trial asks first
            add("Odd one", ODD)
            page.locator("[data-card-look=unknown]").wait_for()
            confirm()
            page.locator("#own-models [data-card=odd-one]").wait_for()
            sent = len(comfy.sent)
            page.locator("#own-models [data-card=odd-one] button.primary").click()
            page.locator("dialog[open]").get_by_text("SomebodysNode").wait_for()
            shot("question")
            assert len(comfy.sent) == sent, "nothing runs before the answer"
            confirm()
            page.wait_for_function("() => /\\d{4}/.test(document.querySelector('[data-card=odd-one] [data-card-state]').textContent)", timeout=15000)
            assert len(comfy.sent) == sent + 1
            # a picture model that loads a picture: no step can give one, and the window says so
            add("Fixed", {**PICTURE, "21": {"class_type": "LoadImage", "inputs": {"image": "a.png"}}})
            page.locator("[data-card-picture=fixed]").wait_for()
            shot("fixed-picture")
            page.keyboard.press("Escape")
            # a video model, and a file that somebody broke
            add("Clip", VIDEO)
            page.locator("[data-card-look=local]").wait_for()
            shot("video-step-2")
            confirm()
            page.locator("#own-models [data-card=clip]").wait_for()
            # Mehteran does not find the text of the description: nothing is chosen, and the window does not go on without a choice
            add("Unsure", UNFOUND)
            page.locator("#card-prompt-unfound").wait_for()
            choice = page.locator("#card-prompt")
            assert choice.input_value() == "" and choice.evaluate("el => el.required && !el.checkValidity()")
            shot("unfound")
            confirm()
            assert page.locator("dialog[open] #card-prompt").count() == 1 and not (Path(folder) / "configurations" / "cards" / "unsure.json").exists()
            choice.select_option("0")
            confirm()
            page.locator("#own-models [data-card=unsure]").wait_for()
            saved = json.loads((Path(folder) / "configurations" / "cards" / "unsure.json").read_text(encoding="utf-8"))
            assert saved["connect"]["inputs"]["prompt"] == [["6", "text"]], saved
            (Path(folder) / "configurations" / "cards" / "broken.json").write_text("{", encoding="utf-8")
            page.reload()
            broken = page.locator("#own-models [data-card=broken]")
            broken.wait_for()
            assert broken.locator("button").count() == 1 and page.locator("#own-models [data-card]").count() == 5
            shot("list")
            broken.locator("button").click()
            confirm()
            page.wait_for_function("() => document.querySelectorAll('#own-models [data-card]').length === 4")
            # the editor
            flow = workflow("  - {id: pic, type: image.generate, config: {source: 'card:odd-one', prompt: A boat}}\n"
                            "  - {id: film, type: video.generate, config: {card: 'card:gone', prompt: The boat sails}}\n", [("pic", "film")])
            (Path(folder) / "templates").mkdir(exist_ok=True)
            (Path(folder) / "templates" / "own.yaml").write_text(flow.replace("id: test-flow", "id: own", 1), encoding="utf-8")
            page.goto("about:blank")
            page.goto(f"http://127.0.0.1:{port}/#workflows/edit/user/own")
            page.locator('[data-node="pic"], [data-id="pic"]').first.click()
            source = page.locator("select[data-key$='source']")
            source.locator("option[value='card:clip']").wait_for(state="detached")
            source.locator("option[value^='card:boat']").wait_for(state="attached")
            assert source.input_value() == "card:odd-one"
            shot("editor-image")
            page.locator('[data-node="film"], [data-id="film"]').first.click()
            card = page.locator("select[data-key$='card']")
            card.locator("option[value='card:clip']").wait_for(state="attached")
            assert card.input_value() == "card:gone", "a model that is not here stays chosen, marked"
            card.select_option("card:clip")
            shot("editor-video")
            assert not errors, errors
            page.wait_for_load_state("networkidle")  # no question of the page is left for a folder that is gone
            browser.close()
            server.shutdown()
        comfy.close()
        print(f"{width} {locale} {scheme}: ok")
