"""One place decides which model a work may use (docs/decisions/0003): policy.py by the card of the model, resolver.py for `auto`. A run and a chat
ask it when they start and again right before each call, and a task or a second model gets no more than the work that it belongs to."""

import json
import re
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, adapter_cfg, ai, fake_cfg, ready_tools, workflow  # noqa: E402

from mehteran import agents, drafting, nodes, providers, resolver, team  # noqa: E402
from mehteran.chat import LEAD_TIME, Chats  # noqa: E402
from mehteran.engine import Engine, RunError  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WAIT = "  - {id: ok, type: approval, config: {show: \"The text\"}}\n"


class ChoiceCase(HomeCase):
    def setUp(self):
        super().setUp()
        cfg = adapter_cfg()
        cfg["providers"]["fake"] = fake_cfg()["providers"]["fake"]
        cfg["providers"]["openai-local"] = {**providers.spec("openai-local", {"order": [], "providers": {}}), "url": "http://127.0.0.1:9", "model": "small"}
        self.cfg, self.states = cfg, ready_tools()
        self.states["openai-local"]["models"] = ["small"]
        self.eng = Engine(self.home, cfg, retry_delay=0, quota_delay=0.2)
        self.eng.awake = False
        self.eng.tool_states = lambda: self.states

    def paid(self, name):
        self.states = {**self.states, name: {**self.states[name], "billing": "api_key", "key_source": "a login with a key"}}

    def allow(self, on=True):
        providers.write_settings(self.home, {**providers.read_settings(self.home), "unattended_subscriptions": on})

    def order(self, *names):
        providers.write_settings(self.home, {**providers.read_settings(self.home), "order": [*names]})

    def waiting(self, step, **more):
        """A run whose model step comes after an approval, so that the world can change in between."""
        run_id = self.eng.start(workflow(WAIT + step, [("ok", "a")], inputs="  - {id: x, type: text}\n"), {"x": "The text"}, **more)
        self.eng.wait(run_id, 30)
        self.assertEqual(self.eng.get(run_id)["nodes"]["ok"]["status"], "waiting_approval")
        return run_id

    def goes_on(self, run_id):
        self.eng.decide(run_id, "ok", True)
        return self.eng.wait(run_id, 30), str(self.eng.get(run_id)["nodes"]["a"]["error"])


STEP = "Do this TASK:a {{inputs.x}}"


class CardTests(ChoiceCase):
    def card(self, name, **more):
        spec = self.cfg["providers"].get(name.partition("/")[0]) or {}
        return agents.card(name, spec, self.eng.is_local(name), **more)

    def test_a_tool_is_an_agent_and_a_model_on_this_computer_is_a_model(self):
        self.assertEqual([(card.kind, card.runs, card.cost, card.trust) for card in (self.card("claude/opus"), self.card("openai-local/small"), self.card("fake"))],
                         [("agent", "cloud", "subscription", "builtin"), ("model", "local", "free", "builtin"), ("agent", "cloud", "unknown", "builtin")])
        self.assertEqual(self.card("claude", billing="api_key").cost, "paid")

    def test_a_model_without_tools_gets_no_folder(self):
        request = self.eng.request(access="read", named=["openai-local"])
        self.assertIsNone(self.eng.refusal(request, "openai-local"))
        with mock.patch.object(agents, "calls_tools", return_value=False):
            self.assertEqual(self.eng.refusal(request, "openai-local").key, "chat_model_no_tools")
            self.assertIsNone(self.eng.refusal(self.eng.request(), "openai-local"))

    def test_the_resolver_keeps_the_order_and_says_why(self):
        found, why = resolver.models(["a", "b", "c", "d"], lambda name: "no" if name == "b" else None, {"a"})
        self.assertEqual((found, why), (["c", "d", "a"], {"b": "no"}))

    def test_a_paid_tool_is_used_only_when_the_user_names_it(self):
        self.paid("claude")
        self.assertEqual(self.eng.refusal(self.eng.request(), "claude").key, "card_paid_refused")
        self.assertIsNone(self.eng.refusal(self.eng.request(named=["claude/opus"]), "claude/opus"))
        self.assertEqual(self.eng.choose(self.eng.request(), "auto")[0][0], "codex")
        self.assertNotIn("claude", [item["name"] for item in team.roster(self.eng, self.eng.request())])

    def test_an_old_name_counts_as_the_name_of_the_tool(self):
        self.paid("codex")
        self.assertIsNone(self.eng.refusal(self.eng.request(named=["chatgpt/gpt-5"]), "codex/gpt-5"))
        self.assertEqual(Chats(self.eng)._model("chatgpt", False, False), "codex")

    def test_a_tool_is_asked_once_for_calls_at_the_same_time(self):
        asked = []

        def login():
            asked.append(1)
            time.sleep(0.2)
            return {"signed_in": True}
        self.addCleanup(providers.forget_status)
        providers.forget_status()
        with mock.patch.object(providers.ADAPTERS["claude"], "login", login), mock.patch.object(providers.shutil, "which", return_value="claude"), \
                ThreadPoolExecutor(4) as pool:
            states = list(pool.map(lambda _: providers.status("claude"), range(4)))
        self.assertEqual((len(asked), [state["signed_in"] for state in states]), (1, [True] * 4))

    def test_the_editor_pays_only_for_a_model_that_the_user_named(self):
        self.paid("codex")
        self.assertEqual(drafting._refusal(self.eng, "auto")("codex").key, "card_paid_refused")
        self.assertIsNone(drafting._refusal(self.eng, " codex ")("codex"))

    def test_the_shared_modules_name_no_product(self):
        for name in ("request", "policy", "cards", "resolver", "artifacts"):
            text = (ROOT / "mehteran" / f"{name}.py").read_text(encoding="utf-8").lower()
            if name == "cards":  # the two sentences that say what a user's file is
                text = text.replace("comfyui", "")
            self.assertEqual(re.findall(r"claude|codex|gemini|antigravity|ollama|openai|elevenlabs|deepseek|comfyui", text), [], name)


