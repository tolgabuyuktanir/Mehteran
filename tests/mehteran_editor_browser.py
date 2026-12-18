"""Run with Playwright and local Chrome: python tests/mehteran_editor_browser.py [folder for screenshots].

"Describe a change" in the visual editor: the model gets the unsaved workflow, its change is one "Undo" step and is saved
only by "Save"; no change, an invalid answer and an edit during the wait leave the workflow alone. A change that loses a
field of the run form warns, here and on the Instructions tab. The model is scripted.
"""

import re
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import drafting, yamlio
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
ADDED = "  - {id: title, type: ai.cli, label: Title step, config: {provider: auto, prompt: Give it a title.}}\n"


def with_title(current):
    return re.sub(r"^nodes:\n", "nodes:\n" + ADDED, current, flags=re.M)


def without_message(current):
    return current.replace("{{inputs.message}}", "")


with TemporaryDirectory() as tmp:
    home = Path(tmp)
    (home / "templates").mkdir()
    file = home / "templates" / "reply.yaml"
    prompts, answers, go_on = [], [], threading.Event()

    def ask(engine, job, provider, prompt, stem):
        prompts.append(prompt)
        assert go_on.wait(20)
        current = re.search(r'<data source="current_workflow">\n(.*?)\n</data>', prompt, re.S)[1] + "\n"
        return answers.pop(0)(current)

    engine = Engine(home, fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(drafting, "ask", ask), \
            mock.patch.object(drafting, "checked_provider", lambda engine, provider: "fake/small"):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                for width, locale, scheme in ((1280, "en-US", "light"), (390, "en-US", "dark"), (1280, "ar", "light")):
                    start = yamlio.load(drafting.EXAMPLE_TEXT)
                    start["id"] = "reply"
                    file.write_text(drafting.schema.dump(start), encoding="utf-8")
                    prompts.clear()
                    page = browser.new_page(viewport={"width": width, "height": 900}, locale=locale, color_scheme=scheme)
                    page.set_default_timeout(8000)
                    errors = []
                    page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))
                    page.on("dialog", lambda d: d.accept())
                    page.goto(f"http://127.0.0.1:{port}/#workflows/edit/user/reply")
                    text = page.locator("#wf-revision")
                    text.wait_for()
                    form = page.locator("form", has=text)
                    button = form.locator("button[type=submit]")

                    def shot(name, page=page, label=f"{width}-{locale}"):
                        if SHOTS:
                            SHOTS.mkdir(parents=True, exist_ok=True)
                            page.screenshot(path=SHOTS / f"editor-{label}-{name}.png", full_page=True)

                    def prepare(*said, wait=False, text=text, button=button):
                        answers[:] = said
                        go_on.clear() if wait else go_on.set()
                        text.fill("Add a title")
                        button.click()

                    shot("form")
                    name = page.locator('[data-key^="name:"]').first
                    name.fill("Edited, not saved")

                    # no change, then an answer that fails the check twice
                    prepare(lambda current: current)
                    form.locator(".notice.warn").wait_for()
                    assert "Edited, not saved" in prompts[0], "The model must get the unsaved workflow"
                    prepare(*[lambda current: "schema_version: 1\nnodes: 3\n"] * 2)
                    form.locator(".notice.bad").wait_for()
                    assert text.input_value() == "Add a title", "The sentence is kept to try again"

                    # an edit while the model works
                    prepare(with_title, wait=True)
                    form.locator(".job-line").wait_for()
                    assert button.is_disabled()
                    shot("working")
                    name.fill("Edited again")
                    go_on.set()
                    form.locator(".notice.warn").wait_for()
                    assert name.input_value() == "Edited again" and page.get_by_text("Title step").count() == 0
                    name.fill("Edited, not saved")

                    # a change that loses the text the step works on
                    prepare(without_message)
                    lost = form.locator(".notice.warn", has_text="The message you received")
                    lost.wait_for()
                    page.wait_for_timeout(300)
                    shot("lost")
                    page.locator("#ed-undo").click()

                    # the change: in the editor, one step of "Undo", on the disk only after "Save"
                    prepare(with_title)
                    page.get_by_text("Title step").first.wait_for()
                    assert lost.count() == 0
                    assert text.input_value() == "" and "Title step" not in file.read_text(encoding="utf-8")
                    page.wait_for_timeout(300)
                    shot("changed")
                    boxes = [b.bounding_box() for b in page.locator(".gnode").all()]
                    for i, a in enumerate(boxes):
                        for b in boxes[i + 1:]:
                            assert a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"] or a["y"] + a["height"] <= b["y"] \
                                or b["y"] + b["height"] <= a["y"], "Two steps lie on each other"
                    if width > 1000:  # a phone shows the first steps; the rest is a pan away
                        board, step = page.locator(".gcanvas").bounding_box(), page.locator(".gnode", has_text="Title step").bounding_box()
                        assert board["x"] <= step["x"] and step["x"] + step["width"] <= board["x"] + board["width"] \
                            and board["y"] <= step["y"] and step["y"] + step["height"] <= board["y"] + board["height"], "The new step is out of view"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"
                    page.locator("#ed-undo").click()
                    page.get_by_text("Title step").first.wait_for(state="detached")
                    assert name.input_value() == "Edited, not saved"
                    page.locator("#ed-redo").click()
                    page.get_by_text("Title step").first.wait_for()
                    page.locator("#ed-save").click()
                    page.wait_for_function("!document.querySelector('#ed-save').disabled")
                    for _ in range(50):
                        if "Title step" in file.read_text(encoding="utf-8"):
                            break
                        page.wait_for_timeout(100)
                    saved = yamlio.load(file.read_text(encoding="utf-8"))
                    assert saved["id"] == "reply" and "title" in [n["id"] for n in saved["nodes"]], saved
                    page.goto(f"http://127.0.0.1:{port}/#workflows/user/reply/steps")
                    page.locator("#change-box-text").fill("Shorter")
                    answers[:] = [without_message]
                    page.locator(".change-box button[type=submit]").click()
                    page.locator(".change-preview .notice.warn", has_text="The message you received").wait_for()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"
                    shot("lost-steps")
                    assert not errors, errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
print("ok")
