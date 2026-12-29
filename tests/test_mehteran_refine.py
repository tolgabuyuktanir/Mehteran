"""The "Check and correct" step (ai.refine): one model writes, a second one checks, the first one corrects."""

import json
import sys
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, fake_cfg, workflow  # noqa: E402

from mehteran import estimate, providers, schema  # noqa: E402
from mehteran.engine import RunError  # noqa: E402

PASSED = '{"passed": true, "issues": []}'


def found(*issues: str) -> str:
    return json.dumps({"passed": False, "issues": list(issues)})


class RefineCase(HomeCase):
    def setUp(self):
        super().setUp()
        self.reviews = self.tmp / "reviews"

    def flow(self, after: str = "", links=(), step: str = "", **config) -> str:
        config = {"provider": "fake", "review_provider": "claude",
                  "prompt": f"TASK:text Summarise {{{{inputs.notes}}}} ANSWER=First ONFIX=Corrected REVIEW={self.reviews.as_posix()}",
                  **config}
        return workflow(f"  - {{id: r, type: ai.refine{step}, config: {json.dumps(config)}}}\n" + after, list(links),
                        inputs="  - {id: notes, type: text, default: the notes}\n")

    def run_flow(self, text: str, *reviews: str, engine=None, expect: str = "succeeded", **start):
        self.reviews.write_text("\n".join(reviews), encoding="utf-8")
        engine = engine or self.engine()
        run_id = engine.start(text, **start)
        self.assertEqual(engine.wait(run_id, 60), expect, engine.get(run_id)["nodes"])
        return engine, run_id

    def output(self, engine, run_id, port="text", node="r"):
        rel = engine.get(run_id)["nodes"][node]["outputs"].get(port)
        return (engine.run_dir(run_id) / rel).read_text(encoding="utf-8").strip() if rel else None

    def keys(self, engine, run_id):
        return [e["key"] for e in engine.store.events(run_id) if e["kind"] == "progress"]

    def models(self, engine, run_id):
        with closing(engine.store._connect()) as db:
            return [f"{r[0]}/{r[1]}".rstrip("/") for r in
                    db.execute("SELECT provider, model FROM calls WHERE run_id=? ORDER BY started", (run_id,))]


