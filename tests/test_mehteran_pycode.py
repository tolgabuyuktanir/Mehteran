"""Python code in a sandbox (mehteran/pycode.py) and the step code.python.

The last class runs the real sandbox: where it is installed, and with MEHTERAN_TEST_SANDBOX=1 (the CI) it is downloaded first."""

import hashlib
import json
import os
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, workflow  # noqa: E402
from test_mehteran_pictures import png  # noqa: E402

from mehteran import needs, pycode, schema  # noqa: E402
from mehteran.localtools import ToolError  # noqa: E402
from mehteran.web import App  # noqa: E402

CORE = {"info": {"python": "3.14"}, "packages": {
    "numpy": {"name": "numpy", "version": "2", "file_name": "numpy.whl", "sha256": hashlib.sha256(b"numpy.whl").hexdigest(), "depends": []},
    "pandas": {"name": "pandas", "version": "3", "file_name": "pandas.whl", "sha256": hashlib.sha256(b"pandas.whl").hexdigest(), "depends": ["numpy"]}}}


class PackageTests(HomeCase):
    def setUp(self):
        super().setUp()
        runtime = mock.patch.object(pycode.paths, "runtime", lambda: self.home / ".runtime")
        runtime.start()
        self.addCleanup(runtime.stop)
        for path, text in ((pycode._deno(), ""), (pycode._pyodide() / "pyodide.mjs", ""), (pycode._pyodide() / "pyodide-lock.json", json.dumps(CORE))):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.asked = []

        def download(url, dest, sha256):
            self.asked.append(url)
            self.assertEqual(hashlib.sha256(dest.name.encode()).hexdigest(), sha256)
            dest.write_bytes(b"x")
        found = mock.patch.object(pycode, "download_verified", download)
        found.start()
        self.addCleanup(found.stop)

    def test_the_names_of_packages(self):
        self.assertEqual(pycode.packages("Pandas\n\n openpyxl >= 3.1, <4  # tables\npython_docx\npandas"), ["openpyxl>=3.1,<4", "pandas", "python-docx"])
        self.assertEqual(pycode.packages(""), [])
        for bad in ("git+https://a.example/x", "https://a.example/x.whl", "./x", "--index-url=x", "a b", "pandas; import os", "x @ file:///etc", "pandas>=", "-r x", "a\\b"):
            with self.assertRaises(ToolError, msg=bad):
                pycode.packages(bad)
        with self.assertRaises(ToolError):
            pycode.packages("\n".join(f"p{n}" for n in range(31)))

    def test_packages_are_downloaded_once_and_only_by_prepare(self):
        self.assertFalse(pycode.prepared(["pandas"]))
        with self.assertRaises(ToolError) as caught:
            pycode.run("1", {}, [], ["pandas"], 5)
        self.assertEqual(caught.exception.args[0].key, "python_packages_missing")
        with mock.patch.object(pycode, "_call", side_effect=AssertionError("PyPI is not asked for Pyodide's own packages")):
            pycode.prepare(["pandas"])
        self.assertEqual(sorted(url.rpartition("/")[2] for url in self.asked), ["numpy.whl", "pandas.whl"])
        self.assertTrue(all(url.startswith(pycode.WHEELS_URL) for url in self.asked))
        self.assertTrue(pycode.prepared(["pandas"]))
        pycode.prepare(["pandas"])
        pycode.prepare(["numpy"])
        self.assertEqual(len(self.asked), 2)
        (self.home / ".runtime" / "python" / "wheels" / "numpy.whl").unlink()
        self.assertFalse(pycode.prepared(["pandas"]))

    def test_other_packages_come_from_pypi_with_its_sum(self):
        def answer(address, checksum=hashlib.sha256(b"tiny-1.whl").hexdigest()):
            tiny = {"name": "tiny", "version": "1", "file_name": address, "sha256": checksum, "depends": ["pandas"]}
            own = {name: {**one, "file_name": f"/anywhere/{one['file_name']}"} for name, one in CORE["packages"].items()}
            return [{"set": {"packages": {**own, "tiny": tiny}, "names": ["Tiny"]}}], ""
        with mock.patch.object(pycode, "_call", return_value=answer(pycode.PYPI_FILES + "packages/ab/tiny-1.whl")):
            pycode.prepare(["tiny"])
        self.assertEqual(sorted(pycode._set(["tiny"])["packages"]), ["numpy", "pandas", "tiny"])
        self.assertIn(pycode.PYPI_FILES + "packages/ab/tiny-1.whl", self.asked)
        for bad in (answer("https://evil.example/tiny-1.whl"), answer(pycode.PYPI_FILES + "tiny-1.tar.gz"), answer(pycode.PYPI_FILES + "tiny-1.whl", "none"),
                    ([{"error": "Traceback\nValueError: Can't find a pure Python 3 wheel for 'tiny'.\nSee: x"}], "")):
            with mock.patch.object(pycode, "_call", return_value=bad), self.assertRaises(ToolError):
                pycode.prepare(["tiny>=1"])
            self.assertFalse(pycode.prepared(["tiny>=1"]))

    def test_the_process_gets_no_right_but_to_read_its_own_places(self):
        seen = []

        def popen(argv, **more):
            seen.append((argv, more["env"]))
            raise OSError("stop")
        with mock.patch.dict(os.environ, {"MY_SECRET": "x"}), mock.patch.object(pycode.subprocess, "Popen", popen):
            for job in ({"code": "1"}, {"resolve": ["tiny"]}):
                with self.assertRaises(OSError):
                    pycode._call(job, 5, None)
        for (argv, env), net in zip(seen, ("--deny-net", "--allow-net=pypi.org,files.pythonhosted.org")):
            rights = [one for one in argv if one.startswith("--allow") or one == "-A"]
            self.assertEqual([one.partition("=")[0] for one in rights], ["--allow-read"] + (["--allow-net"] if "allow" in net else []))
            self.assertIn(net, argv)
            for option in ("--no-prompt", "--no-remote", "--no-npm", "--no-config", "--deny-import"):
                self.assertIn(option, argv)
            read = rights[0].partition("=")[2].split(",")
            self.assertEqual([Path(one).name for one in read], ["in", "job.json", f"pyodide-{pycode.PYODIDE}", "wheels"])
            self.assertNotIn("MY_SECRET", env)
            self.assertNotEqual(env["HOME"], os.path.expanduser("~"))
        with mock.patch.object(pycode.paths, "runtime", lambda: self.home / "a,b"), mock.patch.object(pycode.subprocess, "Popen", popen):
            with self.assertRaises(ToolError):  # Deno would read this as two folders
                pycode._call({"code": "1"}, 5, None)
        self.assertEqual(len(seen), 2)

    def test_the_names_of_files_are_safe(self):
        for name, safe in (("../../x.txt", "_.._x.txt"), ("a/b.csv", "a_b.csv"), ("C:\\x", "C__x"), ("", "file"), ("..", "file"), ("NUL.txt", "_NUL.txt"), ("çay 1.csv", "çay 1.csv"), ("a\x00b", "a_b")):
            self.assertEqual(pycode.file_name(name), safe)


