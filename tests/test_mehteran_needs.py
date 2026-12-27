"""The tools a run needs before it starts (mehteran/needs.py) and POST /api/needs."""

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, workflow  # noqa: E402

from mehteran import i18n, needs, schema  # noqa: E402
from mehteran.engine import RunError  # noqa: E402
from mehteran.http_errors import HTTPError  # noqa: E402
from mehteran.nodes import REGISTRY  # noqa: E402
from mehteran.web import App  # noqa: E402

FLOW = workflow(
    "  - {id: read, type: document.extract, label: Read}\n"
    "  - {id: save, type: document.export, label: Save, config: {formats: [%s]}}\n",
    [("read", "save")], inputs="  - {id: doc, type: file}\n")


def without(*names):
    """The tools as on a computer that has all but these."""
    return mock.patch.dict(needs.READY, {name: (lambda name=name: name not in names) for name in needs.READY})


def flow(formats="md"):
    return schema.parse(FLOW % formats)


class NeedsTests(HomeCase):
    def test_the_files_say_which_reader_is_needed(self):
        with without(*needs.READY):
            for name, tools in {"a.pdf": ["pdf"], "a.PNG": ["ocr"], "a.mp3": ["speech"], "a.odt": ["pandoc"], "a.docx": [], "a.txt": []}.items():
                self.assertEqual(list(needs.missing(flow(), {"doc": [name]})), tools, name)
            self.assertEqual(needs.missing(flow(), {}), {})  # no file chosen
            always = schema.parse((FLOW % "md").replace("label: Read}", "label: Read, config: {ocr: always}}"))
            self.assertEqual(list(needs.missing(always, {"doc": ["a.pdf"]})), ["pdf", "ocr"])
            never = schema.parse((FLOW % "md").replace("label: Read}", "label: Read, config: {ocr: never}}"))
            self.assertEqual(needs.missing(never, {"doc": ["a.png"]}), {})

    def test_the_formats_say_which_writer_is_needed_and_one_tool_is_named_once(self):
        with without(*needs.READY):
            self.assertEqual(needs.missing(flow("pdf, epub, docx"), {"doc": ["a.odt"]}), {"pandoc": ["read", "save"], "typst": ["save"]})
        with without("typst"):  # what is installed is not asked for
            self.assertEqual(needs.missing(flow("pdf, epub"), {"doc": ["a.odt"]}), {"typst": ["save"]})

    def test_a_video_needs_ffmpeg_which_speech_to_text_brings(self):
        wf = schema.parse(workflow("  - {id: film, type: video.make, config: {script: hello}}\n", []))
        with without(*needs.READY):
            self.assertEqual(needs.missing(wf, {}), {"speech": ["film"], "typst": ["film"]})
        with without("speech"):  # FFmpeg is there: no speech model is needed for a video
            self.assertEqual(needs.missing(wf, {}), {})

    def test_every_message_and_step_type_exists(self):
        self.assertEqual([key for key in needs.ERRORS if key not in i18n.MESSAGES], [])
        self.assertLessEqual({*needs.ERRORS.values(), *needs.INSTALLED_BY}, set(needs.READY))
        self.assertLessEqual({"document.extract", "document.export", "video.make", "ai.agent", "image.generate"}, set(REGISTRY))


class RouteTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.app = App(self.engine())
        self.addCleanup(self.app.automation.stop)
        (self.home / "templates").mkdir(parents=True, exist_ok=True)
        (self.home / "templates" / "flow.yaml").write_text(FLOW % "epub", encoding="utf-8")

    def test_a_workflow_a_run_and_a_failed_step_ask_for_their_tools(self):
        with without("pandoc"):
            found = self.app.needs(None, {"template": "user:flow", "files": {"doc": ["a.txt"]}})["tools"]
            self.assertEqual([(t["id"], t["steps"], t["job"]) for t in found], [("pandoc", ["Save"], None)])
            self.assertTrue(found[0]["pinned_version"])
            run_id = self.engine_run()
            self.assertEqual(self.app.engine.get(run_id)["nodes"]["save"]["needs"], "pandoc")
            found = self.app.needs(None, {"run": run_id, "files": {}})["tools"]
            self.assertEqual([t["id"] for t in found], ["pandoc"])
            self.assertEqual([t["id"] for t in self.app.needs(None, {"tools": ["pandoc", "typst"]})["tools"]], ["pandoc"])
        with without():
            self.assertEqual(self.app.needs(None, {"tools": ["pandoc"]}), {"tools": []})

    def engine_run(self) -> str:
        doc = self.tmp / "a.txt"
        doc.write_text("hello", encoding="utf-8")
        with mock.patch("mehteran.pandoc.binary", lambda: (None, None)):
            run_id = self.app.engine.start(FLOW % "epub", {}, {"doc": doc})
            self.app.engine.wait(run_id, 30)
        return run_id

    def test_a_wrong_request_is_refused(self):
        for body in ({"tools": ["rm"]}, {"tools": "pandoc"}, {"template": "user:flow", "files": {"doc": "a.txt"}}, {"template": "user:flow", "files": []}):
            with self.assertRaises(HTTPError):
                self.app.needs(None, body if body.get("files") != [] else {**body, "files": [1]})
        with self.assertRaises(RunError):
            self.app.needs(None, {"run": "../x"})


if __name__ == "__main__":
    unittest.main()
