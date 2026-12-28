"""Tasks that the lead of a chat turn gives to other models (mehteran/asks.py): the two tools, the limits, the order, the turn
and the undo. The lead is a script that starts the MCP server of its --mcp-config and calls it, as Claude Code does."""

import json
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_support import HomeCase  # noqa: E402

from mehteran import asks, connections, local_agent, nodes, team  # noqa: E402
from mehteran.chat import Chats  # noqa: E402
from mehteran.engine import RunError  # noqa: E402

MODELS = [{"name": "fake/small", "label": "Fake", "note": "the fastest", "local": False}, {"name": "fake", "label": "Fake", "note": "", "local": False}]

# The lead, and the model of a task that works in the folder. Lines of the prompt: "GIVE <tasks as JSON>", "WAIT", "WRITE <file> <text>",
# "SLEEP <seconds>", "FAIL".
TOOL = r'''
import json, os, subprocess, sys, time
prompt, argv = sys.stdin.read(), sys.argv
said = ["resumed" if "--resume" in argv else "new"]
folder = argv[argv.index("--add-dir") + 1] if "--add-dir" in argv else ""
said.append("edit" if "acceptEdits" in argv else "read" if folder else "chat")
server, n = None, 0
if "--mcp-config" in argv:
    conf = json.load(open(argv[argv.index("--mcp-config") + 1]))["mcpServers"]["mehteran"]
    server = subprocess.Popen([conf["command"], *conf["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
def call(method, params):
    global n
    n += 1
    server.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n, "method": method, "params": params}) + "\n")
    server.stdin.flush()
    return json.loads(server.stdout.readline())["result"]
for line in prompt.split("New message")[-1].splitlines():
    word, _, rest = line.partition(" ")
    if word in ("GIVE", "WAIT") and server:
        r = call("tools/call", {"name": "give_tasks" if word == "GIVE" else "wait_for_tasks", "arguments": {"tasks": json.loads(rest)} if rest else {}})
        said.append(("ERROR " if r["isError"] else "OK ") + r["content"][0]["text"].replace("\n", " "))
    elif word == "TOOLS" and server:
        said.append(",".join(t["name"] for t in call("tools/list", {})["tools"]))
    elif word == "WRITE":
        name, _, text = rest.partition(" ")
        open(os.path.join(folder, name), "a").write(text + "\n")
    elif word == "SLEEP":
        time.sleep(float(rest))
    elif word == "READ":
        said.append("sees " + open(os.path.join(folder, rest)).read().replace("\n", " "))
    elif word == "FAIL":
        sys.exit("it broke")
if server:
    server.stdin.close()
    server.wait(10)
sid = argv[argv.index("--session-id") + 1] if "--session-id" in argv else argv[argv.index("--resume") + 1] if "--resume" in argv else "s"
print(json.dumps({"type": "system", "subtype": "init", "session_id": sid}))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": " | ".join(said), "session_id": sid}))
'''


def task(text="Look", model="fake", **more):
    return {"model": model, "title": "A task", "task": text, **more}