FLOW = workflow(
    "  - {id: read, type: document.extract, label: Read, config: {file: \"{{inputs.doc}}\"}}\n"
    "  - {id: sums, type: code.python, label: Sums, config: {code: \"print({'a': 1}, '{{inputs.nobody}}')\", packages: pandas}}\n"
    "  - {id: save, type: document.export, label: Save, config: {formats: [md, docx]}}\n",
    [("read", "sums"), ("sums", "save")], inputs="  - {id: doc, type: file, multiple: true}\n  - {id: who, type: text}\n")


class StepTests(HomeCase):
    def go(self, made, text="**Sum:** 6\n", flow=FLOW):
        engine, given = self.engine(), []

        def run(code, data, files, wanted, seconds, abort=None, say=None):
            given.append((code, data, [(name, path.read_bytes()) for name, path in files], wanted))
            if isinstance(made, Exception):
                raise made
            return text, made
        for folder in ("one", "two"):
            (self.tmp / folder).mkdir(exist_ok=True)
            (self.tmp / folder / "data.txt").write_text(folder, encoding="utf-8")
        with mock.patch.object(pycode, "run", run):
            run_id = engine.start(flow, {"who": "Ada"}, {"doc": [str(self.tmp / "one" / "data.txt"), str(self.tmp / "two" / "data.txt")]})
            engine.wait(run_id, 60)
        return engine, engine.get(run_id), given

    def test_the_code_gets_the_texts_the_form_and_the_files(self):
        engine, run, given = self.go({"chart.PNG": png(40, 30), "table.csv": b"a\n1\n"})
        self.assertEqual(run["status"], "succeeded", run)
        code, data, files, wanted = given[0]
        self.assertEqual(code, "print({'a': 1}, '{{inputs.nobody}}')", "no placeholder is written into code")
        self.assertEqual((data["files"], data["inputs"], wanted), (["data.txt", "data-2.txt"], {"doc": ["data.txt", "data-2.txt"], "who": "Ada"}, ["pandas"]))
        self.assertEqual([content for _, content in files], [b"one", b"two"])
        self.assertIn("one", data["texts"]["read"])
        self.assertEqual(data["text"], data["texts"]["read"].strip())
        outputs = run["nodes"]["sums"]["outputs"]
        self.assertEqual({port: Path(rel).name for port, rel in outputs.items()}, {"text": "text.md", "file": "table.csv", "image": "chart.PNG"})
        with zipfile.ZipFile(engine.artifact(run["id"], run["nodes"]["save"]["outputs"]["docx"])) as word:  # the chart is in the document
            self.assertTrue([name for name in word.namelist() if name.startswith("word/media/")])

    def test_several_files_come_as_one_and_none_is_no_error(self):
        engine, run, _ = self.go({"a.csv": b"1", "b.csv": b"2"})
        with zipfile.ZipFile(engine.artifact(run["id"], run["nodes"]["sums"]["outputs"]["file"])) as pack:
            self.assertEqual(pack.namelist(), ["a.csv", "b.csv"])
        engine, run, _ = self.go({})
        self.assertEqual((run["status"], list(run["nodes"]["sums"]["outputs"])), ("succeeded", ["text"]))

    def test_an_error_of_the_code_is_the_error_of_the_step(self):
        engine, run, _ = self.go(pycode.CodeError(pycode._own_part('Traceback (most recent call last):\n  File "/lib/x.py", line 1\n  File "code.py", line 4, in <module>\n    1/0\nZeroDivisionError: division by zero')))
        node = run["nodes"]["sums"]
        self.assertEqual(node["status"], "failed")
        self.assertIn('File "code.py", line 4', node["error"])
        self.assertNotIn("/lib/x.py", node["error"])

    def test_what_the_check_of_a_workflow_says(self):
        for config, key in (("{}", "code"), ('{code: " "}', "code"), ("{code: x, packages: \"git+https://a.example\"}", "packages"), ("{code: 5}", "code")):
            with self.assertRaises(schema.WorkflowError, msg=config) as caught:
                schema.parse(workflow(f"  - {{id: sums, type: code.python, config: {config}}}\n", []))
            self.assertEqual([p.where for p in caught.exception.problems], [f"nodes.sums.config.{key}"])
        self.assertEqual([p.key for p in schema.warnings(schema.parse(workflow("  - {id: sums, type: code.python, config: {code: \"1\"}}\n", []))) if p.key == "warn_step_no_input"], [])

    def test_the_sandbox_and_the_packages_are_asked_for_before_the_run(self):
        wf, app = schema.parse(FLOW), App(self.engine())
        self.addCleanup(app.automation.stop)
        (self.home / "templates").mkdir(parents=True, exist_ok=True)
        (self.home / "templates" / "flow.yaml").write_text(FLOW, encoding="utf-8")
        with mock.patch.object(pycode, "ready", lambda: True), mock.patch.dict(needs.READY, {"python": lambda: True}):
            with mock.patch.object(pycode, "prepared", lambda names: True):
                self.assertNotIn("python", needs.missing(wf, {}))
            with mock.patch.object(pycode, "prepared", lambda names: False), mock.patch.object(app, "_local_job", side_effect=lambda key, args: args) as job:
                self.assertEqual(needs.missing(wf, {})["python"], ["sums"])
                found = app.needs(None, {"template": "user:flow"})["tools"]
                self.assertEqual([(t["id"], t["steps"], t["packages"]) for t in found if t["id"] == "python"], [("python", ["Sums"], [["pandas"]])])
                match = [None, "python"]
                self.assertEqual(app.local_install(match, {"packages": [["pandas", "Numpy"], ["x"]]}), ["python", "numpy\npandas", "x"])
                for bad in ("x", [["git+https://a.example"]], [[5]]):
                    with self.assertRaises(Exception, msg=bad):
                        app.local_install(match, {"packages": bad})
                self.assertEqual(job.call_count, 1)


