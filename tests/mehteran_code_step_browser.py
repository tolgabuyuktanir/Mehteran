"""Run with Playwright and local Chrome: python tests/mehteran_code_step_browser.py [screenshot folder].

A workflow with a step of Python code: the editor shows the code as code, "Start" names the sandbox and the packages of the step first, and the
run page gives the text, the table and the chart. The sandbox is a fake; with MEHTERAN_TEST_SANDBOX=1 it is the real one, downloaded into the
folder of MEHTERAN_RUNTIME_ROOT.
"""

import os
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_mehteran_pictures import png
from mehteran import needs, pycode
from mehteran.engine import Engine
from mehteran.web import App, Server, make_handler
from tests.mehteran_support import fake_cfg, ready_tools, workflow

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
REAL = os.environ.get("MEHTERAN_TEST_SANDBOX") == "1"
CODE = """import pandas as pd
import matplotlib.pyplot as plt

table = pd.read_csv(inputs["data"])
total = table.groupby("city")["sales"].sum().sort_values()
print("| City | Sales |\\n|---|---|")
for city, sales in total.items():
    print(f"| {city} | {sales} |")
total.to_excel("totals.xlsx")
total.plot.barh(color="#1d4ed8", title="Sales by city")
plt.tight_layout()
plt.savefig("chart.png", dpi=110)
"""
FLOW = workflow("  - id: sums\n    type: code.python\n    label: Add up the sales\n    config:\n      packages: |\n        pandas\n        matplotlib\n        openpyxl\n      code: |\n"
                + "".join(f"        {line}\n" for line in CODE.splitlines())
                + "  - {id: save, type: document.export, label: Save the report, config: {formats: [md, docx]}}\n",
                [("sums", "save")], inputs="  - {id: data, type: file, label: Sales table}\n")
TABLE = "| City | Sales |\n|---|---|\n| İzmir | 30 |\n| Bursa | 45 |\n| Ankara | 70 |\n"

with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    home = Path(tmp) / "home"
    engine = Engine(home, fake_cfg())
    engine.awake = False
    engine.tool_states = ready_tools
    app = App(engine)
    (home / "templates").mkdir(parents=True, exist_ok=True)
    (home / "templates" / "sales.yaml").write_text(FLOW, encoding="utf-8")
    data = Path(tmp) / "sales.csv"
    data.write_text("city,sales\nAnkara,40\nİzmir,30\nBursa,45\nAnkara,30\n", encoding="utf-8")
    there, jobs, log = [False], {}, []

    def install(key, args):
        log.append(args)
        jobs[f"local:{key}"] = time.monotonic() + 1.2
        return {"message": "Installing"}

    def info(key):
        if key in jobs and time.monotonic() >= jobs[key]:
            there[0] = True
        return {"running": not there[0], "code": 0 if there[0] else None, "log": ""} if key in jobs else None

    fakes = [] if REAL else [
        mock.patch.object(app, "_local_job", install), mock.patch.object(app.jobs, "info", info), mock.patch.object(pycode, "ready", lambda: there[0]),
        mock.patch.dict(needs.READY, {"python": lambda: there[0]}), mock.patch.object(pycode, "prepared", lambda names: there[0]),
        mock.patch.object(pycode, "run", lambda *a, **k: (TABLE, {"totals.xlsx": b"PK", "chart.png": png(320, 200)}))]
    for one in fakes:
        one.start()
    with Server(("127.0.0.1", 0), None) as server:
        port = server.server_address[1]
        server.RequestHandlerClass = make_handler(app, port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_context(locale="en-US", viewport={"width": 1500, "height": 950}).new_page()
            page.set_default_timeout(90000 if REAL else 10000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))

            def shot(name, full=False):
                if SHOTS:
                    page.wait_for_timeout(500)
                    page.screenshot(path=str(SHOTS / f"code-{name}.png"), full_page=full)

            # the editor: the code as code, saved as it was typed
            page.goto(f"http://127.0.0.1:{port}/#workflows/edit/user/sales")
            page.locator('[data-node="sums"], [data-id="sums"]').first.click()
            code = page.locator('#inspector [data-key="nodes.sums.config.code"]')
            code.wait_for()
            assert code.input_value() == CODE
            assert code.get_attribute("dir") == "ltr" and "mono" in code.get_attribute("class")
            assert page.locator('#inspector [data-key="nodes.sums.config.packages"]').input_value().split() == ["pandas", "matplotlib", "openpyxl"]
            shot("editor")

            # "Start" asks for the sandbox and the packages first
            page.goto("about:blank")
            page.goto(f"http://127.0.0.1:{port}/#workflows/user/sales/run")
            page.locator(".run-form input[type=file]").first.set_input_files(str(data))
            page.locator(".run-start button").click()
            row = page.locator('#confirm-dialog .need-row[data-id="python"]')
            row.wait_for()
            assert "Run Python code" in row.inner_text() and "matplotlib, openpyxl, pandas" in row.inner_text() and "Add up the sales" in row.inner_text()
            shot("ask")
            assert not engine.list()
            page.get_by_role("button", name="Install and start").click()
            page.locator(".badge", has_text="Succeeded").first.wait_for()
            assert REAL or log == [["python", "matplotlib\nopenpyxl\npandas"]]
            outputs = engine.get(engine.list()[0]["id"])["nodes"]["sums"]["outputs"]
            assert sorted(outputs) == ["file", "image", "text"], outputs
            page.locator(".results-box").wait_for()
            page.locator(".results-box td", has_text="Ankara").first.wait_for()
            shot("results", True)
            page.set_viewport_size({"width": 390, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

            page.goto(f"http://127.0.0.1:{port}/#setup/tools")
            page.locator('.local-tool[data-id="python"]').get_by_text("Run Python code").wait_for()
            assert errors == [], errors
            browser.close()
        server.shutdown()
    for one in fakes:
        one.stop()
print("ok")
