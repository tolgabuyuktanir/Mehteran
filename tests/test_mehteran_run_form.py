"""The two parts of the run form (runFormParts in mehteran/ui/app.js), run with Node.js on small forms and on every
built-in template: what a run is about never stands under "Optional"."""

import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase  # noqa: E402

from mehteran import schema, templates  # noqa: E402

APP = Path(__file__).resolve().parent.parent / "mehteran" / "ui" / "app.js"


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class RunFormTests(HomeCase):
    def parts(self, forms: dict[str, list[dict]]) -> dict[str, dict]:
        """{name: {main, later, pairs}}, each a list of input ids."""
        source = re.search(r"^function runFormParts\(.*?^}\n", APP.read_text(encoding="utf-8"), re.M | re.S)[0]
        script = source + """
const forms = JSON.parse(require("fs").readFileSync(0, "utf8")), out = {}, ids = (list) => [...list].map((f) => f.spec.id);
for (const [name, specs] of Object.entries(forms)) {
  const {main, later, pairs} = runFormParts(specs.map((spec) => ({spec})));
  out[name] = {main: ids(main), later: ids(later), pairs: ids(pairs)};
}
console.log(JSON.stringify(out));"""
        run = subprocess.run(["node", "-e", script], input=json.dumps(forms), capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_the_parts(self):
        def text(i, **more):
            return {"id": i, "type": "text", **more}
        note = text("note", multiline=True, required=False)
        paste, upload = text("paste", multiline=True, required=False), {"id": "upload", "type": "file", "required": False}
        language, level = {"id": "language", "type": "language"}, text("level", required=False)
        got = self.parts({
            "required": [note, {"id": "file", "type": "file"}, upload, language],
            "pair": [paste, upload, note, language],
            "pair_apart": [paste, language, upload],
            "no_pair": [paste, note, level, language],
            "only_short": [level, language],
        })
        self.assertEqual(got["required"], {"main": ["file", "language"], "later": ["note", "upload"], "pairs": []})
        self.assertEqual(got["pair"], {"main": ["paste", "upload", "language"], "later": ["note"], "pairs": ["upload"]})
        self.assertEqual(got["pair_apart"], {"main": ["paste", "language", "upload"], "later": [], "pairs": []})
        self.assertEqual(got["no_pair"], {"main": ["paste", "note", "language"], "later": ["level"], "pairs": []})
        self.assertEqual(got["only_short"], {"main": ["language"], "later": ["level"], "pairs": []})

    def test_every_builtin_form_keeps_all_its_inputs(self):
        forms = {}
        for template_id in templates.ids("builtin", self.home):
            inputs = schema.parse(templates.read("builtin", template_id, self.home)).inputs
            forms[template_id] = [{**spec, "id": i} for i, spec in inputs.items() if spec["type"] != "provider"]
        for template_id, part in self.parts(forms).items():
            with self.subTest(template=template_id):
                specs = {spec["id"]: spec for spec in forms[template_id]}
                self.assertEqual(sorted(part["main"] + part["later"]), sorted(specs))
                self.assertFalse([i for i in part["later"] if specs[i].get("required") is not False])
                if template_id != "exam-practice-set":  # its choices alone are enough for a run
                    self.assertTrue([i for i in part["main"] if specs[i]["type"] in ("file", "text", "url")])


if __name__ == "__main__":
    unittest.main()