class RefineTests(RefineCase):
    def test_a_text_that_passes_is_checked_once(self):
        engine, run_id = self.run_flow(self.flow(criteria="At most 200 words."), PASSED)
        self.assertEqual(self.tags(), ["text", "review"])
        self.assertEqual((self.output(engine, run_id), self.output(engine, run_id, "issues")), ("First", None))
        self.assertEqual(self.keys(engine, run_id), ["refine_checking", "refine_passed"])
        self.assertIn("At most 200 words.", self.prompt_of("text"))  # the model that writes knows them too
        check = self.prompt_of("review")
        for part in ("the notes", "At most 200 words.", '<data source="text to check">\nFirst'):
            self.assertIn(part, check)

    def test_what_the_check_finds_is_corrected_and_checked_again(self):
        engine, run_id = self.run_flow(self.flow(), found("The date is wrong."), PASSED)
        self.assertEqual(self.tags(), ["text", "review", "text", "review"])
        self.assertEqual((self.output(engine, run_id), self.output(engine, run_id, "issues")), ("Corrected", None))
        correction = self.prompt_of("text", 1)
        self.assertIn('<data source="text">\nFirst', correction)
        self.assertIn("- The date is wrong.", correction)
        self.assertIn('<data source="text to check">\nCorrected', self.prompt_of("review", 1))

    def test_it_stops_at_the_limit_and_gives_the_problems_that_are_left(self):
        engine, run_id = self.run_flow(self.flow(), found("a"), found("b"), found("c", "two\nlines"), PASSED)
        self.assertEqual(self.tags(), ["text", "review"] * 3)  # six calls, no correction that nobody checks
        self.assertEqual(self.output(engine, run_id, "issues"), "- c\n- two lines")
        self.assertEqual(self.keys(engine, run_id)[-1], "refine_unresolved")
        self.log.unlink()
        engine, run_id = self.run_flow(self.flow(max_checks=2), found("a"), found("b"), PASSED)
        self.assertEqual(self.tags(), ["text", "review"] * 2)

    def test_a_next_step_can_use_both_outputs(self):
        after = ("  - {id: gate, type: condition, config: {operator: empty, value: \"{{nodes.r.issues}}\", pass: \"{{nodes.r.text}}\"}}\n"
                 "  - {id: ok, type: text.merge, config: {}}\n  - {id: bad, type: text.merge, config: {}}\n")
        links = [("r", "gate"), ("gate.true", "ok"), ("gate.false", "bad")]
        for reviews, taken, skipped in (((PASSED,), "ok", "bad"), ((found("a"),) * 3, "bad", "ok")):
            engine, run_id = self.run_flow(self.flow(after, links), *reviews)
            self.assertEqual(engine.get(run_id)["nodes"][skipped]["status"], "skipped")
            self.assertIn(self.output(engine, run_id, node=taken), ("First", "Corrected"))

    def test_an_answer_without_a_verdict_never_counts_as_passed(self):
        engine, run_id = self.run_flow(self.flow(), "Looks good!", PASSED)
        self.assertEqual(self.tags(), ["text", "review", "review"])
        self.assertIn("previous answer was rejected", self.prompt_of("review", 1))
        # twice: the attempt fails; "passed: false" without a problem is no verdict either
        engine, run_id = self.run_flow(self.flow(step=", retries: 0"), "Looks good!", found(), expect="failed")
        self.assertIn("The check with claude failed", engine.get(run_id)["nodes"]["r"]["error"])
        self.assertIsNone(self.output(engine, run_id))

    def test_a_retry_goes_on_from_the_last_finished_call(self):
        engine, run_id = self.run_flow(self.flow(), found("a"), "FAIL", PASSED)
        self.assertEqual(self.tags(), ["text", "review", "text", "review"])  # the failed call is not in the log
        self.assertEqual(engine.get(run_id)["nodes"]["r"]["attempts"], 2)
        self.assertEqual(self.output(engine, run_id), "Corrected")

    def test_an_empty_source_asks_no_model(self):
        read = "  - {id: read, type: text.merge, config: {template: \" \"}}\n"
        self.run_flow(self.flow(read, [("read", "r")], prompt="TASK:text Summarise.", step=", retries: 0"), expect="failed")
        self.assertEqual(self.tags(), [])


