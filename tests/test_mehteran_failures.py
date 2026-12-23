"""The kinds of failures (mehteran/failures.py) and what the engine does after one: no useless retry, and another model."""

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_support import HomeCase, ai, workflow  # noqa: E402

from mehteran import failures, i18n, providers  # noqa: E402
from mehteran.engine import error_help  # noqa: E402


class KindTests(unittest.TestCase):
    def test_the_words_of_the_tools(self):
        for kind, texts in {
            "credit": ["Credit balance is too low", 'HTTP 429: {"error": {"code": "insufficient_quota"}}', "HTTP 402: Payment Required"],
            "long": ["Prompt is too long", "This model's maximum context length is 8192 tokens", "context_length_exceeded",
                     "Codex ran out of room in the model's context window."],
            "model": ["model_not_found", "The model `gpt-9` does not exist or you do not have access to it.",
                      "There's an issue with the selected model (opus-9)."],
            "signin": ["Not logged in · Please run /login", "API Error: 401 Unauthorized"],
            "offline": ["getaddrinfo ENOTFOUND api.example.com", "[Errno 61] Connection refused"],
            "": ["exit code 1, empty answer", "HTTP 500", "line 4012 is too long", "", None],
        }.items():
            for text in texts:
                self.assertEqual(failures.kind(text), kind, text)

    def test_mehterans_own_messages_in_every_language(self):
        for lang in i18n.MESSAGES["command_not_found"]:
            for key, values, kind in (("command_not_found", {"command": "claude"}, "missing"), ("ollama_too_long", {"tokens": 8192}, "long"),
                                      ("node_timeout", {"seconds": 60}, "timeout")):
                self.assertEqual(failures.kind(i18n.MESSAGES[key][lang].format(**values)), kind, (key, lang))

    def test_the_advice_of_the_run_page(self):
        self.assertEqual(error_help("Prompt is too long"), "long")
        self.assertEqual(error_help("Part 2: Credit balance is too low", "map_part_failed"), "credit")
        self.assertEqual(error_help("Prompt is too long", "rejected_with_comment"), "")


class OtherModelTests(HomeCase):
    def run_step(self, prompt: str, expect: str = "succeeded", engine=None, **step):
        engine = engine or self.engine()
        run_id = engine.start(workflow(ai("a", f"TASK:a {prompt}", **step), []))
        self.assertEqual(engine.wait(run_id, 60), expect, engine.get(run_id)["nodes"])
        calls = sorted(engine.store.calls(0), key=lambda c: c["started"])
        return engine, run_id, [c["provider"] for c in calls]

    def failing(self, n: int, why: str = "") -> str:
        return f"FAIL={n}:{(self.tmp / 'count').as_posix()}" + (f" WHY={why}" if why else "")

    def test_the_fallback_takes_over_after_the_last_attempt(self):
        engine, run_id, calls = self.run_step(self.failing(2), retries=1, fallback_provider="chatgpt")
        self.assertEqual(calls, ["fake", "fake", "chatgpt"])
        self.assertEqual(engine.get(run_id)["providers"]["a"], "chatgpt")
        self.assertEqual([e["key"] for e in engine.store.events(run_id) if e["kind"] == "provider_switched"], ["event_switched_failed"])

    def test_the_fallback_gets_one_attempt(self):
        _, _, calls = self.run_step(self.failing(9), "failed", retries=1, fallback_provider="chatgpt")
        self.assertEqual(calls, ["fake", "fake", "chatgpt"])

    def test_a_failure_that_stays_is_not_tried_again(self):
        for tried, why in enumerate(("Prompt_is_too_long", "Credit_balance_is_too_low", "Not_logged_in", "model_not_found"), 1):
            with self.subTest(why):
                (self.tmp / "count").unlink(missing_ok=True)
                engine, run_id, calls = self.run_step(self.failing(9, why), "failed", engine=self.engine(), retries=2)
                self.assertEqual(calls, ["fake"] * tried)
                self.assertTrue(engine.get(run_id)["nodes"]["a"]["error_help"])

    def test_such_a_failure_moves_to_the_fallback_at_once(self):
        _, _, calls = self.run_step(self.failing(1, "Prompt_is_too_long"), retries=2, fallback_provider="chatgpt")
        self.assertEqual(calls, ["fake", "chatgpt"])

    def test_a_timeout_moves_to_the_fallback(self):
        flag = (self.tmp / "slept").as_posix()
        engine, run_id, calls = self.run_step(f"SLEEPONCE=30:{flag}", retries=0, timeout=4, fallback_provider="chatgpt")
        self.assertEqual((engine.get(run_id)["providers"]["a"], calls[-1]), ("chatgpt", "chatgpt"))

    def test_an_auto_step_moves_to_the_next_model_of_the_order(self):
        engine = self.engine()
        with mock.patch.object(providers, "candidates", lambda *a, **k: ["claude", "chatgpt"]):
            _, _, calls = self.run_step(self.failing(1), engine=engine, provider="auto", retries=0)
        self.assertEqual(calls, ["claude", "chatgpt"])

    def test_a_step_that_asked_no_model_stays_with_its_model(self):
        engine = self.engine()
        with mock.patch("mehteran.nodes.ask_model", side_effect=ValueError("broken before the call")):
            _, run_id, calls = self.run_step("x", "failed", engine=engine, retries=0, fallback_provider="chatgpt")
        self.assertEqual((calls, engine.get(run_id)["providers"]["a"]), ([], "fake"))


if __name__ == "__main__":
    unittest.main()
