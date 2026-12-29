"""The pictures of the README, the documentation and the website: python website/tour/screens.py [en|tr] [folder] [name ...].
Playwright, local Chrome and ffmpeg (for the moving picture).

The real app with the examples in sample.py and screens_sample.py; no model is called. Take the pictures again after a change of the
interface. They go to docs/assets/screens/<lang>-<name>.png and docs/assets/readme/<lang>-<name>.jpg, and the moving one to
docs/assets/readme/hero-<lang>.gif. Names: library, editor, runform, reader (screens); setup, home, parallel, check, run, result, chat,
memory, hero (readme).
"""

import re
import subprocess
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
from screens_sample import SCREENS  # noqa: E402
from shots import USAGE  # noqa: E402

from mehteran import codex_acp, i18n, memory, nodes  # noqa: E402
from mehteran.engine import Engine  # noqa: E402
from mehteran.web import App, Server, make_handler  # noqa: E402
from tests.mehteran_support import adapter_cfg, ready_tools  # noqa: E402

OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs" / "assets"
WANTED = set(sys.argv[3:])
SECONDS = {"synthesis": 74, "check": 58, "profile": 21, "items": 83, "key": 39, "solve": 66, "compare": 34, "fix": 47, "approve": 90}  # else 2
README, SCREEN = {"width": 1280, "height": 720}, {"width": 1360, "height": 860}


