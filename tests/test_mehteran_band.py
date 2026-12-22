"""The band (ui/band.js): each step type has a player, each player has a drawing and a name, and the drawn files
are current."""

import json
import shutil
import subprocess
import unittest

from mehteran import paths
from mehteran.i18n import UI
from mehteran.nodes import REGISTRY

ROOT = paths.CODE.parent
UI_DIR = paths.CODE / "ui"


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class BandTests(unittest.TestCase):
    def test_every_step_type_has_a_player_with_a_drawing_and_a_name(self):
        script = ("const fs = require('fs'), vm = require('vm');"
                  f"const code = fs.readFileSync({json.dumps(str(UI_DIR / 'band.js'))}, 'utf8');"
                  "console.log(vm.runInNewContext(code + '\\nJSON.stringify([PLAYERS, Object.keys(BAND)])', {}));")
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, encoding="utf-8", check=True, timeout=60).stdout
        players, drawn = json.loads(out)
        self.assertEqual(sorted(players), sorted(REGISTRY))
        self.assertEqual(sorted(set(players.values())), sorted(drawn))
        self.assertEqual([p for p in drawn if not all(UI.get(f"player_{p}", {"": ""}).values())], [])

    def test_the_drawn_files_are_current(self):
        done = subprocess.run(["node", str(ROOT / "scripts" / "band_svg.js"), "--check"], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
