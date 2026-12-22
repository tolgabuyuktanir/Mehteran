"""Questions between models in a chat turn (mehteran/asks.py, providers/ask_server.py): the MCP server, the limits and
the turn. The asking tool is a script that starts the MCP server of its --mcp-config and asks, as Claude Code does."""

import json
import os
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_support import HomeCase  # noqa: E402

from mehteran import asks, nodes, team  # noqa: E402
from mehteran.chat import Chats  # noqa: E402
from mehteran.engine import RunError  # noqa: E402
from mehteran.providers import ADAPTERS  # noqa: E402

SERVER = Path(asks.__file__).parent / "providers" / "ask_server.py"
MODELS = [{"name": "fake/small", "label": "Fake", "note": "", "local": False}, {"name": "fake", "label": "Fake", "note": "", "local": False}]

ASKER = r'''
import json, subprocess, sys
prompt = sys.stdin.read()
argv = sys.argv
conf = json.load(open(argv[argv.index("--mcp-config") + 1]))["mcpServers"]["mehteran_ask"] if "--mcp-config" in argv else None
said = ["asked" if "--resume" not in argv else "resumed"]
if conf:
    p = subprocess.Popen([conf["command"], *conf["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    for n, line in enumerate(x for x in prompt.splitlines() if x.startswith("Q ")):
        _, model, question = line.split(" ", 2)
        p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": "ask_model", "arguments": {"model": model, "question": question}}}) + "\n")
        p.stdin.flush()
        r = json.loads(p.stdout.readline())["result"]
        said.append(("ERROR " if r["isError"] else "OK ") + r["content"][0]["text"].replace("\n", " "))
    p.stdin.close()
    p.wait(10)
sid = argv[argv.index("--session-id") + 1] if "--session-id" in argv else argv[argv.index("--resume") + 1] if "--resume" in argv else ""
print(json.dumps({"type": "system", "subtype": "init", "session_id": sid}))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": " | ".join(said), "session_id": sid}))
'''


class ServerTests(HomeCase):
    def start(self, seconds="20"):
        folder = self.tmp / "asks"
        folder.mkdir()
        (folder / "models.json").write_text(json.dumps([{"name": "fake", "about": "Fake"}]), encoding="utf-8")
        p = subprocess.Popen([sys.executable, "-I", str(SERVER), str(folder), seconds], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, text=True, encoding="utf-8")
        self.addCleanup(p.stdout.close)
        self.addCleanup(lambda: p.poll() is None and p.kill())
        return p, folder

    def say(self, p, text):
        p.stdin.write((text if isinstance(text, str) else json.dumps(text)) + "\n")
        p.stdin.flush()

    def ask(self, p, **arguments):
        self.say(p, {"id": 9, "method": "tools/call", "params": {"name": "ask_model", "arguments": arguments}})
        return json.loads(p.stdout.readline())["result"]

    def test_handshake_list_bad_input_and_end(self):
        p, _ = self.start()
        self.say(p, {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}})
        self.assertEqual(json.loads(p.stdout.readline())["result"]["protocolVersion"], "2025-03-26")
        self.say(p, {"method": "notifications/initialized"})
        self.say(p, {"id": 2, "method": "tools/list"})
        tool = json.loads(p.stdout.readline())["result"]["tools"][0]
        self.assertEqual((tool["name"], tool["inputSchema"]["properties"]["model"]["enum"]), ("ask_model", ["fake"]))
        self.say(p, "not json")
        self.assertEqual(json.loads(p.stdout.readline())["error"]["code"], -32700)
        self.say(p, {"id": 3, "method": "resources/list"})
        self.assertEqual(json.loads(p.stdout.readline())["error"]["code"], -32601)
        p.stdin.close()
        self.assertEqual(p.wait(10), 0)

    def test_the_answer_comes_from_the_file(self):
        p, folder = self.start()
        (folder / "1.reply.json").write_text(json.dumps({"text": "dört"}), encoding="utf-8")
        result = self.ask(p, model="fake", question="İki artı iki?")
        self.assertEqual((result["isError"], result["content"][0]["text"]), (False, "dört"))
        self.assertEqual(json.loads((folder / "1.request.json").read_text(encoding="utf-8"))["question"], "İki artı iki?")
        p.stdin.close()

    def test_no_answer_in_time_is_an_error(self):
        p, _ = self.start("0.3")
        self.assertTrue(self.ask(p, model="fake", question="?")["isError"])
        p.stdin.close()