class RefineModelTests(RefineCase):
    def test_each_model_does_its_own_part(self):
        engine, run_id = self.run_flow(self.flow(), found("a"), PASSED)
        self.assertEqual(self.models(engine, run_id), ["fake", "claude", "fake", "claude"])
        engine, run_id = self.run_flow(self.flow(review_provider=""), PASSED)  # none named: the model that writes
        self.assertEqual(self.models(engine, run_id), ["fake", "fake"])
        engine, run_id = self.run_flow(self.flow(), PASSED, every_step="fake/small")
        self.assertEqual(self.models(engine, run_id), ["fake/small", "fake/small"])

    def test_privacy_local_refuses_a_second_model_outside_this_computer(self):
        cfg = fake_cfg()
        cfg["providers"]["here"] = {**cfg["providers"]["fake"], "local": True}
        engine = self.engine()
        engine._provider_cfg = cfg
        engine.is_local = lambda name: name.startswith("here")
        with self.assertRaises(RunError) as caught:
            engine.start(self.flow(provider="here"), privacy="local")
        self.assertEqual(len(caught.exception.messages), 1)
        self.assertIn("nodes.r.config.review_provider", caught.exception.messages[0])
        self.assertEqual(self.tags(), [])

    def test_a_fact_for_local_models_does_not_reach_the_second_model(self):
        engine = self.engine()
        engine.memory_text = lambda name, cfg, sends=False: "SECRET FACT" if name == "fake" else ""
        self.run_flow(self.flow(), PASSED, engine=engine)
        self.assertIn("SECRET FACT", self.prompt_of("text"))
        self.assertNotIn("SECRET FACT", self.prompt_of("review"))

    def test_a_usage_limit_of_the_check_moves_only_the_model_that_checks(self):
        engine, run_id = self.run_flow(self.flow(step=", fallback_provider: chatgpt"), "QUOTA", PASSED)
        run = engine.get(run_id)
        self.assertEqual((run["providers"]["r"], run["providers"]["r:review"]), ("fake", "chatgpt"))
        self.assertEqual(self.tags(), ["text", "review"])  # the text is not written again
        self.assertEqual([e["node_id"] for e in engine.store.events(run_id) if e["kind"] == "provider_switched"], ["r"])

    def test_a_failed_check_moves_only_the_model_that_checks(self):
        engine, run_id = self.run_flow(self.flow(step=", retries: 0, fallback_provider: chatgpt"), "FAIL", PASSED)
        run = engine.get(run_id)
        self.assertEqual((run["providers"]["r"], run["providers"]["r:review"]), ("fake", "chatgpt"))
        self.assertEqual(self.tags(), ["text", "review"])  # the text is not written again

    def test_an_auto_check_moves_to_the_next_model_of_the_order(self):
        engine = self.engine()
        order = ["claude", "chatgpt"]
        with mock.patch.object(providers, "candidates", lambda *a, **k: list(order)):
            _, run_id = self.run_flow(self.flow(review_provider="auto"), "QUOTA", PASSED, engine=engine)
        run = engine.get(run_id)
        self.assertEqual((run["providers"]["r"], run["providers"]["r:review"]), ("fake", "chatgpt"))

    def test_the_model_that_checks_is_switched_while_it_waits(self):
        engine = self.engine(quota_delay=60)
        self.reviews.write_text(f"QUOTA\n{PASSED}", encoding="utf-8")
        run_id = engine.start(self.flow())
        self.wait_for(lambda: engine.get(run_id)["nodes"]["r"]["status"] == "waiting_quota")
        self.assertEqual(self.keys(engine, run_id)[-1], "refine_checking")  # the run page reads the waiting model from it
        engine.switch(run_id, "r", "fake/large", review=True)
        self.assertEqual(engine.wait(run_id, 60), "succeeded")
        self.assertEqual(engine.get(run_id)["providers"], {"r": "fake", "r:review": "fake/large"})
        self.assertEqual(self.tags(), ["text", "review"])

    def test_only_this_step_has_a_second_model_to_switch(self):
        engine = self.engine()
        run_id = engine.start(workflow("  - {id: a, type: ai.cli, retries: 0, config: {provider: fake, prompt: \"TASK:a FAIL=9:"
                                       + (self.tmp / "f").as_posix() + "\"}}\n", []))
        self.assertEqual(engine.wait(run_id, 60), "failed")
        with self.assertRaises(RunError):
            engine.switch(run_id, "a", "claude", review=True)


class RefineFileTests(RefineCase):
    def problems(self, **config):
        try:
            schema.parse(self.flow(**config))
        except schema.WorkflowError as e:
            return str(e)
        return ""

    def test_the_settings_are_checked(self):
        self.assertEqual(self.problems(review_provider=""), "")
        for config in ({"review_provider": "--x"}, {"review_provider": "{{inputs.notes}}"}, {"max_checks": 4},
                       {"max_checks": 1}, {"criteria": "{{nodes.none.text}}"}):
            self.assertIn("nodes.r.config." + next(iter(config)), self.problems(**config))

    def test_the_estimate_names_both_models(self):
        wf = schema.parse(self.flow())
        est = estimate.estimate(wf, {}, fake_cfg())
        self.assertEqual([(s["role"], s["model"], s["calls"], s["max_calls"]) for s in est["steps"]],
                         [("", "fake", 1, 9), ("review", "claude", 1, 18)])  # 3 attempts; a check may ask twice
        self.assertEqual((est["calls"], est["max_calls"]), (2, 27))
        same = estimate.estimate(schema.parse(self.flow(review_provider="", step=", retries: 0")), {}, fake_cfg())
        self.assertEqual([(m["model"], m["calls"], m["max_calls"]) for m in same["models"]], [("fake", 2, 9)])


if __name__ == "__main__":
    unittest.main()
