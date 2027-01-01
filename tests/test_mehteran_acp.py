"""A chat turn over the Agent Client Protocol (providers/acp.py), with a fake agent that prints what codex-acp 2.18.0 and
`agy acp` 1.6.4 printed in real calls: the text, the tools, a continued and a lost session, what Mehteran allows, and an agent
that ends its turn at a refusal."""

import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from mehteran import codex_acp, providers, toolstream
from mehteran.localtools import ToolError
from mehteran.providers import acp, base

ID, OTHER = "01a2b4aa-00e1-7eb3-8552-262d56ad94f1", "0576828a-a529-47aa-819c-d3687f021ecc"
AGENT = r'''
import json, os, sys, time
log = open(os.environ["FAKE_LOG"], "a")
script = json.loads(os.environ["FAKE_SCRIPT"])  # one list of steps for each prompt
def out(m): print(json.dumps({"jsonrpc": "2.0", **m}), flush=True)
def update(session, **u): out({"method": "session/update", "params": {"sessionId": session, "update": u}})
for line in sys.stdin:
    m = json.loads(line); log.write(line); log.flush()
    method, params = m.get("method"), m.get("params") or {}
    if method == "session/new":
        out({"id": m["id"], "result": {"sessionId": "%(id)s"}})
    elif method == "session/resume":
        update(params["sessionId"], sessionUpdate="agent_message_chunk", messageId="old", content={"type": "text", "text": "OLD "})
        known = params["sessionId"] == "%(id)s"
        out({"id": m["id"], **({"result": {}} if known else {"error": {"code": -32602, "message": "no rollout found for thread id"}})})
    elif method == "session/set_mode" and params["modeId"] == "missing":
        out({"id": m["id"], "error": {"code": -32602, "message": "unknown mode"}})
    elif method == "session/prompt":
        reason = "end_turn"
        for kind, value in script.pop(0):
            if kind == "text": update(params["sessionId"], sessionUpdate="agent_message_chunk", messageId=value[0], content={"type": "text", "text": value[1]})
            elif kind == "child": update("child", sessionUpdate="agent_message_chunk", content={"type": "text", "text": value})
            elif kind == "tool": update(params["sessionId"], sessionUpdate="tool_call", toolCallId="t", **value)
            elif kind == "ask":
                out({"id": 900, "method": "session/request_permission", "params": {"sessionId": params["sessionId"], "toolCall": value, "options": [
                    {"optionId": "yes", "kind": "allow_once"}, {"optionId": "always", "kind": "allow_always"}, {"optionId": "no", "kind": "reject_once"}]}})
                log.write(sys.stdin.readline()); log.flush()
            elif kind == "stop": reason = value
            elif kind == "error": out({"id": m["id"], "error": {"code": -32603, "message": value, "data": {"more": 1}}}); break
            elif kind == "exit": sys.stderr.write(value); sys.exit(3)
            elif kind == "sleep": time.sleep(value)
        else:
            out({"id": m["id"], "result": {"stopReason": reason}})
    elif "id" in m and method:
        out({"id": 901, "method": "fs/read_text_file", "params": {}})
        out({"id": m["id"], "result": {}})
''' % {"id": ID}


class AcpCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.work = self.tmp / "work"
        self.work.mkdir()
        (self.tmp / "agent.py").write_text(AGENT, encoding="utf-8")
        self.lines: list[str] = []

    def turn(self, *script, access="edit", session="", model="", effort="", timeout=20.0, server=None, unattended=False):
        chat = {"access": access, "folder": str(self.work), "cwd": str(self.tmp / "own"), "unattended": unattended,
                "session": {"id": session, "resume": bool(session)}}
        env = {**os.environ, "FAKE_LOG": str(self.tmp / "log"), "FAKE_SCRIPT": json.dumps(script)}
        return acp.turn({"argv": [sys.executable, str(self.tmp / "agent.py")], "mode": "default", "effort": "thought_level", **(server or {})},
                        env, self.work, chat, model, effort, "hello", timeout, self.lines.append)

    def sent(self) -> list[dict]:
        return [json.loads(line) for line in (self.tmp / "log").read_text(encoding="utf-8").splitlines()]

    def file(self, name: str, kind="edit") -> dict:
        return {"name": "write_file", "kind": kind, "title": f"File {name}", "locations": [{"path": str(self.work / name)}]}