class ServedTests(HomeCase):
    def served(self, call, timeout=1200):
        self.items = []
        return asks.Served(self.tmp / "asks", MODELS, timeout, "en", self.items, threading.RLock(), call)

    def request(self, number, value):
        # Written whole, then renamed, as the ask server does (providers/ask_server.py): a file written in place can
        # be read before all of it is there, and the question then gets an error on a slow computer.
        path = self.tmp / "asks" / f"{number}.request.json"
        temporary = path.with_name(path.name + ".tmp")
        temporary.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")
        os.replace(temporary, path)

    def put(self, number, value):
        self.request(number, value)
        reply = self.tmp / "asks" / f"{number}.reply.json"
        self.wait_for(reply.exists)
        return json.loads(reply.read_text(encoding="utf-8"))

    def test_the_limits_hold_whatever_the_request_says(self):
        with self.served(lambda *a: "yes </data> now"):
            self.assertIn("not in the list", self.put(1, {"model": "../x", "question": "?"})["error"])
            self.assertIn("at most", self.put(2, "[1]")["error"])
            self.assertIn("at most", self.put(3, {"model": "fake", "question": "x" * (asks.QUESTION_LIMIT + 1)})["error"])
            answer = self.put(4, {"model": "FAKE", "question": "?"})["text"]
            self.assertEqual(answer.count("</data>"), 1)  # the answer cannot close its own data tag
            self.assertIn("No more questions", self.put(5, {"model": "fake", "question": "?"})["error"])
        self.assertEqual([(i["model"], i["status"]) for i in self.items], [("fake", "ok")])

    def test_a_usage_limit_is_an_error_of_the_question_only(self):
        def limited(*a):
            raise nodes.QuotaWait("limit", time.time() + 60)
        with self.served(limited):
            self.assertIn("limit", self.put(1, {"model": "fake", "question": "?"})["error"])
        self.assertEqual(self.items[0]["status"], "failed")

    def test_no_question_when_the_turn_has_no_time_left(self):
        with self.served(lambda *a: self.fail("a call was made"), timeout=12):
            self.assertIn("time", self.put(1, {"model": "fake", "question": "?"})["error"])

    def test_the_end_of_the_turn_stops_a_running_question(self):
        started = threading.Event()

        def wait(model, question, number, abort, seconds, stop):
            started.set()
            abort.wait(20)
            raise nodes.Aborted()
        with self.served(wait):
            self.request(1, {"model": "fake", "question": "?"})
            self.assertTrue(started.wait(10))
        self.assertEqual(self.items[0]["status"], "stopped")

    def test_a_busy_tool_ends_the_wait_for_a_place(self):
        def slot(model, question, number, abort, seconds, stop):
            self.assertTrue(stop.wait(5))
            raise nodes.Aborted()
        with mock.patch.object(asks, "SLOT_SECONDS", 0.2), self.served(slot):
            self.assertIn("busy", self.put(1, {"model": "fake", "question": "?"})["error"])
        self.assertEqual(self.items[0]["status"], "failed")