class RunTests(ChoiceCase):
    def test_a_tool_that_costs_money_by_now_is_refused_before_the_call(self):
        self.order("codex")
        run_id = self.waiting(ai("a", STEP, "auto"))
        self.paid("codex")
        status, error = self.goes_on(run_id)
        self.assertEqual((status, self.tags()), ("failed", []))
        self.assertIn("paid service", error)

    def test_a_tool_that_the_workflow_names_may_cost_money(self):
        run_id = self.waiting(ai("a", STEP, "codex"))
        self.paid("codex")
        self.assertEqual(self.goes_on(run_id)[0], "succeeded")

    def test_a_name_counts_for_its_own_step(self):
        """Step b names the tool; step a got it from `auto`."""
        self.order("codex")
        steps = ai("a", STEP, "auto") + ai("b", "Do this TASK:b {{inputs.x}}", "codex")
        run_id = self.eng.start(workflow(WAIT + steps, [("ok", "a"), ("ok", "b")], inputs="  - {id: x, type: text}\n"), {"x": "The text"})
        self.eng.wait(run_id, 30)
        self.assertEqual(self.eng.store.run(run_id)["provider_cfg"]["named"], {"b": "codex"})
        self.paid("codex")
        status, error = self.goes_on(run_id)
        self.assertEqual((status, self.eng.get(run_id)["nodes"]["b"]["status"]), ("failed", "succeeded"))
        self.assertIn("paid service", error)

    def test_a_fallback_that_the_workflow_names_may_cost_money(self):
        run_id = self.waiting(ai("a", f"{STEP} FAIL=1:{(self.tmp / 'f').as_posix()}", "fake", fallback_provider="codex", retries=0))
        self.paid("codex")
        self.assertEqual(self.goes_on(run_id)[0], "succeeded")

    def test_the_users_answer_about_subscriptions_counts_at_the_call(self):
        self.allow()
        run_id = self.waiting(ai("a", STEP, "codex"), unattended=True)
        self.allow(False)
        status, error = self.goes_on(run_id)
        self.assertEqual((status, self.tags()), ("failed", []))
        self.assertIn("Codex", error)

    def test_a_second_model_has_the_limits_of_the_run(self):
        """The fallback of a scheduled run may not use an account that the run may not use."""
        self.allow()
        run_id = self.waiting(ai("a", f"{STEP} FAIL=1:{(self.tmp / 'f').as_posix()}", "fake", fallback_provider="codex", retries=0), unattended=True)
        self.allow(False)
        asked = []
        real = nodes.call_worker

        def call(job, *rest, **more):
            asked.append(rest[2].provider)
            return real(job, *rest, **more)
        with mock.patch.object(nodes, "call_worker", call):
            status, error = self.goes_on(run_id)
        self.assertEqual((status, asked), ("failed", ["fake"]))
        self.assertIn("Codex", error)

    def test_a_model_that_the_user_gives_by_hand_works_in_a_scheduled_run(self):
        run_id = self.eng.start(workflow(ai("a", "Do this TASK:a", "fake"), []), unattended=True, launch=False)
        self.eng.store.update_node(run_id, "a", status="failed")
        self.eng.store.update_run(run_id, status="failed")
        self.eng.switch(run_id, "a", "codex")
        self.assertEqual(self.eng.wait(run_id, 30), "succeeded")

    def test_a_run_from_before_goes_on(self):
        """Its record says nothing about the names, or it has one list for all steps (version 0.4.0)."""
        for old in ({}, {"named": ["codex"]}):
            with self.subTest(old):
                self.states = ready_tools()
                run_id = self.waiting(ai("a", STEP, "codex"))
                cfg = self.eng.store.run(run_id)["provider_cfg"]
                self.assertEqual(cfg.pop("named"), {"a": "codex"})
                self.eng.store.update_run(run_id, provider_cfg=json.dumps({**cfg, **old}))
                self.paid("codex")
                self.assertEqual(self.goes_on(run_id)[0], "succeeded")


