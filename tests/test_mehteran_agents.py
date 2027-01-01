"""The agents that the user adds with a card (agents.py, providers/agent_card.py), with an agent that Mehteran does not know (mehteran_fake_agent.py):
the trial and what it allows, a chat and a workflow with it, and what it never gets."""

import json
import os
import re
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_mehteran_comfyui as fake  # noqa: E402
from mehteran_support import ai, fake_config_toml, ready_tools, workflow  # noqa: E402

from mehteran import agents, cards, drafting, i18n, policy, projects, providers, settings, sockets, team  # noqa: E402
from mehteran.chat import Chats  # noqa: E402
from mehteran.engine import Engine, RunError  # noqa: E402
from mehteran.providers import acp  # noqa: E402
from mehteran.providers.base import without_secrets  # noqa: E402
from mehteran.request import Request  # noqa: E402
from mehteran.web import App  # noqa: E402

AGENT = str(Path(__file__).resolve().parent / "mehteran_fake_agent.py")


class AgentCase(fake.ComfyCase):
    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ, {"MEHTERAN_CONFIG": str(fake_config_toml(self.tmp / "config.toml")), "OPENAI_API_KEY": "not-a-real-key"})
        env.start()
        self.addCleanup(env.stop)
        self.how = self.tmp / "how.json"
        self.behave()

    def behave(self, **how):
        self.how.write_text(json.dumps(how), encoding="utf-8")

    def card(self, card_id="helper", **changes):
        """Only a file, put there by hand: no code."""
        folder = self.home / "configurations" / "cards"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{card_id}.json").write_text(json.dumps({"name": "My helper", "kind": "agent", "socket": "acp", "connect": {
            "command": [sys.executable, AGENT, str(self.how)]}, **changes}), encoding="utf-8")

    def verify(self, card_id="helper", abort=None, **more):
        return sockets.verify(card_id, self.home, abort or threading.Event(), allow_paid=True, **more)

    def tried(self, **how):
        self.card()
        self.behave(**how)
        return self.verify()

    def engine(self, **kwargs):
        engine = Engine(self.home, None, retry_delay=0, **kwargs)
        engine.awake = False
        engine.tool_states = ready_tools
        return engine

    def sent(self, method=""):
        lines = [json.loads(line) for line in Path(f"{self.how}.log").read_text(encoding="utf-8").splitlines()]
        return [line for line in lines if not method or line.get("method") == method]

    def forget(self):
        Path(f"{self.how}.log").unlink(missing_ok=True)

    def reason(self, work, key):
        with self.assertRaises((RunError, RuntimeError, ValueError)) as caught:
            work()
        text = re.escape(i18n.MESSAGES[key]["en"])
        self.assertRegex(str(caught.exception), re.sub(r"\\\{\w+\\\}", ".*", text))


class CardTests(AgentCase):
    def test_what_a_file_may_say(self):
        for changes, key in (({"runs": "local"}, "card_unknown_field"), ({"trust": "verified"}, "card_unknown_field"), ({"provides": "image.generate"}, "card_unknown_field"),
                             ({"socket": "comfyui"}, "card_bad_value"), ({"connect": {"command": "opencode acp"}}, "agent_bad_command"), ({"connect": {"command": []}}, "agent_bad_command"),
                             ({"connect": {"command": ["a", "b\n"]}}, "agent_bad_command"), ({"connect": {"command": ["a"], "env": {}}}, "agent_bad_command"),
                             ({"connect": {"command": ["a", "--key", "sk-" + "x" * 30]}}, "agent_command_secret")):
            data = {"name": "A", "kind": "agent", "socket": "acp", "connect": {"command": ["a"]}, **changes}
            self.reason(lambda data=data: cards.add(self.home, "one", data), key)
        for taken in ("claude", "chatgpt", "auto"):
            self.reason(lambda taken=taken: cards.add(self.home, taken, {"name": "A", "kind": "agent", "socket": "acp", "connect": {"command": ["a"]}}), "card_id_taken")

    def test_an_agent_is_no_capability_and_a_model_is_no_agent(self):
        self.card()
        self.files("mine")
        self.assertNotIn("helper", [card.id for card in cards.capabilities(self.home)])
        self.assertEqual([*agents.specs(self.home)], ["helper"])

    def test_the_policy_knows_the_levels(self):
        card = cards.Card("a", "agent", "A", "acp", trust="verified", access=("chat", "read"))
        ask = {"allow_paid": {"a"}}
        self.assertIsNone(policy.check(Request(access="read", **ask), card))
        self.assertEqual(policy.check(Request(access="edit", **ask), card).key, "chat_access_unsupported")
        self.assertEqual(policy.check(Request(), card).key, "card_cost_unknown")  # nobody named it
        self.assertEqual(policy.check(Request(privacy="local", **ask), card).key, "chat_privacy_refused")


