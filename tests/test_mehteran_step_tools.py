"""Connections and skills in the AI steps of a workflow (mehteran/step_tools.py)."""

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import adapter_cfg, ready_tools, workflow  # noqa: E402

from mehteran import connections, drafting, memory, providers, schema, sharing, skills, step_tools, templates  # noqa: E402
from mehteran.engine import Engine, RunError  # noqa: E402
from mehteran.http_errors import HTTPError  # noqa: E402
from mehteran.providers.claude import Claude  # noqa: E402
from mehteran.web import App  # noqa: E402
from tests.test_mehteran_connections import ConnectionCase  # noqa: E402


def flow(more: str, provider: str = "claude", prompt: str = "Look it up. TOOL=mcp__mehteran__notes__notes_read") -> str:
    return workflow(f"  - {{id: ask, type: ai.cli, label: Ask, config: {{provider: {provider}, prompt: '{prompt}'{more}}}}}\n", [])


READS = flow(", connections: [notes]")


class StepCase(ConnectionCase):
    def setUp(self):
        super().setUp()
        self.engine_ = Engine(self.home, adapter_cfg())
        self.engine_.tool_states = ready_tools

    def problems(self, text, **more):
        with self.assertRaises(RunError) as raised:
            self.engine_.start(text, **more)
        return str(raised.exception)

    def allow(self, text=READS):
        step_tools.allow(self.home, schema.parse(text))


class CheckTests(StepCase):
    def test_a_workflow_names_connections_by_their_ids(self):
        self.assertEqual(step_tools.wanted(schema.parse(READS), "connections"), {"notes": ["ask"]})
        for bad in ("notes", "[1]", "['A b']", "[a, a]", "['../x']", f"[{', '.join(f'n{i}' for i in range(11))}]"):
            with self.assertRaises(schema.WorkflowError, msg=bad):
                schema.parse(flow(f", connections: {bad}"))

    def test_a_run_starts_only_with_what_is_there_and_allowed(self):
        self.assertIn('"notes"', self.problems(READS))
        self.notes()
        self.assertIn("Notes", self.problems(READS), "not allowed yet")
        self.allow()
        run = self.engine_.start(READS)
        self.assertEqual(self.engine_.wait(run, 60), "succeeded")
        connections.update(self.home, "notes", {"enabled": False})
        self.assertIn('"Notes"', self.problems(READS))

    def test_a_schedule_is_refused_when_it_is_made(self):
        self.notes()
        with self.assertRaises(RunError) as raised:
            self.engine_.unattended_check(READS, {})
        self.assertIn("Notes", str(raised.exception))
        self.allow()
        providers.write_settings(self.home, {"unattended_subscriptions": True})
        self.engine_.unattended_check(READS, {})

    def test_the_permission_is_for_these_connections_and_not_for_an_imported_file(self):
        self.notes()
        self.allow()
        missing = lambda text=READS: step_tools.missing(self.home, schema.parse(text))  # noqa: E731
        self.assertEqual(missing(), {"connections": [], "skills": [], "allow": []})
        connections.add(self.home, server=json.dumps({"mcpServers": {"Other": {"command": self.command[0], "args": self.command[1:]}}}))
        self.assertEqual(missing(flow(", connections: [notes, other]"))["allow"], ["Notes", "Other"])
        templates.import_text(READS, self.home)
        self.assertEqual(missing()["allow"], ["Notes"])
        self.allow()
        templates.delete("user", "test-flow", self.home)
        self.assertEqual(missing()["allow"], ["Notes"], "a new workflow may get the id")
        self.allow()
        connections.remove(self.home, "notes")
        self.notes()
        self.assertEqual(missing()["allow"], ["Notes"], "another server may get the id")

    def test_a_local_run_and_a_model_without_tools_are_refused(self):
        self.notes()
        self.allow()
        self.assertIn("nodes.ask", self.problems(READS, privacy="local"))
        with mock.patch.object(Claude, "chat_tools", False):
            self.assertIn("claude", self.problems(READS))
        with mock.patch.object(step_tools, "takes_tools", lambda cfg, name: False):
            self.assertIn("nodes.ask", self.problems(flow(", connections: [notes]", "auto")), "`auto` has no model for it")

    def test_a_step_does_not_mix_the_users_data_with_another_service(self):
        self.notes()
        connections.add(self.home, server=json.dumps({"mcpServers": {"Other": {"command": self.command[0], "args": self.command[1:]}}}))
        both = flow(", connections: [notes, other]")
        self.allow(both)
        self.assertIn("nodes.ask: the connections Notes, Other", self.problems(both))
        with mock.patch.object(connections, "apart", return_value=True):
            run = self.engine_.start(both, launch=False)
        self.engine_.launch(run)
        self.assertEqual(self.engine_.wait(run, 60), "failed", "checked again when the step starts")

    def test_a_skill_that_is_missing(self):
        text = flow(", skills: [house-style]")
        self.assertIn("house-style", self.problems(text))
        skills.write_own(self.home, "house-style", "How we write.", "Write in short lines.", True)
        run = self.engine_.start(text)
        self.assertEqual(self.engine_.wait(run, 60), "succeeded")
        prompt = next(self.engine_.run_dir(run).rglob("prompt.txt")).read_text(encoding="utf-8")
        self.assertLess(prompt.index("Write in short lines."), prompt.index("Look it up."))


