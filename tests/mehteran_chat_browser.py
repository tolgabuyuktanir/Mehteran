"""Run with Playwright and local Chrome: python tests/mehteran_chat_browser.py [screenshot folder].

The Chat tab as a user meets it every day: the list grouped by day, a search that finds a word in the messages, a code
block's "copy", "Edit" on the last message (also with ↑), Esc that stops a reply, a pasted screenshot, the export,
the model picker in the head with its "only models on this computer" switch and the line on where the text goes, the composer's "+" menu and its pills,
a stable composer, queued messages, and the keys for a new chat and the search. With a folder, screenshots of the list and the thread are saved there.
"""

import json
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import adapter_cfg, fake_cfg, ready_tools

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
REPLY = """Here is a small script that counts the words of a file:

```python
import sys
print(len(open(sys.argv[1]).read().split()))
```

Run it with `python count.py notes.txt`."""


def seed(app, title, days_ago, messages):
    """A conversation with these messages, last changed `days_ago` days ago."""
    conv = app.chats.create(title=title)
    folder = app.home / "conversations" / conv["id"]
    when = time.time() - days_ago * 86400
    lines = [{"id": i + 1, "role": role, "text": text, "model": "fake" if role == "assistant" else "", "status": "ok",
              "created": when, "files": []} for i, (role, text) in enumerate(messages)]
    (folder / "messages.jsonl").write_text("".join(json.dumps(m) + "\n" for m in lines), encoding="utf-8")
    data = json.loads((folder / "conversation.json").read_text(encoding="utf-8"))
    data.update(updated=when, last_id=len(lines), model="fake")
    (folder / "conversation.json").write_text(json.dumps(data), encoding="utf-8")
    return conv["id"]