class TrialTests(AgentCase):
    def test_an_agent_that_asks_gets_the_folder_and_commands(self):
        entry = self.tried(modes=["careful", "yolo"], resume=True, version="2.1")
        self.assertEqual((entry["trust"], entry["version"], entry["access"], entry["commands"]), ("verified", "2.1", ["chat", "read", "edit"], True))
        spec = agents.specs(self.home)["helper"]
        self.assertEqual((spec["mode"], spec["resume"]), ("careful", True))
        self.assertEqual(len(self.sent("session/prompt")), 3)
        self.assertEqual({line["result"]["outcome"]["optionId"] for line in self.sent() if "result" in line}, {"no"})
        self.assertNotIn("OPENAI_API_KEY", json.loads(Path(f"{self.how}.env").read_text(encoding="utf-8")))

    def test_the_program_gets_no_secret_of_the_environment(self):
        names = ("GITHUB_TOKEN", "MY_API_KEY", "DB_PASSWORD", "AWS_SECRET_ACCESS_KEY", "GOOGLE_APPLICATION_CREDENTIALS", "MYSQL_PWD", "DB_PASS",
                 "GITHUB_PAT", "REGISTRY_AUTH", "GPG_PASSPHRASE")
        address = {"DATABASE_URL": "postgres://me:not-a-real-one@localhost/db"}
        with mock.patch.dict(os.environ, {name: "not-a-real-one" for name in names} | address | {"MEHTERAN_PLAIN": "1"}):
            self.tried()
            env = json.loads(Path(f"{self.how}.env").read_text(encoding="utf-8"))
        self.assertEqual(([name for name in (*names, *address) if name in env], env.get("MEHTERAN_PLAIN")), ([], "1"))
        kept = {"PATH": "/bin", "PWD": "/a", "OLDPWD": "/b", "SSH_AUTH_SOCK": "/tmp/s", "HTTPS_PROXY": "http://proxy:8080", "AUTHOR": "x"}
        self.assertEqual(without_secrets(kept), kept)

    def test_a_flood_or_a_deaf_agent_ends_in_time(self):
        self.card()
        for how, limit in (("updates", {}), ("line", {"LINE_CHARS": 1_000_000}), ("updates", {"CARD_CHARS": 1_000_000}), ("deaf", {})):
            self.behave(floods=how)
            begun = time.monotonic()
            with self.subTest(how, **limit), mock.patch.multiple(acp, START_SECONDS=60 if limit else 2, **limit):
                with self.assertRaises(RuntimeError) as caught:
                    acp.probe([sys.executable, AGENT, str(self.how)], dict(os.environ), self.tmp, "My helper", threading.Event(), lambda text: None, 4)
                self.assertIn("more than Mehteran takes" if limit else "did not answer", str(caught.exception))
                self.assertLess(time.monotonic() - begun, 15)

    @unittest.skipIf(os.name == "nt", "Windows keeps no group of a program that ended")
    def test_a_program_that_the_agent_leaves_behind_ends_with_the_trial(self):
        pid = self.tmp / "left"
        self.assertEqual(self.tried(leaves=str(pid))["trust"], "verified")
        self.wait_for(lambda: not self.alive(int(pid.read_text())), 10)

    def alive(self, pid):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        return True

    def test_a_question_that_hides_a_part_of_the_command_gives_no_commands(self):
        for more, commands in (({"args": ["x"]}, False), ({"cmd": "other"}, False), ({"timeout": 5, "description": "Makes a folder", "background": False}, True)):
            self.assertEqual(self.tried(input=more)["commands"], commands, more)

    def test_what_was_not_seen_does_not_count(self):
        for how, commands in (({"file": "writes"}, False), ({"file": "talks"}, False), ({"file": "ignores"}, False), ({"file": "odd"}, False), ({"command": "runs"}, False)):
            entry = self.tried(**how)
            self.assertEqual((entry["trust"], entry["access"], entry["commands"]), ("verified", ["chat"], commands), how)
        entry = self.tried(command="talks")  # it has no commands, or did not try one
        self.assertEqual((entry["access"], entry["commands"]), (["chat", "read", "edit"], False))

    def test_an_agent_that_does_not_work_says_why_and_stays_untried(self):
        self.card()
        for how, key in (({"sign_in": True}, "agent_sign_in"), ({"protocol": 2}, "agent_protocol"), ({"silent": True}, "agent_no_answer")):
            self.behave(**how)
            with self.subTest(key), self.assertRaises(RuntimeError) as caught:
                self.verify()
            self.assertIn({"agent_sign_in": "asks you to sign in", "agent_protocol": "does not speak", "agent_no_answer": "did not answer"}[key], str(caught.exception))
        self.card(connect={"command": ["no-such-program-here", "acp"]})
        self.reason(self.verify, "command_not_found")
        self.assertEqual(cards.find("helper", self.home).trust, "unverified")

    def test_the_trial_needs_a_yes_and_a_stop_ends_the_program(self):
        self.card()
        self.reason(lambda: sockets.verify("helper", self.home, threading.Event()), "card_cost_unknown")
        self.assertFalse(Path(f"{self.how}.log").exists())  # nothing was started
        self.behave(slow=30)
        abort, started = threading.Event(), time.monotonic()
        threading.Timer(1.0, abort.set).start()
        with self.assertRaises(InterruptedError):
            self.verify(abort=abort)
        self.assertLess(time.monotonic() - started, 15)
        self.assertEqual(cards.find("helper", self.home).trust, "unverified")

    @unittest.skipIf(os.name == "nt", "a shell script")
    def test_a_stop_also_ends_what_a_launcher_started(self):
        pid = self.tmp / "pid"
        self.card(connect={"command": ["/bin/sh", "-c", f"sleep 20 & echo $! > '{pid}'; wait"]})
        abort, begun = threading.Event(), time.monotonic()
        threading.Thread(target=lambda: (self.wait_for(lambda: pid.exists() and pid.read_text().strip(), 20), abort.set()), daemon=True).start()
        with self.assertRaises(InterruptedError):
            self.verify(abort=abort)

        def gone():
            try:
                os.kill(int(pid.read_text()), 0)
            except ProcessLookupError:
                return True
            return False
        self.wait_for(gone, 10)
        self.assertLess(time.monotonic() - begun, 15)  # not when the program ended by itself

    def test_only_the_command_that_the_user_agreed_to_is_started(self):
        self.card()
        self.reason(lambda: self.verify(command=["another", "one"]), "agent_command_changed")
        self.assertFalse(Path(f"{self.how}.log").exists())

    def test_a_change_of_the_command_counts_as_not_tried(self):
        self.tried()
        self.card(connect={"command": [sys.executable, AGENT, str(self.how), "more"]})
        card = cards.find("helper", self.home)
        self.assertEqual((card.trust, card.access, card.version), ("unverified", ("chat",), ""))


