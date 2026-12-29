"""The pictures of the start page's product tour: python website/tour/shots.py [en|tr] [folder]. Playwright and local Chrome.

The real app with one example in Turkish and English: a bid team checks its proposal against a tender, talks about a gap with two
models, and lets a model write the change into the proposal. No model is called: the answers are written in sample.py. Take the
pictures again after a change of the interface; they go to docs/assets/tour/<lang>-<stop>.jpg.
"""

import json
import re
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
from sample import SAMPLE  # noqa: E402

from mehteran import codex_acp, i18n, nodes, projects  # noqa: E402
from mehteran.engine import Engine  # noqa: E402
from mehteran.web import App, Server, make_handler  # noqa: E402
from tests.mehteran_support import adapter_cfg, ready_tools  # noqa: E402

# the remaining usage in the side panel: an example, not that of the person who takes the pictures
USAGE = {"providers": [{"provider": tool, "tool_reported": {"windows": [{"name": name, "used_percent": used}]}, "windows": {}}
                       for tool, name, used in (("claude", "five_hour", 38), ("codex", "secondary", 21))]}
SECONDS = {"extract_rfp": 2, "extract_proposal": 2, "requirements": 41, "matrix": 58, "review": 96, "summary": 33, "report": 1, "export": 3}
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs" / "assets" / "tour"


def take(browser, lang: str) -> None:
    sample = SAMPLE[lang]
    i18n.set_default(lang)
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve() / sample["root"]
        engine = Engine(Path(tmp) / "home", adapter_cfg())
        engine.awake, engine.tool_states = False, ready_tools
        app = App(engine)
        projects.vscode = lambda: "/bin/code"
        codex_acp.ready = lambda: False
        folder = root / sample["folder"]
        texts = Path(tmp) / "files"
        texts.mkdir()
        for name, text in sample["files"].items():
            (texts / name).write_text(text, encoding="utf-8")

        def answer(ctx, prompt, stem, label="", stop=None, agent=None, chat=None, shape=None):
            time.sleep(0.2)
            return sample["steps"][ctx.node_id]

        def reply(where, turn, prompt, about, stem, **more):
            text = next(text for words, text in sample["replies"] if words in prompt.rsplit("\n", 1)[-1])
            if turn.edits:
                for name, content in sample["changed"].items():
                    (folder / name).write_text(content, encoding="utf-8")
            turn.stream.write_text(text, encoding="utf-8")
            turn.result.write_text(json.dumps({"session": "s1", "tools": []}), encoding="utf-8")
            return text
        app.chats._call = reply
        with mock.patch.object(nodes, "ask_model", answer), Server(("127.0.0.1", 0), None) as server:
            port = server.server_address[1]
            server.RequestHandlerClass = make_handler(app, port)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            page = browser.new_context(locale=f"{lang}-{lang.upper()}" if lang == "tr" else "en-US", viewport={"width": 1280, "height": 800},
                                       device_scale_factor=1.25, reduced_motion="reduce").new_page()
            page.set_default_timeout(6000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.route("**/api/usage", lambda route: route.fulfill(json=USAGE))

            def lasting(route):
                """The run with the times that such steps take: the example answers at once."""
                data = route.fetch().json()
                at = data["started"] = time.time() - 240
                for name, node in data["nodes"].items():
                    if node.get("finished"):
                        node["started"], at = at, at + SECONDS[name]
                        node["finished"] = at
                    elif node.get("started"):
                        node["started"] = at
                if data.get("finished"):
                    data["finished"] = at
                route.fulfill(json=data)

            def written(route):
                data = route.fetch().json()
                for m in data.get("messages") or []:
                    if m["role"] == "assistant":
                        m["seconds"] = 20 + len(m["text"]) // 30
                route.fulfill(json=data)
            page.route(re.compile(r"/api/runs/[0-9a-f-]+$"), lasting)
            page.route(re.compile(r"/api/chat/[0-9a-f-]+$"), written)
            page.add_init_script("try { localStorage.setItem('mehteran.tips', '[\"offer\",\"none\"]'); } catch {}")

            def shot(name):
                page.mouse.move(0, 0)
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.wait_for_timeout(700)
                page.screenshot(path=str(OUT / f"{lang}-{name}.jpg"), type="jpeg", quality=88)

            def wait(done):
                until = time.time() + 12
                while not done():
                    assert time.time() < until
                    time.sleep(0.1)

            def talk(conv, text, model, **more):
                app.chats.send(conv, text, model, **more)
                wait(lambda: not app.chats.busy(conv))
                last = app.chats.messages(conv)[-1]
                assert last["status"] == "ok", last

            go = lambda address: (page.goto("about:blank"), page.goto(f"http://127.0.0.1:{port}/#{address}"), page.locator("main > .panel:visible").first.wait_for())
            # 1 choose
            go("workflows")
            page.locator("#describe-box textarea").fill(sample["wish"])
            page.locator("#describe-hints button, #describe-hints a").first.wait_for()
            shot("choose")
            # 2 run
            go("workflows/builtin/rfp-compliance-matrix/run")
            for field, name in zip(("rfp", "proposal"), sample["files"]):
                page.locator(f".file-pick:has(#in-{field}) input").set_input_files(str(texts / name))
            page.locator(".run-estimate .estimate-models").wait_for(state="attached")
            shot("run")
            # 3 approve
            page.locator(".run-form button[type=submit]").click()
            page.wait_for_url("**/#runs/*")
            run = page.url.rsplit("/", 1)[-1]
            wait(lambda: engine.get(run)["nodes"]["review"]["status"] == "waiting_approval")
            go(f"runs/{run}")
            page.locator("#node-panel .approval button").first.click()
            page.locator("#node-panel textarea").fill(sample["comment"])
            page.locator("#node-panel").scroll_into_view_if_needed()
            shot("approve")
            # 4 result
            page.locator("#node-panel .btn.primary").click()
            wait(lambda: engine.get(run)["status"] == "succeeded")
            go(f"runs/{run}")
            page.locator(".results, .run-results, #run .card").first.wait_for()
            shot("result")
            # 5 chat
            for title in sample["others"]:
                app.chats.create(title)
            conv = app.chats.create(sample["title"])["id"]
            for text, model in sample["talk"]:
                talk(conv, text, model)
            go(f"chat/{conv}")
            page.locator(".chat-msg.assistant").last.wait_for()
            shot("chat")
            # 6 project
            project = projects.create(app.home, sample["project"], root=str(root), directory=sample["folder"])
            for name, content in sample["before"].items():
                (folder / name).parent.mkdir(parents=True, exist_ok=True)
                (folder / name).write_text(content, encoding="utf-8")
            conv = app.chats.create(sample["task"], project=project["id"], access="edit")["id"]
            talk(conv, sample["order"], "claude")
            go(f"chat/{conv}")
            page.locator(".chat-changes li button").first.click()
            shot("project")
            assert not errors, errors
            page.context.close()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        chrome = p.chromium.launch(channel="chrome", headless=True)
        for name in sys.argv[1:2] or SAMPLE:
            take(chrome, name)
        chrome.close()