class ChatTests(ChoiceCase):
    def setUp(self):
        super().setUp()
        self.chats = Chats(self.eng)
        self.given = []

    def say(self, conv, model, answer=lambda ctx: "Hello", **more):
        """answer(ctx) stands for the worker: what comes before it is real."""
        def call(job, reply, error, ctx, quota=None):
            self.given.append(ctx.provider)
            return answer(ctx)
        with mock.patch.object(nodes, "call_worker", call):
            self.chats.send(conv, "Hello", model, **more)
            self.wait_for(lambda: not self.chats.busy(conv), 30)
        return self.chats.messages(conv)[-1]

    def test_a_server_that_sends_on_by_now_gets_nothing_of_a_local_only_chat(self):
        conv = self.chats.create(privacy="local")["id"]
        self.assertEqual(self.say(conv, "openai-local")["text"], "Hello")
        begin = self.chats._begin

        def marked(*args, **more):  # the turn was accepted, and then the user marks the server
            self.cfg["providers"]["openai-local"] = {**self.cfg["providers"]["openai-local"], "forwards": True, "local": False}
            return begin(*args, **more)
        with mock.patch.object(self.chats, "_begin", marked):
            reply = self.say(conv, "openai-local")
        self.assertEqual((reply["status"], self.given), ("failed", ["openai-local"]))
        self.assertIn("only models on this computer", str(reply["error"]))

    def test_a_task_gets_no_right_that_the_turn_does_not_have(self):
        folder = self.tmp / "work"
        folder.mkdir()
        conv = self.chats._load(self.chats._dir(self.chats.create(access="read", folder=str(folder))["id"]))
        turn = self.chats._request(conv, "claude", False)
        self.assertEqual((turn.allow_paid, turn.access, turn.timeout), ({"claude"}, "read", 60 * LEAD_TIME))
        task = self.chats._given(turn, "claude", "claude/opus", "chat")
        self.assertEqual((task.allow_paid, task.access, task.actor_id, task.origin, task.privacy), (frozenset(), "chat", "agent:claude", "chat", ""))
        with self.assertRaisesRegex(ValueError, "access"):
            self.chats._given(turn, "claude", "claude/opus", "edit")
        self.paid("claude")  # the user named it for the answer, not for a task
        self.assertIsNone(self.eng.refusal(turn, "claude"))
        with self.assertRaisesRegex(RunError, "paid service"):
            self.chats._given(turn, "claude", "claude/opus")

    def test_a_team_task_is_checked_again_before_its_call(self):
        plan = [{"id": "t1", "title": "One", "model": "codex", "instruction": "x", "needs": []}, {"id": "t2", "title": "Two", "model": "fake", "instruction": "x", "needs": ["t1"]}]
        conv = self.chats.create()["id"]
        with mock.patch.object(team, "read_plan", return_value={"note": "Two parts", "tasks": plan}):
            self.say(conv, "claude", team_mode=True)

        def answer(ctx):
            self.paid("claude")  # the lead was named, so it still answers
            return "Done"

        def call(job, reply, error, ctx, quota=None):
            self.given.append(ctx.provider)
            return answer(ctx)
        self.given.clear()
        self.paid("codex")
        with self.assertRaisesRegex(RunError, "paid service"):
            self.chats.team_start(conv)
        self.states = ready_tools()
        with mock.patch.object(nodes, "call_worker", call):
            self.chats.team_start(conv)
            self.wait_for(lambda: not self.chats.busy(conv), 30)
        self.assertEqual((self.given, self.chats.messages(conv)[-1]["text"]), (["codex", "fake", "claude"], "Done"))

    def test_auto_in_a_folder_takes_a_model_that_can_work_there(self):
        self.order("codex", "claude")
        with mock.patch.object(agents, "access", lambda spec: ("chat", "read") if spec.get("adapter") == "claude" else ("chat",)):
            self.assertEqual(self.chats._model("auto", False, False, "read"), "claude")
            self.assertEqual(self.chats._model("auto", False, False), "codex")
            with self.assertRaisesRegex(RunError, "only plain chat"):
                self.chats._model("auto", False, False, "edit")

    def test_the_tasks_of_a_turn_name_only_models_that_a_task_may_use(self):
        self.paid("codex")
        conv = self.chats._load(self.chats._dir(self.chats.create()["id"]))
        with mock.patch.object(self.chats, "leads", return_value=True):
            names = {providers.split(item["name"])[0] for item in self.chats._ask_check(conv, "claude", False)}
        self.assertIn("fake", names)
        self.assertNotIn("codex", names)


if __name__ == "__main__":
    unittest.main()
