"""Run with Playwright and local Chrome: python tests/mehteran_hooks_browser.py [screenshot folder].

Hooks as a user meets them: one is made from an example, the window shows the whole command before it is switched on, a change asks
again, a failed check under a reply sends the model back, a model drafts one in the chat, and a plugin brings one that is off. The commands
are real programs of this Python; the model is a fake.
"""

import json
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import addons, hooks, plugins
from mehteran.connections import Calls
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
CHECK = """import pathlib, sys, time
time.sleep(1.5)
good = "loud" in pathlib.Path("drum.md").read_text(encoding="utf-8")
print("1 test passed" if good else "FAILED test_drum: the text has no word 'loud'")
sys.exit(not good)"""
KIT = {".claude-plugin/plugin.json": json.dumps({"name": "teacher", "version": "1.0.0", "description": "Explains its choices."}),
       "hooks/hooks.json": json.dumps({"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "bash ${CLAUDE_PLUGIN_ROOT}/hooks/say.sh"}]}],
                                                 "PreToolUse": [{"hooks": [{"type": "command", "command": "x"}]}]}}),
       "hooks/say.sh": "#!/bin/bash\necho 'Explain each choice.'\n"}

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    home, folder, theirs = Path(tmp) / "home", Path(tmp) / "book", Path(tmp) / "theirs"
    folder.mkdir()
    (Path(tmp) / "check.py").write_text(CHECK, encoding="utf-8")
    command = f'"{sys.executable}" "{Path(tmp) / "check.py"}"'
    for rel, text in KIT.items():
        (theirs / rel).parent.mkdir(parents=True, exist_ok=True)
        (theirs / rel).write_text(text, encoding="utf-8")
    engine = Engine(home, adapter_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    asked = []

    def call(where, turn, prompt, about, stem, **more):
        asked.append(prompt)
        answer = "I wrote about the drum."
        if "FAILED test_drum" in prompt:
            (folder / "drum.md").write_text("The drum is loud.\n", encoding="utf-8")
            answer = "The check wanted the word loud. I added it."
        elif "format" in prompt:
            Calls.of(about["tools"]["list"]).call(addons.HOOK, {"name": "Format the code", "when": "changed", "command": "echo {files}", "files": "*.md"})
            answer = "Here is a hook for it."
        else:
            (folder / "drum.md").write_text("The drum.\n", encoding="utf-8")
        turn.stream.write_text(answer, encoding="utf-8")
        turn.result.write_text(json.dumps({"session": "s1", "tools": []}), encoding="utf-8")
        return answer
    app.chats._call = call

    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_context(locale="en-US", viewport={"width": 1180, "height": 900}).new_page()
            page.set_default_timeout(10000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))

            def shot(name, page=page):
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "the page scrolls sideways"
                if SHOTS:
                    SHOTS.mkdir(parents=True, exist_ok=True)
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(SHOTS / f"hooks-{name}.png"))

            def send(text):
                page.locator("#chat-input").fill(text)
                page.locator("#chat-input").press("Enter")

            # from an example: saved, and off until the yes
            page.goto(f"http://127.0.0.1:{port}/#setup/hooks")
            part, dialog = page.locator("#hooks"), page.locator("#confirm-dialog")
            part.locator('[data-hook-from="tests"]').wait_for()
            shot("empty")
            part.locator('[data-hook-from="tests"] button').click()
            assert dialog.locator("#hook-command").input_value() == "npm test" and dialog.locator("#hook-feedback").is_checked()
            dialog.locator("#hook-when").select_option("start")
            assert not dialog.locator("#hook-files").is_visible() and not dialog.locator("#hook-feedback").is_visible()
            dialog.locator("#hook-when").select_option("changed")
            dialog.locator("#hook-command").fill(command)
            shot("write")
            dialog.get_by_role("button", name="Save").click()
            dialog.get_by_text("Allow this hook?").wait_for()
            assert dialog.locator(".hook-command").inner_text() == command
            shot("allow")
            dialog.get_by_role("button", name="Cancel").click()
            card = part.locator("[data-hook]").first
            card.wait_for()
            box = card.get_by_label("Runs by itself")
            assert not box.is_checked() and [h["enabled"] for h in hooks.load(home)] == [False]
            box.click()
            assert not box.is_checked(), "a click alone does not switch it on"
            dialog.get_by_role("button", name="Allow and switch on").click()
            part.locator("[data-hook] input:checked").wait_for()
            assert [h["enabled"] for h in hooks.load(home)] == [True]

            # another command asks again
            card.get_by_role("button", name="Edit").click()
            dialog.locator("#hook-command").fill(command + " ")
            dialog.locator("#hook-command").press("End")
            dialog.locator("#hook-command").type("--all")
            dialog.get_by_role("button", name="Save").click()
            dialog.get_by_text("Allow this hook?").wait_for()
            dialog.get_by_role("button", name="Cancel").click()
            card.locator(".warn-text").wait_for()
            shot("changed")
            card.get_by_label("Runs by itself").click()
            dialog.get_by_role("button", name="Allow and switch on").click()
            card.locator(".warn-text").wait_for(state="detached")

            # a failed check under a reply: the model goes on
            conv = app.chats.create(access="edit", folder=str(folder))["id"]
            page.goto(f"http://127.0.0.1:{port}/#chat/{conv}")
            page.locator("#chat-input").wait_for()
            send("Write about the drum")
            page.get_by_text("is running", exact=False).first.wait_for()
            shot("running")
            reply = page.locator(".chat-msg.assistant:not(.streaming)").last
            reply.get_by_text("I added it.").wait_for(timeout=20000)
            under = reply.locator(".chat-hooks")
            assert under.locator("summary").inner_text().split("\n")[0].strip().startswith("Hooks: 2")
            under.locator("summary").click()
            under.get_by_text("FAILED test_drum").wait_for()
            under.get_by_text("1 test passed").wait_for()
            assert len(asked) == 2
            shot("reply")

            # a model drafts one: read, saved, allowed
            send("Make a hook that keeps the format of the text")
            offer = page.locator(".chat-offer").last
            offer.get_by_text("echo {files}").wait_for()
            shot("draft-card")
            assert len(hooks.load(home)) == 1
            offer.get_by_role("button").click()
            assert dialog.locator("#hook-files").input_value() == "*.md"
            shot("draft")
            dialog.get_by_role("button", name="Save").click()
            dialog.get_by_role("button", name="Allow and switch on").click()
            offer.get_by_text("Runs by itself").wait_for()
            assert [h["enabled"] for h in hooks.load(home)] == [True, True]

            # a plugin brings one: named before the install, off after it, with its files in the window
            found = plugins.find(home, str(theirs))
            page.goto(f"http://127.0.0.1:{port}/#setup/plugins")
            page.evaluate("(found) => pluginShow(found)", found)
            dialog.get_by_text("Hooks stay off", exact=False).wait_for()
            assert dialog.get_by_text("say.sh", exact=False).count()
            shot("plugin")
            dialog.get_by_role("button", name="Install").click()
            page.locator('#plugins [data-plugin="teacher"]').get_by_text("off", exact=True).wait_for()
            page.goto(f"http://127.0.0.1:{port}/#setup/hooks")
            theirs_card = part.locator('[data-hook^="teacher."]')
            theirs_card.get_by_label("Runs by itself").click()
            dialog.locator("details").first.locator("summary").first.click()
            dialog.locator('[data-file="hooks/say.sh"] summary').click()
            dialog.get_by_text("Explain each choice.").wait_for()
            shot("plugin-allow")
            dialog.get_by_role("button", name="Allow and switch on").click()
            theirs_card.locator("input:checked").wait_for()
            shot("list")
            card.get_by_role("button", name="Remove").click()
            dialog.get_by_role("button", name="Remove").click()
            part.get_by_role("heading", name="Run the tests").nth(1).wait_for(state="detached")  # the example stays
            assert part.locator("[data-hook]").count() == 2

            # narrow and dark, and from right to left
            for width, locale, scheme in ((390, "tr-TR", "dark"), (1180, "ar", "light")):
                other = browser.new_context(locale=locale, viewport={"width": width, "height": 900}, color_scheme=scheme).new_page()
                other.set_default_timeout(10000)
                other.on("pageerror", lambda err: errors.append(str(err)))
                other.goto(f"http://127.0.0.1:{port}/#setup/hooks")
                other.locator("#hooks [data-hook]").first.wait_for()
                shot(f"setup-{locale}", other)
                other.locator("#hooks [data-hook] button").first.click()
                other.locator("#confirm-dialog #hook-command").wait_for()
                shot(f"write-{locale}", other)
                other.keyboard.press("Escape")
                other.locator("#confirm-dialog").wait_for(state="hidden")
                other.goto(f"http://127.0.0.1:{port}/#chat/{conv}")
                other.locator(".chat-hooks summary").first.click()
                other.locator(".chat-hooks summary").first.scroll_into_view_if_needed()
                shot(f"chat-{locale}", other)
            assert not errors, errors
            browser.close()
        server.shutdown()
print("hooks browser: ok")