class ServedTests(HomeCase):
    def served(self, run, files=("read", "edit"), timeout=1200):
        self.items = []
        return asks.Served(self.tmp / "asks", MODELS, files, timeout, "en", self.items, threading.RLock(), run)

    def client(self):
        return asks.Client(str(self.tmp / "asks"))

    def test_results_come_back_as_data(self):
        with self.served(lambda item, *_: item["question"].upper()):
            text, failed = self.client().call(asks.GIVE, {"tasks": [task("one"), task("two", "FAKE/small")]})
        self.assertFalse(failed)
        for part in ('Task 1, "A task", fake: done.', "ONE", "TWO", "result of fake/small"):
            self.assertIn(part, text)
        self.assertEqual([(i["status"], i["files"]) for i in self.items], [("ok", "read")] * 2)

    def test_reading_together_and_writing_alone_in_order(self):
        log, lock = [], threading.Lock()

        def run(item, *_):
            with lock:
                log.append(("+", item["question"]))
            time.sleep(0.3)
            with lock:
                log.append(("-", item["question"]))
            return "x"
        with self.served(run):
            self.client().call(asks.GIVE, {"tasks": [task("r1"), task("r2"), task("w", files="edit"), task("r3"), task("r4")]})
        self.assertEqual({q for _, q in log[:2]}, {"r1", "r2"})  # both began before one ended
        self.assertEqual(log[4:6], [("+", "w"), ("-", "w")])
        self.assertEqual({(a, q) for a, q in log[6:8]}, {("+", "r3"), ("+", "r4")})

    def test_a_long_task_is_waited_for_again(self):
        go = threading.Event()
        with mock.patch.object(asks, "WAIT_SECONDS", 0.3), self.served(lambda item, *_: go.wait(20) and "late" if item["question"] == "slow" else "soon"):
            client = self.client()
            first = client.call(asks.GIVE, {"tasks": [task("slow", files="edit")]})[0]
            self.assertIn("Still at work: 1", first)
            self.assertIn("Change no file", first)
            self.assertIn("Still at work: 1", client.call(asks.WAIT, {})[0])
            go.set()
            with mock.patch.object(asks, "WAIT_SECONDS", 20):
                self.assertIn("late", client.call(asks.WAIT, {})[0])
            self.assertIn("you have all results", client.call(asks.WAIT, {})[0])

    def test_what_is_refused(self):
        with self.served(lambda *_: "x", files=("read",)):
            client = self.client()
            for tasks, part in ((None, "Give a list"), ([], "Give a list"), ([task(model="other")], "not in the list"), ([task("  ")], "needs a text"),
                                ([task("x" * (asks.TASK_LIMIT + 1))], "needs a text"), ([task(files="edit")], "only these kinds"), (["x"], "needs a text")):
                text, failed = client.call(asks.GIVE, {"tasks": tasks})
                self.assertTrue(failed, tasks)
                self.assertIn(part, text)
            self.assertIn("at most 8 tasks; 8 are left", client.call(asks.GIVE, {"tasks": [task()] * 9})[0])
            self.assertEqual(self.items, [])
            self.assertFalse(client.call(asks.GIVE, {"tasks": json.dumps(task())})[1])  # a small model: one task, as text
            self.assertIn("7 are left", client.call(asks.GIVE, {"tasks": [task()] * 8})[0])

    def test_at_most_four_at_the_same_time(self):
        now, most, lock = [0], [0], threading.Lock()

        def run(*_):
            with lock:
                now[0] += 1
                most[0] = max(most[0], now[0])
            time.sleep(0.2)
            with lock:
                now[0] -= 1
            return "x"
        with self.served(run):
            self.client().call(asks.GIVE, {"tasks": [task()] * 7})
        self.assertEqual((most[0], len(self.items)), (4, 7))

    def test_a_failure_is_a_result_and_the_end_stops_the_rest(self):
        def run(item, number, abort, seconds, stop):
            if item["question"] == "bad":
                raise nodes.NodeError("it broke")
            abort.wait(30)
            raise nodes.Aborted()
        with mock.patch.object(asks, "WAIT_SECONDS", 0.5), self.served(run):
            text = self.client().call(asks.GIVE, {"tasks": [task("bad"), task("long", files="edit"), task("never")]})[0]
            self.assertIn("no result. it broke", text)
        self.assertEqual([i["status"] for i in self.items], ["failed", "stopped", "stopped"])

    def test_no_place_and_no_time(self):
        def run(item, number, abort, seconds, stop):
            stop.wait(30)
            raise nodes.Aborted()
        with self.served(run, timeout=14):  # 3.5 s stay for the reply
            text = self.client().call(asks.GIVE, {"tasks": [task()]})[0]
            self.assertIn("busy", text)
            self.assertIn("Too little time", self.client_again(2, {"tasks": [task()]}))

    def client_again(self, number, arguments):
        client = self.client()
        client.count = number - 1
        return client.call(asks.GIVE, arguments)[0]

    def test_the_tools_name_the_models_and_the_access(self):
        give, wait = asks.definitions(MODELS, ("read", "edit"))
        self.assertIn("- fake/small (Fake; the fastest)", give["description"])
        fields = give["inputSchema"]["properties"]["tasks"]["items"]["properties"]
        self.assertEqual((fields["model"]["enum"], fields["files"]["enum"]), (["fake/small", "fake"], ["read", "edit"]))
        self.assertFalse(give["annotations"]["readOnlyHint"])
        self.assertNotIn("files", asks.definitions(MODELS, ("none",))[0]["inputSchema"]["properties"]["tasks"]["items"]["properties"])
        short = local_agent.plain(give["inputSchema"])["properties"]["tasks"]["items"]
        self.assertEqual((short["required"], short["properties"]["model"]["enum"]), (["model", "title", "task", "files"], ["fake/small", "fake"]))

    def test_a_local_lead_has_them_beside_its_own_tools(self):
        with self.served(lambda *_: "seen"):
            calls = connections.Calls(self.home, [], True, self.client())
            tools = local_agent.Tools(None, calls, "hello", 60_000)
            self.assertEqual([d["name"] for d in tools.definitions()], [asks.GIVE, asks.WAIT])
            self.assertIn("fake/small", tools.definitions()[0]["description"])
            self.assertIn("seen", tools.call(asks.GIVE, {"tasks": [task()]}))
            again = [("", [{"id": str(n), "name": asks.WAIT, "arguments": {}}], "") for n in range(5)] + [("Done.", [], "")]
            self.assertEqual(local_agent.run(lambda *_: again.pop(0), [], tools, 9000, lambda name: None), "Done.")  # no loop
            self.assertEqual(again, [])