class RunTests(StepCase):
    def test_the_model_gets_the_tools_that_read_and_the_log_names_them(self):
        self.notes(writes=True)
        self.allow()
        seen, forgotten, given = {}, [], []
        real = connections.serve

        def serve(home, folder, found, reading, **more):
            seen.update(ids=[c["id"] for c in found], reading=reading)
            return real(home, folder, found, reading, **more)
        with mock.patch.object(self.engine_, "memory_text", lambda name, cfg, sends=False: given.append(sends) or ""), \
                mock.patch.object(connections, "serve", serve), mock.patch.object(Claude, "forget", lambda self, session: forgotten.append(session)):
            run = self.engine_.start(READS)
            state = self.engine_.wait(run, 60)
        self.assertEqual((state, seen), ("succeeded", {"ids": ["notes"], "reading": True}))
        self.assertIn("Used: Notes: notes_read", [e["message"] for e in self.engine_.store.events(run)])
        self.assertEqual(given, [True], "its memory is that of a model outside this computer")
        self.assertEqual(len(forgotten), 1, "the tool keeps no conversation of a step")
        calls = connections.Calls.of(str(next(self.engine_.run_dir(run).rglob("tools.json"))))
        self.addCleanup(calls.close)
        self.assertEqual(list(calls.tools), ["notes__notes_read"], "nothing that writes, although the user allows it in a chat")

    def test_an_answer_in_json_is_checked_as_before(self):
        self.notes()
        text = flow(", connections: [notes], output: json", prompt="ANSWER=nothing ONRETRY=[1]")
        self.allow(text)
        run = self.engine_.start(text)
        self.assertEqual(self.engine_.wait(run, 60), "succeeded")
        self.assertIn("1", next(self.engine_.run_dir(run).rglob("*-json.answer.txt")).read_text(encoding="utf-8"))

    def test_a_connection_that_went_away_fails_the_step(self):
        self.notes()
        self.allow()
        run = self.engine_.start(READS, launch=False)
        connections.remove(self.home, "notes")
        self.engine_.launch(run)
        self.assertEqual(self.engine_.wait(run, 60), "failed")

    def test_a_permission_that_is_gone_stops_a_run_that_goes_on_later(self):
        self.notes()
        self.allow()
        run = self.engine_.start(READS, launch=False)
        step_tools.forget(self.home, "test-flow")
        with mock.patch.object(connections, "serve", side_effect=AssertionError("served")):
            self.engine_.launch(run)
            self.assertEqual(self.engine_.wait(run, 60), "failed")
        self.assertIn("allow this first", str(self.engine_.get(run)["nodes"]["ask"]["error"]))

    def test_a_fact_that_stays_on_this_computer_is_not_given_to_a_step_with_connections(self):
        memory.add(self.home, "The code word is drum", local=True)
        memory.add(self.home, "I live by the sea")
        cfg = {"providers": {"ollama": {"api": "ollama", "options": {"num_ctx": 9000}}}}
        with mock.patch.object(self.engine_, "is_local", lambda name: True), \
                mock.patch("mehteran.engine.adapters.destination", lambda *a: {"local": True}):
            self.assertIn("drum", self.engine_.memory_text("ollama/small", cfg))
            sent = self.engine_.memory_text("ollama/small", cfg, True)
        self.assertIn("sea", sent)
        self.assertNotIn("drum", sent)

    def test_a_local_model_gets_the_messages_and_its_context(self):
        self.notes()
        self.allow()
        wf = schema.parse(READS)
        (self.home / "executions" / "r").mkdir(parents=True)
        (self.home / "executions" / "r" / "workflow.yaml").write_text(READS, encoding="utf-8")
        cfg = {"providers": {"ollama": {"api": "ollama", "options": {"num_ctx": 9000}}}}
        ctx = mock.Mock(config=wf.nodes["ask"]["config"], provider="ollama/small", provider_cfg=cfg, run_dir=self.home / "executions" / "r",
                        node_dir=self.home / "executions" / "r" / "ask")
        with mock.patch("mehteran.ollama.can_use_tools", return_value=True):
            chat = step_tools.chat(ctx, "The prompt", "attempt-1")
        self.assertEqual((chat["context"], chat["messages"][1], chat["access"]), (9000, {"role": "user", "content": "The prompt"}, "chat"))
        self.assertIn("Notes", chat["messages"][0]["content"])


class RouteTests(StepCase):
    def setUp(self):
        super().setUp()
        self.app = App(self.engine_)
        self.addCleanup(self.app.automation.stop)
        templates.import_text(READS, self.home)
        self.ask = {"template": f"user:{schema.parse(READS).id}", "files": {}}

    def test_the_window_asks_and_the_user_allows(self):
        found = self.app.needs(None, self.ask)
        self.assertEqual([(c["id"], c["steps"], c["state"], c["add"]) for c in found["connections"]], [("notes", ["Ask"], "missing", False)])
        with self.assertRaises(HTTPError):
            self.app.needs_allow(None, {**self.ask, "allow": []})
        self.notes()
        self.assertEqual(self.app.step_tools(None, {})["connections"], [{"id": "notes", "name": "Notes"}])
        self.assertEqual(self.app.needs(None, self.ask)["allow"], ["Notes"])
        with self.assertRaises(HTTPError):
            self.app.needs_allow(None, {**self.ask, "allow": ["Other"]})
        self.app.needs_allow(None, {**self.ask, "allow": ["Notes"]})
        self.assertEqual(self.app.needs(None, self.ask)["allow"], [])

    def test_the_preview_and_the_draft_name_them(self):
        self.assertEqual(sharing.preview(READS, self.home, adapter_cfg())["connections"], ["notes"])
        self.notes()
        self.assertIn("notes (notes_read)", drafting.draft_prompt("x", "en", step_tools.for_draft(self.home)))
        self.assertLessEqual({e["id"] for e in connections.CATALOGUE}, set(step_tools.ABOUT))


del ConnectionCase

if __name__ == "__main__":
    unittest.main()
