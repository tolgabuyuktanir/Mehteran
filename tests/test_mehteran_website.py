"""The animated request on the website (website/src/components/RequestPlayer.js) shows the order and the reasons that Mehteran's own code gives.

This test asks the code again, so the page cannot say anything else. After a change: python -m tests.test_mehteran_website --write
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mehteran import codex_acp, i18n
from mehteran.engine import Engine
from mehteran.request import Request

DATA = Path(__file__).resolve().parents[1] / "website" / "src" / "data" / "requests.json"
READY = {"installed": True, "signed_in": True}
TOOLS = {"claude": READY, "codex": READY, "antigravity": READY, "ollama": {**READY, "models": ["qwen3:8b"]}}
ORDER = ["claude", "codex", "antigravity", "ollama"]
# What each example sends, and the tools whose usage limit is reached.
EXAMPLES = {
    "message": (Request(access="edit"), {}),
    "limit": (Request(access="edit"), {"claude": 9e9}),
    "local": (Request(privacy="local"), {}),
    "night": (Request(origin="schedule"), {}),
}


def asked() -> dict:
    """{example: {"order": the models that can do the work, best first, "refused": {tool: {language: reason}}}}"""
    out: dict = {}
    # as if Codex's bridge were installed: the page must not depend on this computer
    with tempfile.TemporaryDirectory() as tmp, mock.patch.object(codex_acp, "ready", return_value=True):
        engine = Engine(Path(tmp))
        engine.tool_states = lambda: TOOLS
        for name, (request, limited) in EXAMPLES.items():
            with mock.patch.object(engine, "known_limits", lambda *_, now=limited: now):
                order = [tool for model in engine.choose(request, "auto")[0] if (tool := model.split("/")[0]) not in limited]  # as Chats._successor
            refused: dict = {}
            for lang in ("en", "tr"):
                i18n.set_request(lang)
                for tool in ORDER:
                    if why := engine.refusal(request, "ollama/qwen3:8b" if tool == "ollama" else tool):
                        refused.setdefault(tool, {})[lang] = why
            out[name] = {"order": order, "refused": refused}
    i18n.set_request(None)
    return out


class RequestPlayerTests(unittest.TestCase):
    def test_the_page_shows_what_the_code_decides(self):
        self.assertEqual(json.loads(DATA.read_text(encoding="utf-8")), asked())


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        DATA.parent.mkdir(parents=True, exist_ok=True)
        DATA.write_text(json.dumps(asked(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        unittest.main()