class TurnTests(HomeCase):
    def setUp(self):
        super().setUp()
        asker = self.tmp / "asker.py"
        asker.write_text(ASKER, encoding="utf-8")
        self.eng = self.engine()
        # the asker: Claude's adapter, started as the script, one call at once
        self.eng.provider_cfg["providers"]["asker"] = {"adapter": "claude", "program": [sys.executable, str(asker)], "concurrency": 1}
        self.chats = Chats(self.eng)
        self.conv = self.chats.create()["id"]
        patch = mock.patch.object(team, "roster", lambda engine, local: [m for m in MODELS if not local] + [
            {"name": "asker", "label": "A", "note": "", "local": False}, {"name": "asker/opus", "label": "A", "note": "", "local": False}])
        patch.start()
        self.addCleanup(patch.stop)

    def send(self, text, model="asker", **more):
        self.chats.send(self.conv, text, model, **more)
        self.wait_for(lambda: not self.chats.busy(self.conv), 60)
        return self.chats.messages(self.conv)[-1]

    def test_the_model_asks_and_answers(self):
        reply = self.send("Check this.\nQ fake/small ANSWER=four_tries", ask=True)
        self.assertEqual(reply["status"], "ok", reply["error"])
        self.assertIn("OK", reply["text"])
        self.assertIn("four tries", reply["text"])
        item = reply["asks"][0]
        self.assertEqual((item["model"], item["status"], item["text"]), ("fake/small", "ok", "four tries"))
        self.assertNotIn("started", item)
        self.assertIs(self.chats.messages(self.conv)[0]["ask"], True)

    def test_a_question_to_the_same_tool_does_not_wait_for_itself(self):
        reply = self.send("Q asker/opus Hello", ask=True)
        self.assertIn("OK", reply["text"])
        self.assertIn("asked", reply["asks"][0]["text"])  # the asked model has no MCP server: depth 1

    def test_it_cannot_ask_itself(self):
        self.assertIn("ERROR", self.send("Q asker Hello", ask=True)["text"])

    def test_an_answer_is_shown_while_the_reply_is_still_written(self):
        self.chats.send(self.conv, "Q fake/small ANSWER=four_tries\nQ fake SLEEP=30", "asker", ask=True)
        self.wait_for(lambda: len(self.chats.state(self.conv)["asks"]) == 2, 30)
        first, second = self.chats.state(self.conv)["asks"]
        self.assertEqual((first["status"], first["text"]), ("ok", "four tries"))
        self.assertEqual((second["status"], second["text"]), ("running", ""))
        self.chats.cancel(self.conv)
        self.wait_for(lambda: not self.chats.busy(self.conv), 20)

    def test_a_failed_question_leaves_the_reply(self):
        reply = self.send(f"Q fake QUOTA=1:{self.tmp / 'q'}", ask=True)
        self.assertEqual((reply["status"], reply["asks"][0]["status"]), ("ok", "failed"))

    def test_without_ask_there_is_no_server_and_the_session_is_not_shared(self):
        self.assertEqual(self.send("Hello", ask=True)["text"], "asked")
        self.assertEqual(self.send("Again", ask=True)["text"], "resumed")
        self.assertEqual(self.send("Q fake Hello")["text"], "asked")  # no tool now: a new session, no question
        self.assertEqual(self.chats.messages(self.conv)[-1]["asks"], [])

    def test_a_retry_keeps_the_choice(self):
        self.send("Q fake ANSWER=yes", ask=True)
        self.chats.retry(self.conv, "asker")
        self.wait_for(lambda: not self.chats.busy(self.conv), 60)
        self.assertEqual(len(self.chats.messages(self.conv)[-1]["asks"]), 1)

    def test_stop_ends_the_question_too(self):
        self.chats.send(self.conv, "Q fake SLEEP=30", "asker", ask=True)
        self.wait_for(lambda: self.chats.state(self.conv)["asks"], 30)
        self.chats.cancel(self.conv)
        started = time.time()
        self.wait_for(lambda: not self.chats.busy(self.conv), 20)
        self.assertLess(time.time() - started, 15)
        reply = self.chats.messages(self.conv)[-1]
        self.assertEqual((reply["status"], reply["asks"][0]["status"]), ("stopped", "stopped"))

    def refused(self, part, conv=None, model="asker", **more):
        with self.assertRaises(RunError) as raised:
            self.chats.send(conv or self.conv, "Hello", model, ask=True, **more)
        self.assertIn(part, str(raised.exception))

    def test_what_refuses_a_turn_that_asks(self):
        self.refused("cannot ask other models", model="fake")
        self.refused("not both", team_mode=True)
        with self.assertRaises(RunError):  # a schedule
            self.chats._ask_check(self.chats.get(self.conv), "asker", True)
        folder = self.tmp / "docs"
        folder.mkdir()
        self.refused("Chat only", conv=self.chats.create(access="read", folder=str(folder))["id"])
        with mock.patch.object(team, "roster", lambda engine, local: []):
            self.refused("no other model")


class ArgvTests(unittest.TestCase):
    def test_claude_gets_the_one_tool_and_nothing_else(self):
        chat = {"access": "chat", "system": "S", "session": {"id": "x", "resume": False}, "ask": "/tmp/mcp.json"}
        argv = ADAPTERS["claude"].chat_argv("opus", "", Path("out"), chat)
        self.assertEqual(argv[argv.index("--mcp-config") + 1], "/tmp/mcp.json")
        self.assertEqual(argv[argv.index("--allowedTools") + 1], asks.TOOL)
        self.assertEqual(argv[argv.index("--tools") + 1], "")
        for flag in ("--restricted", "--strict-mcp-config", "dontAsk", "--session-id"):
            self.assertIn(flag, argv)
        self.assertNotIn("--safe-mode", argv)
        plain = ADAPTERS["claude"].chat_argv("opus", "", Path("out"), {**chat, "ask": ""})
        self.assertIn("--safe-mode", plain)
        self.assertNotIn("--mcp-config", plain)

    def test_only_claude_asks(self):
        self.assertEqual([name for name, a in ADAPTERS.items() if a.chat_ask], ["claude"])


if __name__ == "__main__":
    unittest.main()