with TemporaryDirectory() as tmp:
    engine = Engine(Path(tmp), fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    code = seed(app, "Word counter", 0, [("user", "Write a word counter in Python"), ("assistant", REPLY)])
    seed(app, "Trip to Galata", 1, [("user", "Where should we eat near the Galata tower?"), ("assistant", "Try the fish places in Karaköy.")])
    seed(app, "Taxes", 3, [("user", "Şirket vergisi ne zaman ödenir?"), ("assistant", "Her ayın 26'sına kadar.")])
    seed(app, "Old notes", 90, [("user", "Remember the blue folder"), ("assistant", "Noted.")])
    narrow = seed(app, "A long table and code", 4, [("user", "Show both"), ("assistant", REPLY + "\n\n| a | b |\n|---|---|\n| " + "x" * 120 + " | y |")])
    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(locale="en-US", viewport={"width": 1280, "height": 860})
            context.grant_permissions(["clipboard-read", "clipboard-write"])
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(f"http://127.0.0.1:{port}/#chat")
            page.wait_for_load_state("networkidle")

            # the list: grouped by day, newest first
            page.locator(".chat-group h3").first.wait_for()
            groups = page.locator(".chat-group h3").all_inner_texts()
            assert groups == ["Today", "Yesterday", "Previous 7 days", "Older"], groups
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-list.png"))

            # the search: a title at once; a word that only a message has, with the text around it
            page.keyboard.press("ControlOrMeta+k")
            assert page.evaluate("document.activeElement.id") == "chat-filter"
            page.keyboard.type("karakoy")
            page.locator(".chat-row-snippet").wait_for()
            assert page.locator(".chat-row-title").all_inner_texts() == ["Trip to Galata"]
            assert "Karaköy" in page.locator(".chat-row-snippet").inner_text()
            assert page.locator(".chat-group").count() == 0
            page.locator("#chat-filter").fill("")

            # a code block: its language and "copy"
            page.locator(f'.chat-row[data-id="{code}"] .chat-row-open').click()
            bar = page.locator(".chat-code-bar")
            bar.wait_for()
            assert bar.locator(".mono").inner_text() == "python"
            assert page.evaluate("document.activeElement.id") == "chat-input"  # opened with a click: ready to type
            bar.get_by_role("button", name="Copy the code").click()
            assert page.evaluate("navigator.clipboard.readText()").startswith("import sys\nprint(len(")
            page.get_by_text("The code was copied.").wait_for()
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-code.png"))

            # "Edit" on the last message of the user, opened with ↑ in the empty composer
            page.locator("#chat-input").focus()
            page.keyboard.press("ArrowUp")
            field = page.locator(".chat-edit-text")
            field.wait_for()
            assert field.input_value() == "Write a word counter in Python"
            page.keyboard.press("Escape")  # given back as it was
            assert page.locator(".chat-edit-text").count() == 0
            page.locator(".chat-msg.user .chat-edit").click()
            field.fill("TASK:edited SLEEP=30 Count the lines instead")
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-edit.png"))
            page.keyboard.press("Enter")
            page.locator(".chat-msg.streaming").wait_for()
            assert "Count the lines instead" in page.locator(".chat-msg.user .chat-text").inner_text()
            page.locator(".chat-msg.user .chat-meta").get_by_text("edited").wait_for()
            assert page.locator(".chat-code").count() == 0  # the old reply is gone

            # Esc stops the reply that is being written
            page.locator("#chat-input").focus()
            page.keyboard.press("Escape")
            page.locator(".chat-stopped").wait_for(timeout=20000)
            assert not page.locator(".chat-msg.user .chat-edit").is_hidden()

            # Follow-ups wait while the band plays. Typing and wrapping keep the send button still.
            field = page.locator("#chat-input")
            field.fill("TASK:slow SLEEP=30 First message")
            field.press("Enter")
            march = page.locator(".chat-march")
            march.wait_for()
            assert march.locator(".chat-march-player").count() == 11  # the whole band, in a file or in the crescent
            assert {"column", "crescent"} & set(march.get_attribute("class").split())
            assert march.locator('[data-player="mehterbasi"]').count() == 1
            assert march.locator('[data-player="davulcu"] .chat-march-mallet').count() == 1
            send = page.get_by_role("button", name="Send", exact=True)
            position = send.bounding_box()
            field.fill("TASK:next Second message\n" + "more text " * 80)
            after = send.bounding_box()
            assert abs(after["x"] - position["x"]) <= 1 and abs(after["y"] - position["y"]) <= 1
            field.press("Enter")
            queued = page.locator(".chat-queue li")
            queued.first.wait_for()
            assert "Second message" in queued.first.inner_text()
            field.fill("Third message")
            field.press("Enter")
            field.fill("TASK:removed Remove from queue")
            field.press("Enter")
            assert page.locator(".chat-queue").evaluate("el => el.scrollWidth <= el.clientWidth")  # a long message is cut at its end
            queued.nth(2).get_by_role("button", name="Remove").click()
            field.fill("A draft for later")
            field.press("Escape")
            merged = page.locator(".chat-msg.user .chat-text").filter(has_text="Second message")
            merged.wait_for()
            assert "\n\nThird message" in merged.text_content()
            assert page.locator(".chat-msg.user .chat-text").filter(has_text="Third message").count() == 1
            page.locator(".chat-queue").wait_for(state="hidden")
            assert field.input_value() == "A draft for later"
            assert not page.get_by_text("Remove from queue", exact=False).count()
            field.fill("")

            # a pasted screenshot is attached with its own name; text that is pasted stays text
            page.locator("#chat-input").focus()
            page.evaluate("""() => {
              const data = new DataTransfer();
              data.items.add(new File([new Uint8Array([137, 80, 78, 71])], "image.png", {type: "image/png"}));
              document.querySelector("#chat-input").dispatchEvent(new ClipboardEvent("paste", {clipboardData: data, bubbles: true, cancelable: true}));
            }""")
            name = page.locator(".chat-files .chat-chip-name").inner_text()
            assert name.startswith("image-") and name.endswith(".png"), name
            page.locator(".chat-files .icon-btn").click()

            # a letter typed outside a field goes to the composer
            page.locator("#chat-thread").focus()
            page.keyboard.type("h")
            assert page.locator("#chat-input").input_value() == "h"
            page.locator("#chat-input").fill("")

            # the export: a Markdown file with the messages
            with page.expect_download() as download:
                page.get_by_role("button", name="Export as Markdown").click()
            text = Path(download.value.path()).read_text(encoding="utf-8")
            assert text.startswith("# Word counter\n") and "Count the lines instead" in text, text

            # "only models on this computer" is a switch in the model panel; the button shows its shield
            page.locator("#chat-head-pick .chat-pick-btn").click()
            switch = page.get_by_role("switch", name="Only models on this computer")
            assert switch.get_attribute("aria-checked") == "false"
            switch.click()
            assert switch.get_attribute("aria-checked") == "true"
            assert page.locator(".chat-pick-panel .chat-pick-title").all_inner_texts() == ["Automatic"]  # no cloud tool
            page.keyboard.press("Escape")
            assert page.locator("#chat-head-pick .chat-pick-btn .chat-pick-shield").count() == 1
            assert "Only models on this computer" in page.locator("#chat-head-pick .chat-pick-btn").get_attribute("aria-label")
            page.locator("#chat-head-pick .chat-pick-btn").click()
            switch.click()
            page.keyboard.press("Escape")
            assert page.locator("#chat-head-pick .chat-pick-shield").count() == 0
            # the empty composer fits the input, its toolbar and the note beneath it
            assert page.locator("#chat-composer").bounding_box()["height"] <= 105

            # "+": the team is chosen in its menu and shows as a pill, which takes it off again
            plus = page.get_by_role("button", name="Add files and more")
            plus.click()
            page.get_by_role("menuitemcheckbox", name="Team").click()
            assert page.locator(".chat-menu").is_hidden()
            pill = page.locator(".chat-pill")
            assert pill.inner_text() == "Team"
            assert pill.bounding_box()["y"] > page.locator("#chat-input").bounding_box()["y"]
            assert page.locator("#chat-head-pick .chat-pick-btn").get_attribute("aria-label").startswith("Mehterbaşı:")  # the model leads
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-team-pill.png"))
            pill.get_by_role("button", name="Remove: Team").click()
            assert page.locator(".chat-pill").count() == 0
            plus.click()
            assert page.get_by_role("menuitemcheckbox", name="Team").get_attribute("aria-checked") == "false"
            page.keyboard.press("Escape")  # the menu closes, the focus goes back to "+"
            assert page.locator(".chat-menu").is_hidden()
            assert page.evaluate("document.activeElement.getAttribute('aria-label')") == "Add files and more"
            # the field grows with a long message and goes back
            height = page.locator("#chat-input").bounding_box()["height"]
            page.locator("#chat-input").fill("one\ntwo\nthree")
            assert page.locator("#chat-input").bounding_box()["height"] > height + 30
            page.locator("#chat-input").fill("")
            assert page.locator("#chat-input").bounding_box()["height"] == height

            # the key for a new chat
            page.keyboard.press("ControlOrMeta+Shift+O")
            page.wait_for_function("location.hash === '#chat'")
            page.locator(".chat-empty").wait_for()
            # a new chat on a wide screen: the question and the composer in the middle of the window
            box = page.locator(".chat-box").bounding_box()
            assert 860 * 0.35 < box["y"] + box["height"] / 2 < 860 * 0.7, box
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-new.png"))
            # "Automatic": which tool it takes and where the text goes are the panel's first line; under the composer is
            # no line while there is no problem
            page.locator("#chat-head-pick .chat-pick-btn").click()
            page.locator(".chat-pick-panel .chat-pick-opt").first.click()
            assert not page.locator("#chat-composer .chat-foot").is_visible()
            page.locator("#chat-head-pick .chat-pick-btn").click()
            note = page.locator(".chat-pick-panel .chat-pick-note").inner_text()
            assert note == "Automatic: claude · Sent to: Anthropic", note
            page.keyboard.press("Escape")

            # the same picker in the schedule dialog (history.js), outside the chat's colours: its panel is not see-through
            page.evaluate("""() => { editSchedule({id: "x", kind: "prompt", name: "Daily", prompt: "Hello", model: "auto",
                rule: {every: "day", time: "09:00"}, enabled: true, next_at: 0}, () => {});
                const d = document.querySelector("#confirm-dialog"); if (!d.open) d.showModal(); }""")
            page.locator("#confirm-dialog .chat-pick-btn").click()
            color = page.locator("#confirm-dialog .chat-pick-panel").evaluate("(e) => getComputedStyle(e).backgroundColor")
            assert color != "rgba(0, 0, 0, 0)", color
            page.evaluate("document.querySelector('#confirm-dialog').close()")

            # a team: a finished task is one line, "<name> said"; it opens on a click, and stays open while the other
            # tasks go on and under the finished reply
            plan = Path(tmp) / "plan.json"
            plan.write_text(json.dumps({"mode": "team", "note": "Two views.", "tasks": [
                {"id": "a", "title": "First view", "model": "fake/small", "instruction": "Look. ANSWER=four_tries", "needs": []},
                {"id": "b", "title": "Second view", "model": "claude", "instruction": "Look. SLEEP=3", "needs": []},
                {"id": "c", "title": "Check", "model": "fake/small", "instruction": "Check. SLEEP=3", "needs": ["b"]}]}), encoding="utf-8")
            team = app.chats.create(title="Team")["id"]
            app.chats.send(team, f"Compare. PLAN={plan}", "fake/large", team_mode=True)
            page.goto(f"http://127.0.0.1:{port}/#chat/{team}")
            page.locator(".chat-plan-start").click()
            said = page.locator(".chat-msg.streaming .chat-task-said")
            said.first.wait_for(timeout=20000)
            assert said.count() == 1 and " said" in said.locator("summary").inner_text(), said.all_inner_texts()
            assert not said.locator(".chat-md").is_visible()
            said.locator("summary").click()
            assert "four tries" in said.locator(".chat-md").inner_text()
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-team-said.png"))
            said.nth(1).wait_for(timeout=20000)
            assert said.first.locator(".chat-md").is_visible() and not said.nth(1).locator(".chat-md").is_visible()
            assert page.evaluate("document.activeElement === document.querySelector('.chat-msg.streaming .chat-task-said > summary')")
            ended = page.locator(".chat-msg.assistant:not(.streaming) .chat-task-said")
            ended.first.wait_for(timeout=20000)
            assert ended.count() == 3 and ended.first.locator(".chat-md").is_visible() and not ended.nth(1).locator(".chat-md").is_visible()
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-team-ended.png"))

            # a slow task shows how much it wrote and the end of its text, one that writes at its end says so, and what
            # was written stays under a task that "Answer now" ended; the answer's own time runs meanwhile
            app.engine.provider_cfg["providers"].update(adapter_cfg()["providers"])  # "claude" streams, "codex" does not
            plan.write_text(json.dumps({"mode": "team", "note": "Three views.", "tasks": [
                {"id": "a", "title": "Quick view", "model": "fake/small", "instruction": "Look. ANSWER=quick", "needs": []},
                {"id": "b", "title": "Long view", "model": "claude/haiku", "instruction": "Look. STREAM=200:0.3", "needs": []},
                {"id": "c", "title": "Silent view", "model": "codex", "instruction": "Look. SLEEP=60", "needs": []}]}), encoding="utf-8")
            slow = app.chats.create(title="Slow team")["id"]
            app.chats.send(slow, f"Compare. PLAN={plan}", "codex", team_mode=True)
            page.goto(f"http://127.0.0.1:{port}/#chat/{slow}")
            page.locator(".chat-plan-start").click()
            long, silent = (page.locator(f'[data-task="{name}"] .chat-task-live') for name in ("t2", "t3"))  # the first may still run for a moment
            long.get_by_text("characters written").wait_for(timeout=20000)
            tail = long.locator(".chat-task-tail")
            before = tail.inner_text()
            assert "stream line" in before, before
            assert "only when it is finished" in silent.inner_text(), silent.inner_text()
            page.wait_for_timeout(2500)
            assert tail.inner_text() != before, "the text goes on"
            page.locator(".chat-team-now").wait_for(timeout=20000)
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-team-live.png"))
            page.locator(".chat-team-now").click()
            ended = page.locator(".chat-msg.assistant:not(.streaming) .chat-task")
            ended.first.wait_for(state="attached", timeout=30000)
            page.locator(".chat-msg.assistant:not(.streaming) .chat-team-sum > summary").click()
            page.locator(".chat-msg.assistant:not(.streaming) .chat-task.s-stopped .chat-task-said summary").first.click()
            assert "stream line 1 of 200" in ended.nth(1).inner_text(), ended.nth(1).inner_text()

            # the band calls when a reply is ready: in the open chat, and in one that is not on the screen; not after a
            # stop, and not when the "+" menu says so
            page.evaluate("() => { window.calls = 0; const real = bandNotes; bandNotes = (...args) => { calls++; return real(...args); }; }")

            def reply(text):
                """A new conversation on the screen, with a reply to this text that is being written."""
                conv = app.chats.create(title="Heard")["id"]
                page.evaluate("(id) => { location.hash = '#chat/' + id; }", conv)
                page.wait_for_function("(id) => state.tab === 'chat' && chat.id === id && chat.ui", arg=conv)
                app.chats.send(conv, text, "claude")
                page.evaluate("() => chatPoll()")
                page.locator(".chat-msg.streaming").wait_for(timeout=20000)
                return conv

            reply("Hello. SLEEP=2")
            page.wait_for_function("() => calls === 1", timeout=20000)
            reply("Hello. SLEEP=30")
            page.evaluate("() => pollActivity()")
            page.locator(".chat-stop").click()
            page.locator(".chat-stopped").wait_for(timeout=20000)
            away = reply("Hello. SLEEP=3")
            page.evaluate("async () => { await pollActivity(); location.hash = '#workflows'; }")
            page.wait_for_function("() => state.tab === 'workflows'")
            assert page.evaluate("calls") == 1 and app.chats.busy(away), "a stopped reply makes no sound"
            page.wait_for_function("() => calls === 2", timeout=20000)
            assert not app.chats.busy(away), "the sound comes after the end"
            page.evaluate("(id) => { location.hash = '#chat/' + id; }", away)
            page.wait_for_function("(id) => state.tab === 'chat' && chat.id === id && chat.ui", arg=away)
            plus.click()
            sound = page.get_by_role("menuitemcheckbox", name="Sound when a reply is ready")
            assert sound.get_attribute("aria-checked") == "true"
            sound.click()
            reply("Hello. SLEEP=2")
            page.locator(".chat-msg.streaming").wait_for(state="detached", timeout=20000)
            page.wait_for_timeout(500)
            assert page.evaluate("calls") == 2, "the sound is off"
            plus.click()
            sound.click()  # on again: it plays once, so the user hears what was chosen
            page.wait_for_function("() => calls === 3")

            # a narrow screen: no row, group or bar is wider than the window
            page.set_viewport_size({"width": 375, "height": 760})
            page.goto(f"http://127.0.0.1:{port}/#chat/{narrow}")
            page.locator(".chat-code-bar").wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert page.locator(".chat-box").bounding_box()["height"] <= 100
            if SHOTS:
                page.screenshot(path=str(SHOTS / "chat-narrow.png"))
            assert not errors, errors
            browser.close()
        server.shutdown()
print("chat browser checks passed")