REAL = os.environ.get("MEHTERAN_TEST_SANDBOX") == "1"

ESCAPES = '''
from pyodide.code import run_js
secret, program = SECRET
tries = {
    "read": f"Deno.readTextFileSync({secret!r})", "job": "Deno.readTextFileSync('job.json')", "list": "[...Deno.readDirSync('.')].length",
    "node": f"process.getBuiltinModule('node:fs').readFileSync({secret!r}, 'utf8')", "write": "Deno.writeTextFileSync('made.txt', 'x')",
    "run": f"new Deno.Command({program!r}).outputSync().code", "node run": "process.getBuiltinModule('node:child_process').execSync('git')+''",
    "env": "JSON.stringify(Deno.env.toObject())", "listen": "Deno.listen({port: 0})+''", "library": "Deno.dlopen('x', {})+''", "host": "Deno.hostname()",
}
for name, code in tries.items():
    try:
        print("GOT", name, run_js(code))
    except BaseException as error:
        assert "NotCapable" in str(error), (name, str(error)[:300])
later = {"fetch": "fetch('https://pypi.org')", "import": "import('https://esm.sh/lodash')", "npm": "import('npm:lodash')", "local": f"import({secret!r})",
         "tcp": "Deno.connect({hostname: '1.1.1.1', port: 443})", "again": "Deno.permissions.request({name: 'read'}).then((r) => { if (r.state !== 'granted') throw new Error(r.state); })"}
for name, code in later.items():
    if (await run_js(f"(async () => {{ try {{ await {code}; return true; }} catch {{ return false; }} }})()")):
        print("GOT", name)
print("end")
'''