class TurnTests(HomeCase):
    def setUp(self):
        super().setUp()
        tool = self.tmp / "tool.py"
        tool.write_text(TOOL, encoding="utf-8")
        self.eng = self.engine()
        for name in ("lead", "other"):  # Claude's adapter, started as the script
            self.eng.provider_cfg["providers"][name] = {"adapter": "claude", "program": [sys.executable, str(tool)], "concurrency": 1}
        self.chats = Chats(self.eng)
        self.folder = self.tmp / "work"
        self.folder.mkdir()
        self.conv = self.chats.create()["id"]
        patch = mock.patch.object(team, "roster", lambda engine, local: [m for m in MODELS if not local] + [
            {"name": n, "label": n, "note": "", "local": False} for n in ("lead", "lead/opus", "other") if not local])
        patch.start()
        self.addCleanup(patch.stop)

    def in_folder(self, access):
        self.conv = self.chats.create(access=access, folder=str(self.folder))["id"]

    def send(self, *lines, model="lead", **more):
        self.chats.send(self.conv, "\n".join(lines), model, **{"ask": True, **more})
        self.wait_for(lambda: not self.chats.busy(self.conv), 60)
        return self.chats.messages(self.conv)[-1]

    @staticmethod
    def give(*tasks):
        return "GIVE " + json.dumps(list(tasks))

    def test_the_lead_gives_a_task_and_answers(self):
        reply = self.send(self.give(task("ANSWER=four_tries", "fake/small")))
        self.assertEqual(reply["status"], "ok", reply["error"])
        self.assertIn("four tries", reply["text"])
        item = reply["asks"][0]
        self.assertEqual((item["model"], item["title"], item["status"], item["files"], item["text"]), ("fake/small", "A task", "ok", "none", "four tries"))
        self.assertNotIn("started", item)
        self.assertEqual(reply["tools"], [])
        self.assertIs(self.chats.messages(self.conv)[0]["ask"], True)

    def test_tasks_for_the_leads_own_tool_do_not_wait_for_it_and_cannot_pass_work_on(self):
        reply = self.send(self.give(task("GIVE []", "lead/opus"), task("Hello", "lead/opus")))
        self.assertEqual([i["status"] for i in reply["asks"]], ["ok", "ok"])
        self.assertEqual(reply["asks"][0]["text"], "new | chat")
        self.assertIn("not in the list", self.send(self.give(task("Hello", "lead")))["text"])

    def test_a_task_changes_files_and_the_message_is_undone_as_one(self):
        self.in_folder("edit")
        (self.folder / "a.txt").write_text("start\n")
        reply = self.send("WRITE a.txt lead", self.give(task("WRITE a.txt other", "other", files="edit"), task("READ a.txt", "other", files="read")),
                          "WRITE b.txt after")
        self.assertEqual(reply["status"], "ok", reply["error"])
        first, second = reply["asks"]
        self.assertEqual((first["changed"], first["text"]), ([{"path": "a.txt", "kind": "changed"}], "new | edit"))
        self.assertEqual((second["text"], "changed" in second), ("new | read | sees start lead other", False))
        self.assertIn("It changed: a.txt.", reply["text"])
        self.assertEqual([f["path"] for f in reply["changes"]["files"]], ["a.txt", "b.txt"])
        user = self.chats.messages(self.conv)[0]["id"]
        plan = self.chats.undo_plan(self.conv, user, False)
        self.chats.undo(self.conv, user, plan["mark"], False)
        self.assertEqual({p.name: p.read_text() for p in self.folder.iterdir()}, {"a.txt": "start\n"})

    def test_a_task_never_has_more_access_than_the_chat(self):
        self.in_folder("read")
        text = self.send(self.give(task("WRITE a.txt x", "other", files="edit")))["text"]
        self.assertIn("only these kinds of file access: read", text)
        self.assertIn("not in the list", self.send(self.give(task("Hello", "fake")))["text"])  # this tool opens no folder
        self.assertEqual(self.send(self.give(task("Hello", "other")))["asks"][0]["text"], "new | read")

    def test_a_task_gets_the_projects_rules_and_no_memory(self):
        from mehteran import memory, projects
        memory.add(self.home, "The user likes tea")
        project = projects.create(self.home, "Trial", root=str(self.tmp), directory="trial")
        (Path(project["folder"]) / "AGENTS.md").write_text("Write short lines.")
        self.conv = self.chats.create(project=project["id"])["id"]
        self.send(self.give(task("Hello", "other", files="read")))
        prompt = next((self.chats.root / self.conv).rglob("call-1/prompt.txt")).read_text(encoding="utf-8")
        self.assertIn("Write short lines.", prompt)
        self.assertNotIn("tea", prompt)

    def test_a_result_is_shown_while_the_others_work_and_stop_ends_them(self):
        self.in_folder("edit")
        self.chats.send(self.conv, self.give(task("Hello", "other", files="read"), task("WRITE a.txt x\nSLEEP 40", "lead/opus", files="edit")), "lead", ask=True)
        self.wait_for(lambda: (self.folder / "a.txt").exists(), 30)
        first, second = self.chats.state(self.conv)["asks"]
        self.assertEqual((first["status"], first["text"]), ("ok", "new | read"))
        self.assertEqual((second["status"], second["written"]), ("running", 0))
        started = time.time()
        self.chats.cancel(self.conv)
        self.wait_for(lambda: not self.chats.busy(self.conv), 30)
        self.assertLess(time.time() - started, 15)
        reply = self.chats.messages(self.conv)[-1]
        self.assertEqual((reply["status"], reply["asks"][1]["status"]), ("stopped", "stopped"))
        self.assertEqual([f["path"] for f in reply["changes"]["files"]], ["a.txt"])  # it can be undone

    def test_a_failed_task_leaves_the_reply(self):
        reply = self.send(self.give(task("FAIL", "other")))
        self.assertEqual((reply["status"], reply["asks"][0]["status"]), ("ok", "failed"))
        self.assertIn("no result", reply["text"])

    def test_without_a_team_there_are_no_tools_and_the_session_is_not_shared(self):
        self.assertEqual(self.send("TOOLS x")["text"], "new | chat | give_tasks,wait_for_tasks")
        self.assertEqual(self.send("Again")["text"], "resumed | chat")
        self.assertEqual(self.send("TOOLS x", ask=False)["text"], "new | chat")
        self.assertEqual(self.chats.messages(self.conv)[-1]["asks"], [])

    def test_a_retry_keeps_the_choice(self):
        self.send(self.give(task("ANSWER=yes")))
        self.chats.retry(self.conv, "lead")
        self.wait_for(lambda: not self.chats.busy(self.conv), 60)
        self.assertEqual(len(self.chats.messages(self.conv)[-1]["asks"]), 1)
        self.chats.retry(self.conv, "fake")  # it cannot lead: it answers alone
        self.wait_for(lambda: not self.chats.busy(self.conv), 60)
        self.assertEqual((self.chats.messages(self.conv)[-1]["status"], self.chats.messages(self.conv)[-1]["asks"]), ("ok", []))

    def test_the_lead_has_more_time(self):
        seen = {}
        real = nodes.ask_model

        def look(ctx, *args, **more):
            seen[ctx.provider] = ctx.timeout
            return real(ctx, *args, **more)
        with mock.patch.object(nodes, "ask_model", look):
            self.send(self.give(task("Hello", "other")))
        usual = self.eng.provider_cfg["general"].get("timeout", 1200)
        self.assertEqual(seen["lead"], usual * 3)
        self.assertLessEqual(seen["other"], asks.TASK_SECONDS)

    def refused(self, part, model="lead", **more):
        with self.assertRaises(RunError) as raised:
            self.chats.send(self.conv, "Hello", model, ask=True, **more)
        self.assertIn(part, str(raised.exception))

    def test_what_refuses_a_turn_that_leads(self):
        self.refused("cannot lead", model="fake")
        with self.assertRaises(RunError) as raised:
            self.chats._ask_check(self.chats.get(self.conv), "lead", True)
        self.assertIn("scheduled", str(raised.exception))
        with self.assertRaises(RunError):
            self.chats.send(self.conv, "Hello", "lead", ask=True, team_mode=True)
        with mock.patch.object(team, "roster", lambda engine, local: [{"name": "lead", "label": "", "note": "", "local": False}]):
            self.refused("at least two models")


if __name__ == "__main__":
    unittest.main()
