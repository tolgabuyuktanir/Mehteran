"""Run with Playwright and local Chrome: python tests/mehteran_offers_browser.py [folder for screenshots].

The cards under a reply of the Chat tab: a workflow that the model named opens its run form, filled with the message and
its files; a file that needs a missing tool offers the tool, which is installed after the question; the "+" menu turns
the suggestions off. The model, the tool and its install are fakes.
"""

import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import nodes, ocr, offers, speech
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
ANSWER = "Send me the contract and I will look at it.\n\nSUGGEST: workflow contract-risk-review"

with TemporaryDirectory() as tmp:
    engine = Engine(Path(tmp), fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    tool = {"installed": False, "running": False}
    prompts, started, answers = [], [], [ANSWER]

    def ask(ctx, prompt, stem, **more):
        prompts.append(prompt.read_text(encoding="utf-8"))
        return answers[0]

    def install(key, args):
        started.append(key)
        tool["running"] = True
        return {"message": "Installing"}

    status, info = speech.status, app.jobs.info
    with Server(("127.0.0.1", 0), None) as server, mock.patch.object(nodes, "ask_model", ask), \
            mock.patch.object(speech, "whisper", lambda: (Path("whisper"), "mehteran") if tool["installed"] else (None, None)), \
            mock.patch.object(speech, "status", lambda: {**status(), "installed": tool["installed"], "models": ["base"] if tool["installed"] else []}), \
            mock.patch.object(app, "_local_job", install), \
            mock.patch.object(app.jobs, "info", lambda key: {"running": tool["running"], "code": 0, "log": ""} if key == "local:speech" and started else info(key)), \
            mock.patch.object(offers, "missing_tools", lambda: []), mock.patch.object(ocr, "languages", lambda: []):
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                for width, locale, scheme in ((1280, "en-US", "light"), (390, "en-US", "dark"), (1280, "ar", "light")):
                    tool.update(installed=False, running=False)
                    started.clear()
                    answers[:] = [ANSWER]
                    context = browser.new_context(viewport={"width": width, "height": 850}, locale=locale, color_scheme=scheme)
                    context.set_default_timeout(8000)
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))

                    def shot(name, page=page, label=f"{width}-{locale}"):
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"
                        if SHOTS:
                            SHOTS.mkdir(parents=True, exist_ok=True)
                            page.screenshot(path=SHOTS / f"offers-{label}-{name}.png")

                    def send(text, page=page):
                        page.locator("#chat-input").fill(text)
                        page.keyboard.press("Enter")

                    # a workflow: the line is not in the reply, the card has Mehteran's own texts
                    page.goto(f"http://127.0.0.1:{port}/#chat")
                    page.locator("#chat-input").wait_for()
                    send("Check my rental contract for risks")
                    card = page.locator(".chat-offer")
                    card.wait_for()
                    assert "SUGGEST: workflow" in prompts[-1]
                    assert "SUGGEST" not in page.locator(".chat-msg.assistant").inner_text()
                    assert "Contract risk review" in card.inner_text(), card.inner_text()
                    shot("workflow")

                    # a recording, and no speech to text: the tool is offered, installed after the question
                    page.locator("input.file-native").set_input_files({"name": "talk.mp3", "mimeType": "audio/mpeg", "buffer": b"ID3" + bytes(200)})
                    send("What is said here?")
                    failed = page.locator(".chat-msg.assistant.failed")
                    failed.locator(".chat-offer .btn.primary").click()
                    page.locator("#confirm-dialog button.confirm-ok").wait_for()
                    assert not started, "Nothing is installed before the question is answered"
                    page.wait_for_timeout(400)
                    shot("question")
                    page.locator("#confirm-dialog button.confirm-ok").click()
                    failed.locator(".chat-offer .spinner").wait_for()
                    assert started == ["speech"]
                    shot("installing")
                    tool.update(installed=True, running=False)
                    failed.get_by_text("✓").wait_for()
                    shot("installed")

                    # the switch in the "+" menu: kept after a reload, and no list goes to the model
                    choice = page.locator(".chat-menu-item", has=page.locator("xpath=self::*[@role='menuitemcheckbox']")).last
                    page.locator(".chat-plus").click()
                    assert choice.get_attribute("aria-checked") == "true"
                    shot("menu")
                    choice.click()
                    page.goto(f"http://127.0.0.1:{port}/#chat")
                    page.reload()
                    page.locator(".chat-plus").click()
                    assert choice.get_attribute("aria-checked") == "false"
                    page.keyboard.press("Escape")
                    before = len(prompts)
                    send("Check my contract")
                    page.locator(".chat-msg.assistant").wait_for()
                    assert len(prompts) == before + 1 and "SUGGEST" not in prompts[-1] and page.locator(".chat-offer").count() == 0

                    # the card opens the run form with the files and the message of the conversation
                    def ask_with(workflow, text, files, page=page, local=False):
                        answers[:] = [f"Sure.\n\nSUGGEST: workflow {workflow}"]
                        page.goto(f"http://127.0.0.1:{port}/#chat")
                        page.reload()
                        page.locator("#chat-input").wait_for()
                        if files:
                            page.locator("input.file-native").set_input_files(
                                [{"name": name, "mimeType": "text/plain", "buffer": data} for name, data in files])
                        send(text)
                        page.locator(".chat-offer .btn.primary").first.wait_for()
                        if local:
                            page.evaluate("chat.conv.privacy = 'local'")
                        page.locator(".chat-offer .btn.primary").first.click()
                        page.wait_for_url(f"**/#workflows/builtin/{workflow}/run")
                        page.locator(".from-chat").wait_for()
                        page.locator(".run-start .btn.primary:enabled").wait_for()

                    page.locator(".chat-plus").click()
                    choice.click()  # on again
                    page.keyboard.press("Escape")
                    ask_with("contract-risk-review", "Is the deposit clause fair?", [("data.csv", b"a,b\n1,2\n"), ("my lease #1.txt", b"The tenant pays.")])
                    note = page.locator(".from-chat")
                    held = page.locator(".run-fields input[type=file]").first.evaluate("async (el) => [el.files[0].name, await el.files[0].text()]")
                    assert held == ["my lease #1.txt", "The tenant pays."], held
                    assert "data.csv" in note.inner_text() and "lease" not in note.inner_text(), note.inner_text()
                    concerns = page.locator("#in-concerns")
                    assert concerns.input_value() == "", "An optional field is filled only when the user chooses it"
                    shot("form")
                    note.locator("button").last.click()
                    assert concerns.input_value() == "Is the deposit clause fair?"
                    note.locator("button").last.click()
                    assert concerns.input_value() == "Is the deposit clause fair?", "Twice is once"
                    page.wait_for_timeout(300)
                    assert concerns.evaluate("(el) => { const r = el.getBoundingClientRect(); return el.contains(document.elementFromPoint(r.x + 20, r.y + r.height / 2)); }"), "The field is in sight"
                    shot("form-text")
                    note.locator("button").first.click()
                    assert page.locator("#in-party").input_value() == "Is the deposit clause fair?", "The workflow's own text gives way"

                    # started: the run has the file
                    page.locator(".run-start .btn.primary").click()
                    page.wait_for_url("**/#runs/*")
                    run = app.engine.get(page.url.split("/")[-1])
                    assert run["inputs"]["contract"].startswith("inputs/") and run["inputs"]["concerns"] == "Is the deposit clause fair?", run["inputs"]

                    # several files for one field; and a required text field gets the message
                    ask_with("receipts-to-expense-table", "List these", [("a.txt", b"one"), ("b.txt", b"two")])
                    assert page.locator(".run-fields .file-name").all_inner_texts() == ["a.txt", "b.txt"]
                    assert not page.locator(".privacy-row input").is_checked()
                    ask_with("job-posting-writer", "A nurse for our clinic", [], local=True)
                    assert page.locator(".privacy-row input").is_checked(), "What stayed on this computer stays there"
                    assert page.locator("#in-role").input_value() == "A nurse for our clinic"

                    # opened by another way, the form is empty
                    page.goto(f"http://127.0.0.1:{port}/#workflows")
                    page.goto(f"http://127.0.0.1:{port}/#workflows/builtin/job-posting-writer/run")
                    page.locator(".from-chat").wait_for(state="detached")  # the form drawn before is gone
                    page.locator("#in-role").wait_for()
                    assert page.locator("#in-role").input_value() == ""
                    assert not errors, errors
                    context.close()
                browser.close()
        finally:
            server.shutdown()
print("ok")