@unittest.skipUnless(REAL or pycode.ready(), "the Python sandbox is not installed")
class RealTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        cls.tmp = Path(folder.name).resolve()
        if REAL:
            runtime = mock.patch.object(pycode.paths, "runtime", lambda: cls.tmp / "run time çay")  # signs that a path may have
            runtime.start()
            cls.addClassCleanup(runtime.stop)
            pycode.install()

    def test_it_calculates_reads_and_saves(self):
        data = self.tmp / "data.csv"
        data.write_text("a,b\n1,2\n", encoding="utf-8")
        text, made = pycode.run("print('çay', text)\nopen('out.txt', 'w').write(open('my data.csv').read())\nimport sys; sys.stdout.write('end')\nlen(text)",
                                {"text": "\"'\\ü"}, [("my data.csv", data)], [], 90)
        self.assertEqual((text, made), ("çay \"'\\ü\nend4\n", {"out.txt": b"a,b\n1,2\n"}))
        self.assertEqual(pycode.run("open('x', 'w').close(); import sys; sys.exit(0)", {}, [], [], 90), ("", {"x": b""}))
        with self.assertRaises(pycode.CodeError) as caught:
            pycode.run("def f():\n    return 1 / 0\nf()", {}, [], [], 90)
        self.assertRegex(str(caught.exception), r'\ATraceback.*\n  File "code.py", line 3(.|\n)*ZeroDivisionError')

    def test_the_code_reaches_nothing_of_the_computer(self):
        secret = self.tmp / "secret.txt"
        secret.write_text("secret", encoding="utf-8")
        text, made = pycode.run(ESCAPES.replace("SECRET", repr((str(secret), sys.executable))), {}, [], [], 90)
        self.assertEqual((text, made), ("end\n", {}))

    def test_it_is_stopped(self):
        with self.assertRaises(ToolError) as caught:
            pycode.run("while True: pass", {}, [], [], 6)
        self.assertEqual(caught.exception.args[0].key, "tool_timeout")
        with self.assertRaises(ToolError) as caught:
            pycode.run("while True: print('x' * 100000)", {}, [], [], 90)
        self.assertEqual(caught.exception.args[0].key, "python_too_much")
        stop = threading.Event()
        threading.Timer(3, stop.set).start()
        with self.assertRaises(InterruptedError):
            pycode.run("while True: pass", {}, [], [], 90, stop)

    @unittest.skipUnless(REAL, "downloads packages")
    def test_packages_of_pyodide_and_of_pypi(self):
        pycode.prepare(["openpyxl>=3.1", "pandas"])
        text, made = pycode.run("import pandas\npandas.DataFrame({'a': [1, 2]}).to_excel('t.xlsx')\nprint(pandas.read_excel('t.xlsx')['a'].sum())", {}, [], ["openpyxl>=3.1", "pandas"], 90)
        self.assertEqual((text, made["t.xlsx"][:2]), ("3\n", b"PK"))
        with self.assertRaises(ToolError):
            pycode.prepare(["torch"])

    @unittest.skipUnless(REAL, "downloads packages")
    def test_a_chart_that_was_not_saved_is_saved(self):
        pycode.prepare(["matplotlib"])
        draw = "import matplotlib.pyplot as plt\nplt.plot([1, 2])\n"
        made = pycode.run(draw + "plt.show()", {}, [], ["matplotlib"], 90)[1]
        self.assertEqual((list(made), made["chart.png"][:4]), (["chart.png"], b"\x89PNG"))
        self.assertEqual(list(pycode.run(draw + "plt.savefig('own.svg')", {}, [], ["matplotlib"], 90)[1]), ["own.svg"])


if __name__ == "__main__":
    unittest.main()