class TurnTests(AcpCase):
    def test_a_turn_from_the_start_to_the_answer(self):
        answer, error, info = self.turn([("text", ["m1", "I look"]), ("text", ["m1", " first."]), ("tool", {"name": "read_file", "kind": "read", "title": "File a"}),
                                         ("child", "not mine"), ("text", ["m2", "It is"]), ("text", ["m2", " two."])], model="m", effort="low")
        self.assertEqual((answer, error, info), ("It is two.", "", {"session": ID, "resume_failed": False, "denied": []}))
        calls = [(m["method"], m["params"]) for m in self.sent() if "method" in m]
        self.assertEqual([name for name, _ in calls], ["initialize", "session/new", "session/set_mode", "session/set_config_option",
                                                       "session/set_config_option", "session/prompt"])
        self.assertEqual(calls[1][1], {"cwd": str(self.work), "mcpServers": []})
        self.assertEqual([c[1]["configId"] for c in calls[3:5]], ["model", "thought_level"])
        self.assertTrue(any(m.get("error", {}).get("code") == -32601 for m in self.sent()), "a question that Mehteran does not know")
        self.assertEqual(acp.started(self.lines[0]), ID)
        shown, live = toolstream.ChatEvents(), toolstream.EventText()
        self.assertEqual("".join(shown.feed(line) for line in self.lines), "I look first.\n\nIt is two.")
        self.assertEqual(shown.tools, {"read_file": 1})
        self.assertIn("· tool: File a", "".join(live.feed(line) for line in self.lines))

    def test_a_continued_session_shows_only_the_new_reply(self):
        self.assertEqual(self.turn([("text", ["m", "new"])], session=ID)[0], "new")
        shown = toolstream.ChatEvents()
        self.assertEqual("".join(shown.feed(line) for line in self.lines), "new")
        self.assertNotIn("session/new", [m.get("method") for m in self.sent()])

    def test_a_lost_session_is_named(self):
        answer, error, info = self.turn([], session=OTHER)
        self.assertEqual((answer, info["resume_failed"], info["session"]), ("", True, ""))
        self.assertIn("no rollout", error)

    def test_an_error_of_the_agent_and_an_agent_that_ends(self):
        self.assertEqual(self.turn([("error", "You've hit your usage limit")])[1], "You've hit your usage limit {\"more\": 1}")
        self.assertIn("boom", self.turn([("exit", "boom")])[1])

    def test_no_prompt_is_sent_when_the_mode_cannot_be_set(self):
        answer, error, _ = self.turn([("text", ["m", "x"])], server={"mode": "missing"})
        self.assertEqual((answer, error), ("", "unknown mode"))
        self.assertNotIn("session/prompt", [m.get("method") for m in self.sent()])

    def test_a_turn_without_an_end_is_stopped_in_time(self):
        started = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            self.turn([("sleep", 60)], timeout=1.5)
        self.assertLess(time.monotonic() - started, 10)

    def test_an_agent_that_does_not_open_the_folder_gets_the_chats_own(self):
        self.turn([("text", ["m", "x"])], server={"apart": True})
        self.assertEqual([m["params"]["cwd"] for m in self.sent() if m.get("method") == "session/new"], [str(self.tmp / "own")])