class UseTests(AgentCase):
    def setUp(self):
        super().setUp()
        self.eng = self.engine()
        self.chats = Chats(self.eng)
        self.folder = self.tmp / "project"
        self.folder.mkdir()

    def say(self, text, conv=None, **fields):
        conv = conv or self.chats.create(**fields)["id"]
        self.chats.send(conv, text, "helper")
        self.wait_for(lambda: not self.chats.busy(conv), 30)
        return conv, self.chats.messages(conv)[-1]

    def run_flow(self, nodes, connections=(), **more):
        run_id = self.eng.start(workflow(nodes, [*connections]), **more)
        self.wait_for(lambda: self.eng.get(run_id)["status"] in ("succeeded", "failed"), 40)
        return self.eng.get(run_id)

    def test_a_new_agent_answers_in_a_chat_only_after_its_trial(self):
        self.card()
        self.reason(lambda: self.say("Hello"), "agent_try_first")
        self.assertFalse(Path(f"{self.how}.log").exists())
        self.assertNotIn("helper", [item["name"] for item in settings.provider_choices(self.eng.provider_cfg)])
        self.verify()
        self.assertIn("helper", [item["name"] for item in settings.provider_choices(self.eng.provider_cfg)])
        self.forget()
        _, reply = self.say("Hello there")
        self.assertEqual((reply["status"], reply["text"]), ("ok", "Agent: Hello there"))
        self.assertEqual(self.sent("session/set_mode"), [])  # it has no modes, and that is no error

    def test_the_mode_of_the_trial_is_set_and_the_session_goes_on(self):
        self.tried(modes=["careful", "yolo"], resume=True)
        self.forget()
        conv, _ = self.say("One")
        _, reply = self.say("Two", conv)
        self.assertEqual(reply["text"], "Agent: Two")
        self.assertEqual([line["params"]["modeId"] for line in self.sent("session/set_mode")], ["careful", "careful"])
        self.assertEqual((len(self.sent("session/new")), len(self.sent("session/resume"))), (1, 1))

    def test_without_resume_the_agent_gets_the_conversation_again(self):
        self.tried()
        conv, _ = self.say("The word is tulip")
        self.forget()
        self.say("What was it?", conv)
        self.assertEqual((len(self.sent("session/new")), self.sent("session/resume")), (1, []))
        self.assertIn("The word is tulip", self.sent("session/prompt")[0]["params"]["prompt"][0]["text"])

    def test_a_folder_only_at_the_levels_of_the_trial(self):
        self.tried(file="writes")
        self.assertEqual(self.chats.access_of("helper"), ("chat",))
        self.reason(lambda: self.say("EDIT a.txt", access="edit", folder=str(self.folder)), "chat_access_unsupported")
        self.verify_again(file="asks")
        _, reply = self.say("EDIT a.txt", access="edit", folder=str(self.folder))
        self.assertEqual(reply["text"], "allowed: True")
        self.assertTrue((self.folder / "a.txt").is_file())
        _, reply = self.say("EDIT b.txt", access="read", folder=str(self.folder))
        self.assertFalse((self.folder / "b.txt").exists())
        outside = self.tmp / "outside.txt"
        self.say(f"EDIT {outside}", access="edit", folder=str(self.folder))
        self.assertFalse(outside.exists())
        self.say("RUN mkdir made", access="edit", folder=str(self.folder))  # the chat allows no commands
        self.assertFalse((self.folder / "made").exists())

    def test_the_program_does_not_start_in_the_users_folder(self):
        """npx and the like take code from the folder that they start in."""
        self.tried()
        self.say("EDIT a.txt", access="edit", folder=str(self.folder))
        self.assertTrue((self.folder / "a.txt").is_file())
        started = json.loads(Path(f"{self.how}.env").read_text(encoding="utf-8"))["started in"]
        self.assertFalse(Path(started).resolve().is_relative_to(self.folder.resolve()))
        self.assertEqual(Path(self.sent("session/new")[-1]["params"]["cwd"]), self.folder.resolve())

    def test_an_agent_that_stops_asking_is_stopped_and_counts_as_not_tried(self):
        for how, text in (({"file": "writes"}, "EDIT a.txt"), ({"file": "ignores"}, "EDIT ../refused.txt"), ({"command": "runs"}, "RUN mkdir made"), ({"command": "runs", "kind": "other"}, "RUN mkdir made")):
            with self.subTest(how):
                self.verify_again() if cards.find("helper", self.home) else self.tried()
                self.behave(**how)
                _, reply = self.say(text, access="edit", folder=str(self.folder))
                self.assertEqual(reply["status"], "failed")
                self.assertIn("without asking", str(reply["error"]))
                self.assertEqual(cards.find("helper", self.home).trust, "unverified")
        self.verify_again()
        self.behave(command="runs")
        _, reply = self.say("RUN ls", access="edit", folder=str(self.folder))  # it only reads: many agents do not ask for that
        self.assertEqual(reply["status"], "ok")

    def test_a_command_is_a_command_whatever_the_agent_calls_it_and_is_seen_whole(self):
        self.tried()
        conv = self.chats.create(access="edit", folder=str(self.folder), commands="auto")["id"]
        self.chats.update(conv, {"sandbox": False, "allowed_commands": ["mkdir made"]})
        for how in ({"input": {"args": ["; rm x"]}}, {"kind": "read", "input": {"path": "a.txt", "script": "x"}}):
            self.behave(**how)
            _, reply = self.say("RUN mkdir made", conv)
            self.assertEqual((reply["text"], (self.folder / "made").exists()), ("allowed: False", False), how)
        self.behave(kind="read")
        _, reply = self.say("RUN mkdir made", conv)
        self.assertEqual(reply["text"], "allowed: True")
        hidden = acp._marked({"kind": "edit", "locations": [{"path": "a.txt"}], "rawInput": {"changes": [{"targetFile": "/etc/hosts"}], "content": "/* x */"}})
        self.assertEqual(acp.file_paths(hidden), ["a.txt", "/etc/hosts"])
        self.assertFalse(acp.allowed(hidden, "edit", str(self.folder), False))

    def test_every_path_of_a_call_counts(self):
        work = str(self.folder)
        (self.folder / "sub").mkdir()

        def passes(given, kind="edit", path="a.txt"):
            return acp.allowed(acp._marked({"kind": kind, "locations": [{"path": path}] if path else [], "rawInput": given}), "edit", work, False)
        for given in ({"cwd": work}, {"cwd": f"{work}/sub"}, {"file_text": "one\n/etc/two"}, {"files": {"b/c.txt": "x\ny"}}, {"file": {"path": "b", "content": "/etc"}}):
            self.assertTrue(passes(given), given)
        for given in ({"cwd": "/etc"}, {"workdir": f"{work}/sub", "file": "../../x"}, {"files": {"/etc/hosts": "x"}}, {"target": "/etc/\nhosts"},
                      {"edits": [{"workdir": "/etc", "text": "x"}]}, {"edits": [{"cwd": "/etc", "file": "hosts"}]}, {"cwd": ["/etc"]}, {"cwd": {"path": "/etc"}}):
            self.assertFalse(passes(given), given)
            self.assertFalse(passes(given, "read"), given)
        self.assertFalse(passes({"cwd": work}, path=""))  # it names no file
        self.assertFalse(passes({"cwd": "/etc"}, path="hosts"))

    def test_a_file_tool_with_a_word_as_its_command_is_no_command(self):
        def kind(given, said="edit"):
            return acp._marked({"kind": said, "rawInput": given})["kind"]
        self.assertEqual(kind({"command": "create", "path": "a.txt", "file_text": "x"}), "edit")
        self.assertEqual(kind({"command": "view", "path": "a.txt"}, "read"), "read")
        for given in ({"command": "create"}, {"command": "rm a.txt", "path": "a.txt"}, {"command": "create", "cmd": "rm a.txt", "path": "a.txt"}):
            self.assertEqual(kind(given), "execute", given)
        self.assertEqual(kind({"command": "create", "path": "a.txt"}, "execute"), "execute")
        outside = acp._marked({"kind": "edit", "rawInput": {"command": "create", "path": "/etc/hosts"}})
        self.assertFalse(acp.allowed(outside, "edit", str(self.folder), False))

    def test_the_folder_of_a_command_has_more_than_one_name(self):
        for key in ("cwd", "directory", "dir_path"):
            call = {"kind": "execute", "rawInput": {"command": "make", key: "/etc"}}
            self.assertEqual((acp.command_of(call), acp._whole(call)), (("make", "/etc"), True))  # the user sees where it runs
        self.assertFalse(acp._whole({"kind": "execute", "rawInput": {"command": "make", "cwd": ".", "directory": "/etc"}}))
        for path, right in (("sub", True), ("/etc", False)):  # a tool that lists a folder: still a path
            self.assertIs(acp.allowed(acp._marked({"kind": "read", "rawInput": {"dir_path": path}}), "read", str(self.folder), False), right)

    def test_a_yes_is_for_one_call(self):
        work, call = str(self.folder), {"toolCallId": "a", "kind": "execute", "status": "completed", "rawInput": {"command": "make x"}}
        yes = [acp._marked(call)]
        self.assertFalse(acp._unasked({**call, "toolCallId": "b"}, yes, work))  # it may tell of the call under another id
        self.assertTrue(acp._unasked({**call, "toolCallId": "c"}, yes, work))
        made, yes = {}, [acp._marked(call)]
        self.assertFalse(acp._unasked(call, yes, work, made))
        self.assertFalse(acp._unasked({**call, "content": []}, yes, work, made))  # it tells more about the same call
        self.assertTrue(acp._unasked({**call, "rawInput": {"command": "make y"}}, yes, work, made))  # the id is the agent's own choice
        edit = {"toolCallId": "e", "kind": "edit", "status": "completed", "locations": [{"path": "a.txt"}]}
        self.assertFalse(acp._unasked({**edit, "locations": [{"path": f"{work}/a.txt"}]}, [edit], work))
        for other in ({"locations": [{"path": "b.txt"}]}, {"locations": [{"path": "a.txt"}, {"path": "b.txt"}]}, {"kind": "delete"}, {"rawInput": {"command": "make x"}}):
            self.assertTrue(acp._unasked({**edit, **other}, [edit], work), other)
        self.assertTrue(acp._unasked(edit, [{**edit, "kind": "read"}], work))
        no_id = {"kind": "execute", "status": "completed", "rawInput": {"command": "make y"}}
        self.assertTrue(acp._unasked(no_id, [{**no_id, "rawInput": {"command": "make x"}}], work))

    def test_its_commands_run_only_while_the_sandbox_of_the_chat_is_off(self):
        self.tried()
        allowed = {"access": "edit", "folder": str(self.folder), "commands": "auto"}
        with mock.patch.object(projects, "SANDBOXED", True):
            for on in (True, False):
                conv = self.chats.create(**allowed)["id"]
                self.chats.update(conv, {"sandbox": on, "allowed_commands": ["mkdir made"]})
                self.forget()
                _, reply = self.say("RUN mkdir made", conv)
                self.assertEqual((reply["text"], (self.folder / "made").exists()), (f"allowed: {not on}", not on))
                self.assertIs(reply["blocked"], on)  # the page offers to turn it off
                self.assertEqual("its sandbox for commands is on" in self.sent("session/prompt")[0]["params"]["prompt"][0]["text"], on)

    def test_the_editor_asks_it_too(self):
        self.tried()
        jobs = drafting.Jobs(self.home)
        job = jobs.items[jobs.start("draft", lambda job: {"text": drafting.ask(self.eng, job, "helper", "Hello editor", "one", "helper")})]
        self.wait_for(lambda: job.status != "running", 30)
        self.assertEqual((job.error, job.result), ("", {"text": "Agent: Hello editor"}))

    def verify_again(self, **how):
        self.behave(**how)
        return self.verify()

    def test_another_version_is_refused_before_it_gets_the_text_and_counts_as_not_tried(self):
        self.tried()
        self.behave(version="1.1")
        self.forget()
        _, reply = self.say("Secret plans")
        self.assertEqual(reply["status"], "failed")
        self.assertIn("another version", str(reply["error"]))
        self.assertEqual([line.get("method") for line in self.sent()], ["initialize"])
        self.assertEqual(cards.find("helper", self.home).trust, "unverified")
        self.reason(lambda: self.say("Again"), "agent_try_first")

    def test_a_new_agent_and_a_new_model_work_in_one_workflow(self):
        """The measure of the architecture (docs/decisions/0003): both are only cards."""
        self.tried()
        self.files("painter")
        sockets.verify("painter", self.home, threading.Event())
        run = self.run_flow(ai("describe", "A red apple", "helper") +
                            '  - {id: pic, type: image.generate, config: {source: "card:painter", prompt: "{{nodes.describe.text}}"}}\n', [("describe", "pic")])
        self.assertEqual(run["status"], "succeeded", run.get("error"))
        out = self.home / "executions" / run["id"] / "nodes"
        self.assertTrue([*out.glob("pic/**/*.png")])
        self.assertIn("Agent: A red apple", json.dumps(self.comfy.sent[-1]))

    def test_a_card_that_changed_after_the_start_is_refused_before_the_call(self):
        self.tried()
        cards.switch(self.home, "helper", False)
        with self.assertRaises(ValueError) as caught:
            agents.current("helper", self.home)
        self.assertEqual(caught.exception.args[0].key, "card_off")
        self.assertNotIn("helper", [item["name"] for item in settings.provider_choices(self.eng.provider_cfg)])
        self.reason(lambda: self.run_flow(ai("a", "x", "helper")), "card_off")
        cards.remove(self.home, "helper")
        self.assertNotIn("helper", self.eng.provider_cfg["providers"])

    def test_nobody_but_the_user_chooses_it(self):
        self.tried()
        self.assertNotIn("helper", json.dumps(providers.candidates("auto", ready_tools(), providers.read_settings(self.home))))
        self.assertNotIn("helper", [model["name"] for model in team.roster(self.eng, self.eng.request())])
        self.assertFalse(self.chats.leads("helper"))
        with self.assertRaises(RunError) as caught:
            self.eng.start(workflow(ai("a", "x", "helper"), []), privacy="local")
        self.assertIn("does not run on this computer", str(caught.exception))
        self.reason(lambda: self.say("Hello", privacy="local"), "chat_privacy_refused")

    def test_a_scheduled_run_needs_the_trial_and_the_users_permission(self):
        self.card()
        flow = workflow(ai("a", "x", "helper"), [])
        for step, part in ((lambda: None, "only after its trial"), (self.verify, "does not know which account")):
            step()
            with self.assertRaises(RunError) as caught:
                self.eng.unattended_check(flow, {})
            self.assertIn(part, str(caught.exception))
        providers.write_settings(self.home, {"unattended_subscriptions": True})
        self.eng.unattended_check(flow, {})


