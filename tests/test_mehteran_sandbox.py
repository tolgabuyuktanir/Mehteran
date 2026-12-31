"""The sandbox of chat commands (docs/decisions/0002-command-sandbox.md): the --settings of Claude Code, Codex's requests to leave
its own sandbox, Antigravity's flag, and what a chat and a project keep (chat.py, projects.py). No real tool runs here."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_support import HomeCase  # noqa: E402
from test_mehteran_acp import AcpCase  # noqa: E402

from test_mehteran_chat_providers import TurnCase  # noqa: E402

from mehteran import projects, providers, toolstream  # noqa: E402
from mehteran.chat import Chats  # noqa: E402
from mehteran.providers import acp  # noqa: E402
from mehteran.providers.claude import Claude, sandbox_settings  # noqa: E402


class ClaudeSettings(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.home, self.work = root / "data", root / "work"
        for folder in (self.home, self.work):
            folder.mkdir()

    def settings(self, **chat) -> dict:
        argv = Claude().chat_argv("", "", Path("out"), {"access": "edit", "folder": str(self.work), "session": {}, "commands": "/t/c.json",
                                                        "home": str(self.home), "sandbox": True, **chat})
        return json.loads(argv[argv.index("--settings") + 1]) if "--settings" in argv else {}

    def test_the_commands_run_in_the_sandbox(self):
        box = self.settings()["sandbox"]
        self.assertEqual((box["enabled"], box["allowUnsandboxedCommands"], box["failIfUnavailable"], box["autoAllowBashIfSandboxed"]),
                         (True, False, True, False))
        self.assertEqual(box["network"], {"allowedDomains": [], "strictAllowlist": True})
        self.assertIn(self.home.resolve().as_posix(), box["filesystem"]["denyRead"])
        self.assertNotIn("allowWrite", box["filesystem"])  # the working folder and --add-dir are the tool's own default
        self.assertIn("PermissionRequest", self.settings(auto=True)["hooks"])  # auto mode keeps its hooks with the sandbox
        self.assertIn("sandbox", self.settings(auto=True))

    def test_no_sandbox_without_commands_or_when_it_is_off(self):
        for chat in ({"sandbox": False}, {"commands": ""}, {"home": ""}):
            self.assertNotIn("sandbox", self.settings(**chat), chat)
        self.assertEqual(self.settings(access="read"), {})  # "read" has no --settings and no shell

    @unittest.skipIf(os.name == "nt", "links need a right on Windows")
    def test_the_real_path_of_the_data_folder_is_hidden(self):
        link = self.work.parent / "link"
        link.symlink_to(self.home)
        self.assertEqual(sandbox_settings(str(link))["filesystem"]["denyRead"], [self.home.resolve().as_posix(), link.as_posix()])


class CodexSandbox(AcpCase):
    def turn_with(self, sandbox: bool, more: dict | None = None, **given) -> tuple:
        """(what was refused, whether the user was asked, the answers) of a turn whose agent asks to run a command."""
        (self.tmp / "log").unlink(missing_ok=True)  # of an earlier turn of the same test
        chat = {"access": "edit", "folder": str(self.work), "cwd": str(self.tmp / "own"), "unattended": False,
                "session": {"id": "", "resume": False}, "commands": str(self.tmp / "commands.json"), "sandbox": sandbox}
        script = [[("ask", {"kind": "execute", "title": "Run npm install", "rawInput": {"command": "npm install", **given}}), ("text", ["m", "done"])]]
        env = {**os.environ, "FAKE_LOG": str(self.tmp / "log"), "FAKE_SCRIPT": json.dumps(script)}
        server = {"argv": [sys.executable, str(self.tmp / "agent.py")], "mode": "default", "effort": "thought_level", **(more or {"sandboxed": True})}
        with mock.patch.object(acp, "commanded", return_value=True) as asked:
            _, _, info = acp.turn(server, env, self.work, chat, "", "", "hello", 20.0, self.lines.append)
        self.assertIs(info.get("blocked", False), bool(info["denied"]))
        return info["denied"], asked.called, [m["result"]["outcome"].get("optionId") for m in self.sent() if m.get("id") == 900]

    def test_a_request_to_leave_its_sandbox_is_refused_while_the_sandbox_is_on(self):
        self.assertEqual(self.turn_with(True), (["execute"], False, ["no"]))

    def test_with_the_sandbox_off_the_user_decides_as_before(self):
        self.assertEqual(self.turn_with(False), ([], True, ["yes"]))

    def test_a_command_that_asks_to_run_outside_the_sandbox_of_antigravity(self):
        # seen with Antigravity CLI 1.6.6: a command that failed in the sandbox came again with this field
        server = {"bypass": providers.ADAPTERS["antigravity"].acp({"access": "edit", "folder": str(self.work), "system": ""})["bypass"]}
        self.assertEqual(server, {"bypass": "BypassSandbox"})
        self.assertEqual(self.turn_with(True, server, BypassSandbox=True), (["execute"], False, ["no"]))
        self.assertEqual(self.turn_with(True, server, BypassSandbox="true"), (["execute"], False, ["no"]))
        self.assertEqual(self.turn_with(True, server), ([], True, ["yes"]))  # in the sandbox: the user decides
        self.assertEqual(self.turn_with(True, server, BypassSandbox=False), ([], True, ["yes"]))
        self.assertEqual(self.turn_with(False, server, BypassSandbox=True), ([], True, ["yes"]))

    def test_its_own_sandbox_stays_closed(self):
        server = providers.ADAPTERS["codex"].acp({"access": "edit", "folder": str(self.work), "system": ""})
        config = json.loads(server["env"]["CODEX_CONFIG"])
        self.assertTrue(server["sandboxed"])
        self.assertEqual(config["sandbox_workspace_write"], {"network_access": False, "writable_roots": [], "exclude_slash_tmp": True})
        self.assertEqual(server["mode"], "workspace-write")

    def test_antigravity_keeps_its_flag_and_the_card(self):
        server = providers.ADAPTERS["antigravity"].acp({"access": "edit", "folder": str(self.work), "system": ""})
        self.assertIn("--sandbox", server["argv"])
        self.assertFalse(server.get("sandboxed"))  # its commands still come to command_guard.py


class Stopped(TurnCase):
    """A command that the sandbox stopped is told to the page."""
    BLOCK = "<sandbox_violations>\ndeny network-outbound github.com:443 (host is not on the allow list)\n</sandbox_violations>"

    def test_what_a_command_says_when_it_does_not_reach_the_network(self):
        # as Claude Code 2.1.316 gave them on macOS
        ssh = "Exit code 255\nssh: Could not resolve hostname github.com: nodename nor servname provided, or not known"
        for text, failed, told in ((f"CONNECT tunnel failed, response 403\n{self.BLOCK}", False, True), (f"npm error\n{self.BLOCK}", True, True),
                                   (ssh, True, True), (ssh, False, False), ("deny network-outbound", True, False),
                                   (f"a file that shows one:\n{self.BLOCK}\nand goes on", False, False), ("Exit code 1\n2 tests failed", True, False),
                                   ("<sandbox_violations>\ndeny file-write-create /x\n</sandbox_violations>", True, False), (None, True, False)):
            self.assertIs(toolstream.off_network(text, failed), told, (text, failed))
        self.assertTrue(toolstream.off_network([{"type": "text", "text": ssh}], True))

    def test_only_a_command_counts(self):
        def seen(name: str) -> bool:
            events = toolstream.ChatEvents()
            events.feed(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": name, "input": {}}]}}))
            events.feed(json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": self.BLOCK}]}}))
            return events.off_network
        self.assertEqual((seen("Bash"), seen("Read")), (True, False))
        events = toolstream.ChatEvents()
        for update in ({"sessionUpdate": "tool_call", "toolCallId": "c1", "title": "curl", "kind": "execute"}, {"sessionUpdate": "tool_call_update", "toolCallId": "c1",
                       "status": "failed", "content": [{"type": "content", "content": {"type": "text", "text": "curl: (6) Could not resolve host: x.org"}}]}):
            events.feed(json.dumps({"method": "session/update", "params": {"update": update}}))
        self.assertTrue(events.off_network)
        events = toolstream.ChatEvents()  # Antigravity: "completed", and the exit code says that it failed
        for update in ({"sessionUpdate": "tool_call", "toolCallId": "c1", "title": "curl", "kind": "execute"}, {"sessionUpdate": "tool_call_update", "toolCallId": "c1",
                       "status": "completed", "rawOutput": {"exit_code": 6}, "content": [{"type": "content", "content": {"type": "text", "text": "Could not resolve host: x.org"}}]}):
            events.feed(json.dumps({"method": "session/update", "params": {"update": update}}))
        self.assertTrue(events.off_network)

    def test_the_result_says_it_only_while_the_sandbox_is_on(self):
        for on in (True, False):
            chat = self.chat("edit", commands=str(self.tmp / "commands.json"), home=str(self.home), sandbox=on)
            self.ask("claude", "OFFLINE push it", chat)
            self.assertIs(self.result(chat).get("blocked", False), on)

    def test_it_is_said_only_of_tools_that_follow_the_switch(self):
        self.assertEqual([name for name in ("claude", "codex", "antigravity", "gemini") if providers.ADAPTERS[name].chat_sandbox], ["claude", "codex", "antigravity"])


class Kept(HomeCase):
    def setUp(self):
        super().setUp()
        self.chats = Chats(self.engine())
        self.work = self.tmp / "work"
        self.work.mkdir()

    def test_a_chat_has_it_on_until_the_user_turns_it_off(self):
        conv = self.chats.create(access="edit", folder=str(self.work), commands="ask")
        self.assertIs(conv["sandbox"], True)
        self.assertIs(self.chats.update(conv["id"], {"sandbox": False})["sandbox"], False)
        self.assertIs(self.chats.get(conv["id"])["sandbox"], False)

    def test_a_project_with_it_on_keeps_it_on_for_its_chats(self):
        project = projects.create(self.home, "P", folder=str(self.work), commands="ask")
        self.assertIs(project["sandbox"], True)
        conv = self.chats.create(project=project["id"])
        self.assertIs(conv["sandbox"], True)
        self.assertIs(self.chats.update(conv["id"], {"sandbox": False})["sandbox"], True)  # not less than the project
        projects.update(self.home, project["id"], {"sandbox": False})
        self.assertIs(self.chats.get(conv["id"])["sandbox"], False)
        self.chats.update(conv["id"], {"sandbox": True})
        self.assertIs(self.chats.get(conv["id"])["sandbox"], True)  # a chat may turn it on in a project without it

    def test_a_chat_that_did_not_choose_follows_its_project(self):
        project = projects.create(self.home, "P", folder=str(self.work), commands="ask")
        conv = self.chats.create(project=project["id"])
        projects.update(self.home, project["id"], {"sandbox": False})  # for example for npm install
        self.assertIs(self.chats.get(conv["id"])["sandbox"], False)
        self.assertIs(self.chats.create(project=project["id"])["sandbox"], False)
        projects.update(self.home, project["id"], {"sandbox": True})
        self.assertIs(self.chats.get(conv["id"])["sandbox"], True)

    def test_a_project_and_a_chat_from_before_the_setting_have_it_on(self):
        project = projects.create(self.home, "P", folder=str(self.work))
        file = self.home / "configurations" / "projects.json"
        data = json.loads(file.read_text(encoding="utf-8"))
        del data["projects"][0]["sandbox"]  # as it was written before the setting existed
        file.write_text(json.dumps(data), encoding="utf-8")
        self.assertIs(projects.get(self.home, project["id"])["sandbox"], True)
        conv = self.chats.create(access="edit", folder=str(self.work), commands="ask")
        stored = self.chats.root / conv["id"] / "conversation.json"
        data = json.loads(stored.read_text(encoding="utf-8"))
        del data["sandbox"]
        stored.write_text(json.dumps(data), encoding="utf-8")
        self.assertIs(self.chats.get(conv["id"])["sandbox"], True)

    def test_only_a_true_or_false_is_taken(self):
        conv = self.chats.create(access="edit", folder=str(self.work), commands="ask")
        with self.assertRaises(Exception):
            self.chats.update(conv["id"], {"sandbox": "off"})
        with self.assertRaises(Exception):
            projects.create(self.home, "P", folder=str(self.work), sandbox="off")

    def test_the_limit(self):
        self.assertTrue(projects.sandbox_limit({"sandbox": True}, False))
        self.assertTrue(projects.sandbox_limit({}, None))
        self.assertFalse(projects.sandbox_limit({"sandbox": False}, False))
        self.assertFalse(projects.sandbox_limit({"sandbox": False}, None))
        self.assertTrue(projects.sandbox_limit({"sandbox": False}, True))
        self.assertEqual(projects.SANDBOXED, sys.platform == "darwin")


if __name__ == "__main__":
    unittest.main()
