"""Run with Playwright and local Chrome: python tests/mehteran_schedules_browser.py [folder for screenshots]."""

import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mehteran import schedules
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import ai, fake_cfg, ready_tools, workflow

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None

with TemporaryDirectory() as tmp:
    home = Path(tmp)
    (home / "templates").mkdir()
    for name, kind in (("daily", "text"), ("other", "text"), ("needs-file", "file")):
        (home / "templates" / f"{name}.yaml").write_text(
            workflow(ai("a", "TASK:a {{inputs.topic}}"), [], inputs=f"  - {{id: topic, type: {kind}}}\n").replace("id: test-flow", f"id: {name}"), encoding="utf-8")
    engine = Engine(home, fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    scheduler = schedules.Scheduler(engine, notify_fn=lambda title, text: None)
    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                for width in (375, 1280):
                    page = browser.new_page(locale="tr-TR", viewport={"width": width, "height": 900})
                    errors = []
                    page.on("pageerror", lambda err: errors.append(str(err)))

                    def shot(name):
                        if SHOTS:
                            page.screenshot(path=SHOTS / f"{name}-{width}.png", full_page=True)

                    def fits():
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page scrolls sideways"

                    # the choice is in view without opening "Options"; saving makes a schedule, not a run
                    page.goto(f"http://127.0.0.1:{port}/#workflows/user/daily/run")
                    page.locator("#in-topic").fill("rain")
                    choice = page.get_by_label("Şimdi değil, zamanlayarak çalıştır")
                    assert choice.is_visible(), "The schedule is hidden in the run form"
                    shot("form")
                    choice.check()
                    page.locator(".run-schedule input[type=time]").fill("09:30")
                    page.locator("#sched-name").fill("Sabah")
                    shot("form-open")
                    fits()
                    page.get_by_role("button", name="Zamanlamayı kaydet").click()
                    page.locator("#run-list .rl-schedule").wait_for()
                    [item] = schedules.load(home)
                    assert item["rule"] == {"days": [0, 1, 2, 3, 4, 5, 6], "time": "09:30"} and item["values"] == {"topic": "rain"}

                    # its time comes: one run, with the saved input
                    [run_id] = scheduler.tick(item["next_at"] + 1)
                    assert engine.wait(run_id, 30) == "succeeded"
                    assert engine.get(run_id)["inputs"]["topic"] == "rain"

                    # the workflow's own Runs section: the schedule with its controls, above its runs
                    page.goto(f"http://127.0.0.1:{port}/#workflows/user/daily/runs")
                    row = page.locator("#wf-body .rl-schedule")
                    row.wait_for()
                    assert "Sabah" in row.inner_text() and "09:30" in row.inner_text()
                    assert page.locator("#wf-body .rl-item").count() > 1, "The run of the schedule is listed too"
                    shot("runs")
                    fits()
                    row.get_by_role("button", name="Duraklat", exact=True).click()
                    row.get_by_role("button", name="Sürdür", exact=True).wait_for()
                    assert schedules.load(home)[0]["enabled"] is False
                    row.get_by_role("button", name="Sürdür", exact=True).click()
                    row.get_by_role("button", name="Duraklat", exact=True).wait_for()
                    assert schedules.load(home)[0]["enabled"] is True
                    row.get_by_role("button", name="Düzenle").click()
                    page.locator("#sched-edit-name").fill("Akşam")
                    page.locator("#confirm-dialog input[type=time]").fill("18:00")
                    page.locator("#confirm-dialog button[type=submit]").click()
                    row.get_by_text("Akşam").wait_for()
                    assert schedules.load(home)[0]["rule"]["time"] == "18:00"
                    row.get_by_role("button", name="Şimdi çalıştır").click()
                    page.locator(".run-head").wait_for()
                    assert engine.wait(schedules.load(home)[0]["last_run"], 30) == "succeeded"

                    # another workflow does not show it
                    page.goto(f"http://127.0.0.1:{port}/#workflows/user/other/runs")
                    page.locator("#wf-body .empty").wait_for()
                    assert page.locator("#wf-body .rl-schedule").count() == 0

                    page.goto(f"http://127.0.0.1:{port}/#workflows/user/daily/runs")
                    row.get_by_role("button", name="Sil", exact=True).click()
                    page.locator("#confirm-dialog").get_by_role("button", name="Sil", exact=True).click()
                    row.wait_for(state="detached")
                    assert schedules.load(home) == []

                    # a workflow that needs a file says why there is no choice
                    page.goto(f"http://127.0.0.1:{port}/#workflows/user/needs-file/run")
                    page.get_by_text("Bu iş akışı dosya istediği için zamanlanamaz.").wait_for()
                    assert page.locator("#sched-on").count() == 0
                    shot("needs-file")
                    fits()
                    assert not errors, errors
                    page.close()
                    print(f"{width}px: schedule form, its run, the workflow's schedules and their controls passed", flush=True)
                browser.close()
        finally:
            server.shutdown()
            app.automation.stop()