def take(browser, lang: str) -> None:
    ours, bid = SCREENS[lang], SAMPLE[lang]
    i18n.set_default(lang)
    with TemporaryDirectory() as tmp:
        engine = Engine(Path(tmp) / "home", adapter_cfg())
        engine.awake, engine.tool_states = False, ready_tools
        app = App(engine)
        codex_acp.ready = lambda: False
        papers = [Path(tmp) / name for name in ours["papers"]]
        for path in papers:
            path.write_text(ours["paper"], encoding="utf-8")
        gates = {name: threading.Event() for name in ("synthesis", "check")}
        texts = {"synthesis": ours["synthesis"], "check": ours["check"], "fix": ours["set"]}

        def answer(ctx, prompt, stem, label="", stop=None, agent=None, chat=None, shape=None):
            if ctx.node_id in gates:
                gates[ctx.node_id].wait(60)
            return texts.get(ctx.node_id, "1. A")

        def reply(where, turn, prompt, about, stem, **more):
            text = next(text for words, text in bid["replies"] if words in prompt.rsplit("\n", 1)[-1])
            turn.stream.write_text(text, encoding="utf-8")
            turn.result.write_text('{"session": "s1", "tools": []}', encoding="utf-8")
            return text
        app.chats._call = reply

        def wait(done):
            until = time.time() + 20
            while not done():
                assert time.time() < until, "waited too long"
                time.sleep(0.1)
        with mock.patch.object(nodes, "ask_model", answer), Server(("127.0.0.1", 0), None) as server:
            port = server.server_address[1]
            server.RequestHandlerClass = make_handler(app, port)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            errors = []

            def lasting(route):
                """A run with the times that such steps take: the example answers at once."""
                data = route.fetch().json()
                running = not data.get("finished")
                at = data["started"] = time.time() - sum(SECONDS.get(name, 2) for name, node in data["nodes"].items() if node.get("started"))
                for name, node in data["nodes"].items():
                    if node.get("finished"):
                        node["started"], at = at, at + SECONDS.get(name, 2)
                        node["finished"] = at
                    elif node.get("started"):
                        node["started"] = at
                if not running:
                    data["finished"] = at
                route.fulfill(json=data)

            def written(route):
                data = route.fetch().json()
                for m in data.get("messages") or []:
                    if m["role"] == "assistant":
                        m["seconds"] = 20 + len(m["text"]) // 30
                route.fulfill(json=data)

            def setup(route):
                """This computer's own answer, with the state of an example: three accounts signed in, seven local tools."""
                data = route.fetch().json()
                for n, tool in enumerate(data["tools"]):
                    here = n < 7 if "local-tools" in route.request.url else tool["id"] != "gemini"
                    tool.update({"installed": here, "running": False} | ({} if "local-tools" in route.request.url else {"signed_in": here}))
                if "primary" in data:
                    data["primary"] = "claude"
                route.fulfill(json=data)

            def window(size, scale, moving=False):
                page = browser.new_context(locale="tr-TR" if lang == "tr" else "en-US", viewport=size, device_scale_factor=scale,
                                           reduced_motion="no-preference" if moving else "reduce").new_page()
                page.set_default_timeout(15000)
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.route("**/api/usage", lambda route: route.fulfill(json=USAGE))
                page.route(re.compile(r"/api/(tools|local-tools)$"), setup)
                page.route(re.compile(r"/api/runs/[0-9a-f-]+$"), lasting)
                page.route(re.compile(r"/api/chat/[0-9a-f-]+$"), written)
                page.add_init_script("try { localStorage.setItem('mehteran.tips', '[\"offer\",\"none\"]'); } catch {}")
                if moving:
                    page.add_init_script("try { localStorage.setItem('mehteran.side', 'closed'); } catch {}")
                return page

            def go(page, address):
                page.goto("about:blank")
                page.goto(f"http://127.0.0.1:{port}/#{address}")
                page.locator("main > .panel:visible").first.wait_for()

            def shot(page, folder, name):
                page.mouse.move(0, 0)
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.wait_for_timeout(800)
                file = OUT / folder / f"{lang}-{name}"
                file.parent.mkdir(parents=True, exist_ok=True)
                if folder == "screens":
                    page.screenshot(path=f"{file}.png")
                else:
                    page.screenshot(path=f"{file}.jpg", type="jpeg", quality=88)

            def wanted(*names):
                return not WANTED or bool(WANTED & set(names))

            def template(name):
                return (ROOT / "mehteran" / "templates" / f"{name}.yaml").read_text(encoding="utf-8")

            def synthesis():
                """A run of the three studies: Claude writes, Codex checks; the gates hold it at each model."""
                for gate in gates.values():
                    gate.clear()
                run = engine.start(template("literature-synthesis"), {"topic": ours["topic"], "language": lang, "model": "claude", "review_model": "codex"},
                                   {f"paper_{n + 1}": path for n, path in enumerate(papers)}, template="builtin:literature-synthesis")
                wait(lambda: engine.get(run)["nodes"]["synthesis"]["status"] == "running")
                return run

            def finish(run):
                for gate in gates.values():
                    gate.set()
                wait(lambda: engine.get(run)["status"] == "succeeded")

            def form(page, name, fields):
                go(page, f"workflows/builtin/{name}/run")
                for field, file in fields.items():
                    page.locator(f".file-pick:has(#in-{field}) input").set_input_files(
                        {"name": file, "mimeType": "application/octet-stream", "buffer": ours["paper"].encode()})
                page.locator(".run-estimate .estimate-models").wait_for(state="attached")
            wide, small = window(SCREEN, 2), window(README, 1.25)
            if wanted("library"):
                go(wide, "workflows")
                wide.locator("#template-grid .tpl-card").first.wait_for()
                shot(wide, "screens", "library")
            if wanted("home"):
                go(small, "workflows")
                small.locator("#describe-box textarea").fill(ours["wish"])
                small.locator("#describe-hints button, #describe-hints a").first.wait_for()
                shot(small, "readme", "library")
            if wanted("editor"):
                go(wide, "workflows/edit/builtin/document-summary")
                wide.locator(".gnode").nth(3).click()
                wide.wait_for_timeout(500)
                shot(wide, "screens", "editor")
            if wanted("runform"):
                form(wide, "document-summary", {"document": ours["papers"][0]})
                wide.locator("#in-audience").fill(ours["audience"])
                shot(wide, "screens", "runform")
            if wanted("parallel", "check", "reader"):
                run = synthesis()
                go(small, f"runs/{run}")
                small.locator("#run .gnode").nth(3).click()
                small.locator("#node-panel h3").first.wait_for()
                shot(small, "readme", "parallel")
                finish(run)
                for page, folder, name, heading in ((wide, "screens", "reader", None), (small, "readme", "check", "check")):
                    go(page, f"runs/{run}")
                    page.locator("#run .results-box").get_by_role("button", name=i18n.ui_strings(lang)["open_full"][lang]).first.click()
                    page.locator("#reader[open]").wait_for()
                    if heading:
                        page.locator("#reader").locator("h2, h3", has_text=re.search(r"## (.+)", ours["check"])[1]).first.evaluate("el => el.scrollIntoView({block: 'start'})")
                    shot(page, folder, name)
            if wanted("run", "result"):
                for gate in gates.values():
                    gate.set()
                run = engine.start(template("exam-practice-set"), {**ours["exam"], "reference_text": ours["example"], "language": lang, "model": "claude", "review_model": "codex"},
                                   {}, template="builtin:exam-practice-set")
                wait(lambda: engine.get(run)["nodes"]["approve"]["status"] == "waiting_approval")
                go(small, f"runs/{run}")
                small.locator("#node-panel .approval button").first.click()
                small.locator("#node-panel textarea").wait_for()
                shot(small, "readme", "run")
                small.locator("#node-panel .btn.primary").click()
                wait(lambda: engine.get(run)["status"] == "succeeded")
                go(small, f"runs/{run}")
                small.locator("#run .results-box").get_by_role("button", name=i18n.ui_strings(lang)["open_full"][lang]).first.click()
                small.locator("#reader[open] h2").first.wait_for()
                small.locator("#reader").get_by_role("heading", level=2).first.evaluate("el => el.scrollIntoView({block: 'start'})")
                shot(small, "readme", "result")
            if wanted("setup"):
                go(small, "setup/accounts")
                small.wait_for_timeout(2500)
                shot(small, "readme", "setup")
            if wanted("chat", "memory"):
                for title in bid["others"]:
                    app.chats.create(title)
                conv = app.chats.create(bid["title"])["id"]
                for text, model in bid["talk"]:
                    app.chats.send(conv, text, model)
                    wait(lambda: not app.chats.busy(conv))
                go(small, f"chat/{conv}")
                small.locator(".chat-msg.assistant").last.wait_for()
                shot(small, "readme", "chat")
                for fact in reversed(ours["facts"]):
                    memory.add(app.home, fact)
                small.locator(".chat-memory-open").click()
                small.locator(".memory-list li").nth(5).wait_for()
                shot(small, "readme", "memory")
            if wanted("hero"):
                hero(window({"width": 1200, "height": 675}, 1, moving=True), ours, form, synthesis, gates, go, engine, wait, lang)
            assert not errors, errors