class PermissionTests(AcpCase):
    def answers(self) -> list:
        return [m["result"]["outcome"].get("optionId") for m in self.sent() if m.get("id") == 900]

    def test_a_refusal_that_ends_the_turn_is_told_and_the_agent_goes_on(self):
        for reason in ("cancelled", "end_turn"):
            (self.tmp / "log").unlink(missing_ok=True)
            answer, _, info = self.turn([("text", ["m1", "I write."]), ("ask", self.file("../out.txt")), ("stop", reason)],
                                        [("ask", self.file("in.txt")), ("text", ["m2", "Only in.txt."])])
            self.assertEqual((answer, info["denied"]), ("Only in.txt.", ["write_file"]))
            self.assertEqual(self.answers(), ["no", "yes"], "once, never always")
            told = [m["params"]["prompt"][0]["text"] for m in self.sent() if m.get("method") == "session/prompt"][1]
            self.assertIn("File ../out.txt", told)
            self.assertIn(str(self.work), told)

    def test_an_agent_that_goes_on_by_itself_is_not_told(self):
        answer, _, _ = self.turn([("ask", self.file("../out.txt")), ("text", ["m", "Refused, so I stop."])])
        self.assertEqual(answer, "Refused, so I stop.")
        self.assertEqual([m.get("method") for m in self.sent()].count("session/prompt"), 1)

    def test_an_agent_that_never_goes_on_ends(self):
        refused = [("ask", self.file("../out.txt")), ("stop", "cancelled")]
        self.assertEqual(self.turn(*[refused] * 9)[:2], ("", "cancelled"))
        self.assertEqual(len(self.answers()), acp.REFUSALS + 1)

    def test_what_is_allowed(self):
        folder = str(self.work)
        (self.work / "out").symlink_to(self.tmp)

        def ok(call, access="edit", unattended=False):
            return acp.allowed(call, access, folder, unattended)
        inside, outside = self.file("sub/a.txt"), self.file("../a.txt")
        self.assertTrue(ok(inside))
        self.assertTrue(ok({"kind": "edit", "locations": [{"path": "a.txt"}]}), "a path from the folder")
        self.assertFalse(ok(inside, "read"))
        self.assertFalse(ok(outside))
        self.assertFalse(ok(self.file("out/a.txt")), "a link that leads outside")
        self.assertFalse(ok(self.file(".git/hooks/post-commit")))
        self.assertFalse(ok({**inside, "content": [{"type": "diff", "path": str(self.tmp / "b.txt")}]}), "one path of several")
        self.assertFalse(ok({**inside, "rawInput": {"file_path": "/etc/hosts"}}))
        self.assertFalse(ok({"kind": "edit", "title": "File a.txt"}), "no path is named")
        for path in ("~/a.txt", "~root/a.txt", "file:///etc/hosts", f"file://{folder}/a.txt"):
            self.assertFalse(ok({"kind": "edit", "locations": [{"path": path}]}), path)
        apart = {"kind": "edit", "locations": [{"path": "a.txt"}]}  # read from the agent's own folder, not the user's
        self.assertFalse(acp.allowed(apart, "edit", folder, False, str(self.tmp / "own")))
        self.assertTrue(acp.allowed(inside, "edit", folder, False, str(self.tmp / "own")))
        self.assertTrue(ok({**inside, "kind": "read"}, "read"))
        self.assertFalse(ok({**outside, "kind": "read"}, "read"))
        for kind in ("execute", "delete", "move", "other", None):
            self.assertFalse(ok({**inside, "kind": kind}), kind)
        self.assertTrue(ok({"kind": "fetch"}, "read"))
        self.assertFalse(ok({"kind": "fetch"}, "read", True), "nobody reads along")


