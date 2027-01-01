"""Measured results of models for the lead of a team (mehteran/benchmarks.py): the names, the levels, and a team without them."""

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_support import HomeCase, adapter_cfg, ready_tools  # noqa: E402

from mehteran import asks, benchmarks, providers, team  # noqa: E402
from mehteran.engine import Engine  # noqa: E402


class TableTests(HomeCase):
    def given(self, text) -> None:
        path = self.tmp / "table.json"
        path.write_text(text if isinstance(text, str) else json.dumps(text), encoding="utf-8")
        patch = mock.patch.object(benchmarks, "FILE", path)
        patch.start()
        self.addCleanup(patch.stop)

    def rows(self, **models) -> None:
        self.given({"date": "2026-01-02", "rows": [{"model": name.replace("_", " "), "code": result} for name, result in models.items()]})

    def test_the_table_of_mehteran(self):
        data = json.loads(benchmarks.FILE.read_text(encoding="utf-8"))
        self.assertEqual((data["license"], data["date"][:2]), ("CC BY 4.0", "20"))
        for name in ("claude/opus", "claude/claude-opus-5-6", "codex/gpt-6.3-astra", "codex/gpt-6.3-astra@high", "antigravity/gemini-4-neon"):
            self.assertEqual([*benchmarks.levels(name)], [*benchmarks.KINDS], name)
        for name in ("claude", "codex", "claude/op", "codex/gpt-6", "codex/gpt-6.3", "codex/astra", "antigravity/gemini-pro-orchestrator", "claude/gpt", "mine/gpt-6.3-astra", ""):
            self.assertEqual(benchmarks.levels(name), {}, name)
        self.assertEqual(benchmarks.levels("ollama/qwen3.8:27b", local=True), {})

    def test_a_short_name_is_the_newest_of_its_family(self):
        self.rows(Claude_Opus_5=[900, 890, 910], **{"Claude Opus 5.10": [2000, 1990, 2010], "Claude Opus 5.9": [900, 890, 910], "Claude Opus Mini 7": [900, 890, 910]})
        self.assertEqual(benchmarks.levels("claude/opus"), {"code": "top"})
        self.assertEqual(benchmarks.levels("codex/opus"), {})

    def test_models_with_a_common_interval_share_a_level(self):
        self.rows(a=[1500, 1400, 1600], b=[1390, 1370, 1410], c=[1300, 1290, 1310], d=[1200, 1190, 1210], e=[1100, 1090, 1110], f=[1000, 990, 1010], g=[1, 0, 2])
        self.assertEqual({key: found["code"] for key, found in benchmarks.table()["models"].items()},
                         {"a": "top", "b": "top", "c": "strong", "d": "good", "e": "fair", "f": "basic", "g": "basic"})

    def test_of_the_efforts_the_usual_one_counts(self):
        self.rows(**{"a": [2000, 1990, 2010], "x (Max)": [2000, 1990, 2010], "x (Medium)": [900, 890, 910]})
        self.assertEqual(benchmarks.levels("codex/x"), {"code": "strong"})

    def test_a_table_that_cannot_be_used_is_no_table(self):
        for text in ("", "[]", "{", '{"date": "x"}', '{"date": "x", "rows": [1]}', '{"date": "x", "rows": [{"model": "a", "code": [1]}]}',
                     '{"date": "x", "rows": [{"model": "a", "code": ["b", 1, 2]}]}', '{"date": "x", "rows": [{"model": "a", "code": null}]}'):
            with self.subTest(text):
                self.given(text)
                self.assertEqual((benchmarks.table()["models"], benchmarks.note("claude/opus")), ({}, "not measured"))
        with mock.patch.object(benchmarks, "FILE", self.tmp / "none.json"):
            self.assertEqual(benchmarks.table()["models"], {})


class RosterTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.eng = Engine(self.home, adapter_cfg())
        self.eng.tool_states = ready_tools
        (self.home / "configurations").mkdir(parents=True, exist_ok=True)

    def roster(self) -> dict:
        return {model["name"]: model for model in team.roster(self.eng, self.eng.request())}

    def test_the_lead_sees_levels_only_when_the_user_wants_it(self):
        before = self.roster()
        self.assertNotIn("measured", str(before))
        self.assertNotIn("Levels", team.roster_text([*before.values()]))
        providers.write_settings(self.home, {**providers.read_settings(self.home), "benchmarks": True})
        found = self.roster()
        self.assertEqual([*found], [*before])  # the same models: the levels choose none
        self.assertIn("code: ", found["claude/opus"]["note"])
        self.assertIn("not measured", found["codex"]["note"])  # no model of it is known here
        for text in (asks.definitions([*found.values()], ("none",))[0]["description"], team.plan_request([*found.values()])):
            self.assertIn(f"Arena, {benchmarks.table()['date']}", text)
        with mock.patch.object(benchmarks, "FILE", self.tmp / "none.json"):
            self.assertEqual(self.roster(), before)

    def test_the_models_that_a_tool_named_are_there_under_its_old_name_too(self):
        (self.home / "configurations" / "models.json").write_text('{"chatgpt": ["gpt-x", 1], "claude": "no list"}', encoding="utf-8")
        self.assertIn("codex/gpt-x", self.roster())

    def test_the_lead_chooses_a_model_and_a_tool_alone_only_while_its_models_are_unknown(self):
        found = self.roster()
        self.assertEqual([name for name in found if name.startswith("claude")], ["claude/fable", "claude/opus", "claude/sonnet", "claude/haiku"])
        self.assertIn("default model", found["codex"]["note"])
        names = [f"gpt-{n}" for n in range(9)]
        (self.home / "configurations" / "models.json").write_text(json.dumps({"codex": names}), encoding="utf-8")
        self.assertEqual([name for name in self.roster() if name.startswith("codex")], [f"codex/{name}" for name in names[:team.MODELS_PER_TOOL]])
        self.eng.provider_cfg["providers"]["codex"]["model"] = "gpt-8"  # the user's own default is never cut off
        self.assertEqual([name for name in self.roster() if name.startswith("codex")][:2], ["codex/gpt-8", "codex/gpt-0"])


if __name__ == "__main__":
    unittest.main()