def hero(page, ours, form, synthesis, gates, go, engine, wait, lang) -> None:
    """The moving picture: the form, the two models at work, the result; each with a line under it."""
    frames: list[tuple[bytes, float]] = []

    def caption(n):
        page.evaluate("""([parts]) => {
            const bar = document.querySelector('#hero-line') || document.body.appendChild(Object.assign(document.createElement('div'), {id: 'hero-line'}));
            Object.assign(bar.style, {position: 'fixed', zIndex: 99, left: 0, right: 0, bottom: 0, height: '72px', display: 'flex', alignItems: 'center',
              justifyContent: 'center', background: '#14213d', color: '#fff', font: '600 23px system-ui', whiteSpace: 'pre'});
            bar.replaceChildren(...parts.split('|').map((text, i) => { const el = document.createElement('span'); el.textContent = text; if (i % 2) el.style.color = '#ffb84d'; return el; }));
        }""", [ours["captions"][n]])

    def film(seconds, still=False):
        page.mouse.move(0, 0)
        page.evaluate("document.activeElement.blur()")
        for _ in range(1 if still else round(seconds / 0.2)):
            frames.append((page.screenshot(), seconds if still else 0.2))
            page.wait_for_timeout(60)
    form(page, "literature-synthesis", {f"paper_{n + 1}": name for n, name in enumerate(ours["papers"])})
    page.locator("#in-topic").fill(ours["topic"])
    page.locator(".run-form button[type=submit]").evaluate("el => { document.activeElement.blur(); scrollBy(0, el.getBoundingClientRect().bottom - innerHeight + 90); }")
    caption(0)
    page.wait_for_timeout(500)
    film(2.8, still=True)
    run = synthesis()
    go(page, f"runs/{run}")
    page.locator("#run .gnode").first.wait_for()
    caption(1)
    page.wait_for_timeout(900)
    film(3)
    gates["synthesis"].set()
    wait(lambda: engine.get(run)["nodes"]["check"]["status"] == "running")
    page.wait_for_timeout(1800)
    caption(2)
    film(3)
    gates["check"].set()
    wait(lambda: engine.get(run)["status"] == "succeeded")
    go(page, f"runs/{run}")
    page.locator("#run .results-box").wait_for()
    caption(3)
    page.wait_for_timeout(900)
    film(3.2, still=True)
    with TemporaryDirectory() as tmp:
        lines = []
        for n, (data, seconds) in enumerate(frames):
            (Path(tmp) / f"{n:03}.png").write_bytes(data)
            lines += [f"file '{n:03}.png'", f"duration {seconds}"]
        (Path(tmp) / "list.txt").write_text("\n".join([*lines, f"file '{len(frames) - 1:03}.png'"]), encoding="utf-8")
        out = OUT / "readme" / f"hero-{lang}.gif"
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Path(tmp) / "list.txt"), "-vf",
                        "scale=960:540:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
                        "-fps_mode", "vfr", str(out)], check=True)


if __name__ == "__main__":
    with sync_playwright() as p:
        chrome = p.chromium.launch(channel="chrome", headless=True)
        for name in [sys.argv[1]] if len(sys.argv) > 1 else SCREENS:
            take(chrome, name)
        chrome.close()