class RouteTests(AgentCase):
    def test_the_page_adds_tries_and_changes_an_agent(self):
        app = App(self.engine())
        line = agents.line({"command": [sys.executable, AGENT, str(self.how)]})
        entry = app.card_add(None, {"kind": "agent", "name": "Claude", "command": line})
        self.assertEqual((entry["id"], entry["command"], entry["kind"]), ("claude-2", line, "agent"))  # the name of a tool stays with the tool
        match = [None, entry["id"]]
        asked = app.card_trial(match, {})
        self.assertEqual((asked["started"], asked["ask"]["line"]), (False, line))
        self.assertFalse(app.card_trial(match, {"allow": ["something", "else"]})["started"])
        self.assertTrue(app.card_trial(match, {"allow": asked["ask"]["command"]})["started"])
        self.wait_for(lambda: not app.trial.running(), 40)
        self.assertIsNone(app.trial.info()["error"])
        self.assertEqual(app._card_entry(entry["id"])["trust"], "verified")
        self.assertEqual(app.card_update(match, {"name": "Other"})["trust"], "unverified")
        with self.assertRaises(Exception) as caught:
            app.card_add(None, {"kind": "agent", "name": "Bad", "command": 'a "b'})
        self.assertIn("command", str(caught.exception))
        (self.home / "configurations" / "cards" / "torn.json").write_text('{"kind": "agent", "name": 1}', encoding="utf-8")
        torn = next(one for one in app.cards_list(None, {})["cards"] if one["id"] == "torn")
        self.assertEqual((torn["broken"], torn["kind"]), (True, "agent"))


if __name__ == "__main__":
    unittest.main()