class CodexTests(AcpCase):
    def server(self, access="edit", **more) -> dict:
        return providers.ADAPTERS["codex"].acp({"access": access, "folder": str(self.work), "system": "Persona", **more})

    def test_a_folder_is_never_trusted_and_the_sandbox_is_closed(self):
        (self.tmp / ".git").mkdir()
        server = self.server()
        config = json.loads(server["env"]["CODEX_CONFIG"])
        self.assertEqual(config["projects"], {str(self.work): {"trust_level": "untrusted"}, str(self.tmp): {"trust_level": "untrusted"}})
        self.assertEqual(config["sandbox_workspace_write"], {"network_access": False, "writable_roots": [], "exclude_slash_tmp": True})
        self.assertEqual((server["mode"], server["env"]["INITIAL_AGENT_MODE"]), ("workspace-write", "workspace-write"))
        self.assertEqual(self.server("read")["mode"], "read-only")
        self.assertNotIn("web_search", config)
        self.assertEqual(json.loads(self.server("read", unattended=True)["env"]["CODEX_CONFIG"])["web_search"], "disabled")
        self.assertIsNone(self.server("chat"))

    def test_the_levels_follow_the_install(self):
        for ready, levels in ((True, ("chat", "read", "edit")), (False, ("chat",))):
            with mock.patch.object(codex_acp, "ready", return_value=ready):
                self.assertEqual(providers.ADAPTERS["codex"].chat_access, levels)

    def test_a_whole_call_and_a_stopped_one(self):
        """base.run: the guarded environment, the answer, and the session of a call that ran out of time is removed."""
        adapter = providers.ADAPTERS["codex"]
        chat = {"access": "edit", "folder": str(self.work), "cwd": str(self.tmp / "own"), "session": {"id": "", "resume": False}}
        fake = {"argv": [sys.executable, str(self.tmp / "agent.py")], "mode": "workspace-write", "effort": "reasoning_effort"}
        with mock.patch.object(codex_acp, "ready", return_value=True), mock.patch.object(type(adapter), "forget") as forget, \
                mock.patch.dict(os.environ, {"FAKE_LOG": str(self.tmp / "log")}):
            def run(script, timeout):
                info = {}
                with mock.patch.object(type(adapter), "acp", return_value={**fake, "env": {"FAKE_SCRIPT": json.dumps(script)}}):
                    return base.run(adapter, {}, "", "", "hi", timeout, None, chat=chat, info=info)[0], info
            self.assertEqual(run([[("text", ["m", "done"])]], 20), ("done", {"session": ID, "resume_failed": False, "denied": []}))
            forget.assert_not_called()
            with self.assertRaises(base.UsageLimit):
                run([[("error", "You've hit your usage limit. Try again in 2 hours.")]], 20)
            forget.reset_mock()
            with self.assertRaises(base.CallError):
                run([[("sleep", 60)]], 1.5)
            forget.assert_called_once_with(ID)

    def agent(self, code, *args):
        agent = acp.Agent([sys.executable, "-c", code, *args], dict(os.environ), self.tmp, lambda params: {}, lambda params, line: None, time.monotonic() + 60)
        self.addCleanup(agent.kill)
        return agent

    def test_an_agent_that_still_talks_after_its_answer_stores_its_session(self):
        stored = self.tmp / "stored"
        agent = self.agent("""import json, sys
sys.stdin.readline()
print(json.dumps({"id": 1, "result": {}}), flush=True)
for i in range(20 * %d):
    print(json.dumps({"method": "session/update", "params": {"x": "y" * 1000}}), flush=True)
sys.stdin.read()
open(sys.argv[1], "w").close()""" % acp.WAITING, str(stored))
        agent.call("session/prompt", {}, time.monotonic() + 20)
        agent.close()
        self.assertEqual((agent.proc.returncode, stored.exists()), (0, True))

    def test_a_long_message_of_a_tool_that_mehteran_knows_is_read(self):
        with mock.patch.object(acp, "LINE_CHARS", 1000):
            agent = self.agent("import json; input(); print(json.dumps({'id': 1, 'result': {'file': 'x' * 5000}}), flush=True)")
            self.assertEqual(len(agent.call("session/prompt", {}, time.monotonic() + 20)["file"]), 5000)

    def test_the_end_is_told_also_when_the_queue_is_emptied_in_between(self):
        agent = acp.Agent.__new__(acp.Agent)
        agent.ended, agent.lines = threading.Event(), mock.Mock(put=mock.Mock(side_effect=[queue.Full, None]), get_nowait=mock.Mock(side_effect=queue.Empty))
        agent.ended.set()
        agent._put(None)
        self.assertEqual(agent.lines.put.call_count, 2)

    def test_only_an_id_is_deleted(self):
        with mock.patch("mehteran.providers.codex.subprocess.run") as run:
            for name in ("", "--all", "my session", ID + "x"):
                providers.ADAPTERS["codex"].forget(name)
            run.assert_not_called()
            providers.ADAPTERS["codex"].forget(ID)
        self.assertEqual(run.call_args.args[0][-2:], ["delete", ID])

    def test_the_install_is_pinned_and_checked(self):
        lock = json.loads((codex_acp.LOCK_DIR / "package-lock.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual(lock["node_modules/@agentclientprotocol/codex-acp"]["version"], codex_acp.VERSION)
        for name, package in lock.items():
            if name:
                self.assertTrue(package["resolved"].startswith("https://registry.npmjs.org/") and package["integrity"].startswith("sha512-"), name)
        with mock.patch.dict(os.environ, {"MEHTERAN_RUNTIME_ROOT": str(self.tmp)}), \
                mock.patch.object(codex_acp, "npm", return_value=(Path("/npm"), None)), \
                mock.patch.object(codex_acp, "run", return_value=(0, "")) as run:
            self.assertFalse(codex_acp.ready())
            with self.assertRaises(ToolError):  # npm said yes, but the package is not there
                codex_acp.install()
            self.assertIn("--ignore-scripts", run.call_args.args[0])
            with mock.patch.object(codex_acp, "npm", return_value=(None, None)), self.assertRaises(ToolError):
                codex_acp.install()


if __name__ == "__main__":
    unittest.main()
