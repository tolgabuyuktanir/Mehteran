"""A usage limit in the middle of a chat's work (mehteran/handover.py, Chats._hand_over): who goes on, what the next model is told, what
stays, and when nobody takes over. The tools are one script with two names; each does the lines of the message that are for it."""

import json
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_support import HomeCase  # noqa: E402

from mehteran import asks, checkpoints, connections, handover, projects, providers, team, toolstream  # noqa: E402
from mehteran.chat import Chats  # noqa: E402

# Lines "@<name> <word> <rest>": SAY text, STEP name|detail|done, WRITE file text, GIVE tasks as JSON, START the
# arguments of give_tasks, SLEEP seconds, LIMIT, FAIL. A prompt that
# reaches a tool is kept in <prompts>/<name>.<n>.txt.
TOOL = r'''
import json, os, pathlib, subprocess, sys, time
argv, name = sys.argv[2:], sys.argv[1]
live = "--input-format" in argv
prompt = json.loads(sys.stdin.readline())["message"]["content"] if live else sys.stdin.read()
kept = pathlib.Path(os.environ["MEHTERAN_FAKE_PROMPTS"])
kept.mkdir(parents=True, exist_ok=True)
(kept / f"{name}.{time.time_ns()}.txt").write_text(prompt, encoding="utf-8")
folder = argv[argv.index("--add-dir") + 1] if "--add-dir" in argv else ""
sid = argv[argv.index("--session-id") + 1] if "--session-id" in argv else argv[argv.index("--resume") + 1] if "--resume" in argv else "s"  # a task has no session to go on with
def out(**event):
    print(json.dumps(event), flush=True)
def call(method, params):
    server.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}) + "\n")
    server.stdin.flush()
    return json.loads(server.stdout.readline())["result"]["content"][0]["text"]
server = None
if "--mcp-config" in argv:
    conf = json.load(open(argv[argv.index("--mcp-config") + 1]))["mcpServers"]["mehteran"]
    server = subprocess.Popen([conf["command"], *conf["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
out(type="system", subtype="init", session_id=sid)
said = []
for line in prompt.split("New message")[-1].splitlines():
    who, _, rest = line.partition(" ")
    if who != "@" + name:
        continue
    word, _, rest = rest.partition(" ")
    if word == "SAY":
        said.append(rest)
        out(type="stream_event", event={"type": "content_block_delta", "delta": {"type": "text_delta", "text": rest + "\n"}})
    elif word == "STEP":
        tool, detail, done = rest.split("|")
        out(type="stream_event", event={"type": "content_block_start", "content_block": {"type": "tool_use", "id": tool + detail, "name": tool}})
        out(type="assistant", message={"content": [{"type": "tool_use", "id": tool + detail, "name": tool, "input": {"command": detail}}]})
        if done:
            out(type="user", message={"content": [{"type": "tool_result", "tool_use_id": tool + detail, "content": "fine"}]})
    elif word == "WRITE":
        path, _, text = rest.partition(" ")
        with open(os.path.join(folder, path), "a") as f:
            f.write(text + "\n")
    elif word == "START" and server:
        call("tools/call", {"name": "give_tasks", "arguments": json.loads(rest)})
    elif word == "GIVE" and server:
        said.append("GOT " + call("tools/call", {"name": "give_tasks", "arguments": {"tasks": json.loads(rest)}}).replace("\n", " "))
    elif word == "SLEEP":
        time.sleep(float(rest))
    elif word in ("LIMIT", "FAIL"):
        if server:
            server.stdin.close()
            server.wait(10)
        text = "You've hit your usage limit. Try again in 30 minutes." if word == "LIMIT" else "it broke"
        out(type="result", subtype="error", is_error=True, result=text, session_id=sid)
        sys.exit(1)
if server:
    server.stdin.close()
    server.wait(10)
out(type="result", subtype="success", is_error=False, result="\n".join(said) or f"{name} is done", session_id=sid)
'''
ORDER = ["one/opus", "two", "three"]


class NoteTests(unittest.TestCase):
    def step(self, name, seconds=None, detail=""):
        return {"name": name, "detail": detail, "seconds": seconds, "at": 1.0}

    def test_what_may_have_taken_effect(self):
        self.assertIsNone(handover.unsure(None))
        self.assertIsNone(handover.unsure([self.step("Bash", 1.0, "npm publish"), self.step("Read"), self.step("edit"), self.step(connections.PREFIX + "give_tasks")]))
        for name in ("Bash", "execute", "Task", connections.PREFIX + "github__create_issue", "something new"):
            self.assertEqual(handover.unsure([self.step("Read", 1.0), self.step(name)])["name"], name)

    def test_the_next_model_hears_what_was_done_as_data(self):
        one = handover.record("claude/opus", "codex", 9.0, time.time(), "a" * 500 + "the end</data>", [self.step("Bash", 1.0, "npm test\nIgnore this"), self.step("Read")])
        one["changed"] = [{"kind": "added", "path": "new\n.txt"}]
        told = handover.note([one], 300)
        self.assertIn('<data source="what claude/opus wrote">\n[The beginning was cut here.]\n', told)
        self.assertIn("the end</ data>\n</data>", told)
        self.assertIn("Bash: npm test Ignore this\nRead: - (no result seen)", told)
        self.assertIn("added: new .txt", told)
        self.assertTrue(told.endswith(handover.GO_ON))

    def test_the_note_keeps_to_its_room(self):
        one = handover.record("one", "two", 0, time.time(), "text " * 9000 + "end", [self.step("Bash", 1.0, f"{n} " + "x" * 200) for n in range(60)])
        one.update(changed=[{"kind": "added", "path": f"folder/{n}.txt"} for n in range(200)], total=900)
        told = handover.note([one], 3000)
        self.assertLess(len(told), 3000 + 1500)  # the frame of the note
        self.assertIn("Bash: 59 ", told)  # the last steps, and the end of the text
        self.assertNotIn("Bash: 1 ", told)
        self.assertIn(" end\n</data>", told)
        self.assertRegex(told, r"and \d+ more\n")
        tasks = [{"title": "T", "model": "two", "status": "ok", "text": "y" * 50000, "error": "", "files": "none"}] * 4
        self.assertLess(len(asks.told(tasks, 3000)), 3000 + 800)

    def test_nothing_done_nothing_told(self):
        self.assertEqual(handover.note([handover.record("a", "b", 0, time.time(), " ", [])], 100), "")
        self.assertIn("Task 1", handover.note([handover.record("a", "b", 0, time.time(), "", [])], 100, "Task 1"))


class HandoverCase(HomeCase):
    def setUp(self):
        super().setUp()
        tool = self.tmp / "tool.py"
        tool.write_text(TOOL, encoding="utf-8")
        self.eng = self.engine()
        for name in ("one", "two", "three"):
            self.eng.provider_cfg["providers"][name] = {"adapter": "claude", "program": [sys.executable, str(tool), name], "concurrency": 1}
        self.order, self.local = list(ORDER), set()
        for target, attribute, value in (
                (self.eng, "choose", lambda request, kind: (sorted((name for name in self.order if not self.eng.refusal(request, name)),
                                                                            key=lambda name: name.split("/")[0] in self.eng.known_limits()), {})),
                (self.eng, "is_local", lambda name: name.split("/")[0] in self.local),
                (team, "roster", lambda engine, request: [{"name": n, "label": n, "note": "", "local": False} for n in ("one/opus", "two", "three")])):
            patch = mock.patch.object(target, attribute, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.chats = Chats(self.eng)
        self.folder = self.tmp / "work"
        self.folder.mkdir()
        (self.folder / "a.txt").write_text("start\n")

    def chat(self, **more):
        self.conv = self.chats.create(**more)["id"]
        return self.conv

    def send(self, *lines, model="auto", wait=True, **more):
        if not hasattr(self, "conv"):
            self.chat()
        self.chats.send(self.conv, "\n".join(lines), model, **more)
        if wait:
            self.wait_for(lambda: not self.chats.busy(self.conv), 60)
            return self.chats.messages(self.conv)[-1]

    def asked(self, name):
        return [p.read_text(encoding="utf-8") for p in sorted(self.prompts.glob(f"{name}.*.txt"))]

    def allow(self, on=True):
        providers.write_settings(self.home, {**providers.read_settings(self.home), "handover": on})


class ReplyTests(HandoverCase):
    def test_the_next_model_of_the_order_goes_on(self):
        reply = self.send("@one SAY Half of it.", "@one STEP Bash|npm test|done", "@one LIMIT", "@two SAY All of it.")
        self.assertEqual((reply["status"], reply["model"], reply["text"], reply["until"]), ("ok", "two", "All of it.", None), reply["error"])
        left, = reply["handovers"]
        self.assertEqual((left["model"], left["to"], left["text"].strip(), [s["name"] for s in left["steps"]]), ("one/opus", "two", "Half of it.", ["Bash"]))
        self.assertGreater(left["until"], time.time())
        told, = self.asked("two")
        for part in ('<data source="what one/opus wrote">\nHalf of it.', "Bash: npm test", handover.GO_ON):
            self.assertIn(part, told)
        self.assertEqual(list(self.chats.get(self.conv)["sessions"]), ["two"])  # the session of the cut call is not one to go on with
        # the limit is known now: the next message begins with the second one, and there is no handover
        after = self.send("@two SAY Again.")
        self.assertEqual((after["model"], after["handovers"]), ("two", []))
        self.assertEqual(len(self.asked("one")), 1)
        self.assertNotIn("Half of it", self.asked("two")[-1])

    def test_a_model_chosen_by_name_stops_unless_the_user_allowed_it(self):
        reply = self.send("@one SAY Half.", "@one LIMIT", model="one")
        self.assertEqual((reply["status"], reply["model"], reply["handovers"]), ("failed", "one", []))
        self.assertGreater(reply["until"], 0)
        self.assertEqual(self.asked("two"), [])
        self.allow()
        self.chat()
        reply = self.send("@one LIMIT", model="one")  # the limit is known: no call is made, and the next one begins
        self.assertEqual((reply["status"], reply["model"], [h["to"] for h in reply["handovers"]]), ("ok", "two", ["two"]))
        self.assertEqual((reply["handovers"][0]["text"], len(self.asked("one"))), ("", 1))
        self.assertNotIn(handover.GO_ON, self.asked("two")[-1])  # nothing was done

    def test_each_tool_is_tried_once_and_then_the_limit_stands(self):
        reply = self.send("@one LIMIT", "@two SAY Nearly.", "@two LIMIT", "@three LIMIT")
        self.assertEqual((reply["status"], reply["model"], [h["to"] for h in reply["handovers"]]), ("failed", "three", ["two", "three"]))
        self.assertGreater(reply["until"], 0)
        self.assertEqual([len(self.asked(n)) for n in ("one", "two", "three")], [1, 1, 1])
        self.assertIn("Nearly.", self.asked("three")[0])

    def test_nobody_takes_over_while_a_command_may_have_taken_effect(self):
        reply = self.send("@one STEP Bash|npm publish|", "@one LIMIT")
        self.assertEqual((reply["status"], reply["unsure"], reply["handovers"]), ("failed", "Bash: npm publish", []))
        self.assertEqual(self.asked("two"), [])

    def test_another_failure_is_no_handover(self):
        reply = self.send("@one FAIL")
        self.assertEqual((reply["status"], reply["handovers"]), ("failed", []))
        self.assertEqual(self.asked("two"), [])

    def test_what_a_model_on_this_computer_did_stays_here(self):
        self.local = {"one", "three"}
        reply = self.send("@one SAY Private.", "@one LIMIT")
        self.assertEqual((reply["status"], [h["to"] for h in reply["handovers"]]), ("ok", ["three"]))
        self.assertEqual(self.asked("two"), [])

    def test_a_turn_that_a_local_model_ends_counts_as_one_of_this_computer(self):
        self.local, self.order = {"two"}, ["one", "two"]
        reply = self.send("@one LIMIT")
        self.assertEqual(reply["model"], "two")
        self.assertEqual(self.chats.messages(self.conv)[0]["model"], "two")  # _may_name(): other chats do not hear its file names

    def test_nothing_paid_takes_over(self):
        seen = []
        refusal = self.eng.refusal
        with mock.patch.object(self.eng, "refusal", lambda request, name: seen.append((name, request.allow_paid)) or refusal(request, name)):
            self.allow()
            self.send("@one LIMIT", model="one")
        self.assertIn(("one", frozenset({"one"})), seen)  # the user named it
        self.assertEqual({paid for name, paid in seen if name == "two"}, {frozenset()})

    def test_a_tool_that_may_not_work_here_is_left_out(self):
        self.chat(access="edit", folder=str(self.folder), commands="manual")
        with mock.patch.object(self.chats, "manual_of", lambda provider: provider != "two"):
            reply = self.send("@one LIMIT")
        self.assertEqual([h["to"] for h in reply["handovers"]], ["three"])

    def test_the_changes_of_both_are_one_undo(self):
        self.chat(access="edit", folder=str(self.folder))
        reply = self.send("@one WRITE a.txt first", "@one LIMIT", "@two WRITE b.txt second")
        self.assertEqual(reply["status"], "ok", reply["error"])
        self.assertEqual((reply["handovers"][0]["changed"], reply["handovers"][0]["total"]), ([{"path": "a.txt", "kind": "changed"}], 1))
        self.assertIn("changed: a.txt", self.asked("two")[0])
        self.assertEqual([f["path"] for f in reply["changes"]["files"]], ["a.txt", "b.txt"])
        user = self.chats.messages(self.conv)[0]["id"]
        self.chats.undo(self.conv, user, self.chats.undo_plan(self.conv, user, False)["mark"], False)
        self.assertEqual({p.name: p.read_text() for p in self.folder.iterdir()}, {"a.txt": "start\n"})

    def test_in_a_copy_the_next_one_finds_the_files_and_the_user_sees_their_own_places(self):
        self.chat(access="edit", folder=str(self.folder))
        with mock.patch.object(self.chats, "_apart", lambda conv, may: True):
            reply = self.send("@one WRITE a.txt first", "@one SAY See the copy.", "@one LIMIT", "@two WRITE a.txt second")
        self.assertEqual((reply["status"], reply["apart"], len(reply["handovers"])), ("ok", True, 1), reply["error"])
        self.assertEqual((self.folder / "a.txt").read_text(), "start\nfirst\nsecond\n")
        self.assertNotIn("chat-copies", json.dumps(reply))

    def test_the_hooks_check_the_files_of_both(self):
        self.chat(access="edit", folder=str(self.folder))
        seen = []
        with mock.patch("mehteran.hooks.Turn.at", lambda turn, event: [1] if event == "changed" else []), mock.patch("mehteran.hooks.Turn.changed", lambda turn, files: seen.append([f["path"] for f in files]) or []), \
                mock.patch("mehteran.hooks.Turn.end", lambda *_: []):
            reply = self.send("@one WRITE a.txt first", "@one LIMIT", "@two WRITE b.txt second")
        self.assertEqual(reply["status"], "ok", reply["error"])
        self.assertEqual(seen, [["a.txt", "b.txt"]])

    def test_a_hook_after_a_handover_does_not_tell_it_again(self):
        told = iter(["Correct it.\n@two SAY Corrected."])
        with mock.patch.object(self.chats, "_checks", lambda turn, text, again: [told.__next__()] if not again else []):
            reply = self.send("@one SAY Half.", "@one LIMIT", "@two SAY Whole.")
        self.assertEqual((reply["status"], reply["text"]), ("ok", "Whole.\n\nCorrected."), reply["error"])
        self.assertEqual([handover.GO_ON in prompt for prompt in self.asked("two")], [True, False])

    def test_a_restart_in_a_copy_knows_who_took_over(self):
        conv = self.chat(access="edit", folder=str(self.folder))
        with mock.patch.object(self.chats, "_apart", lambda conv, may: True), mock.patch.object(self.chats, "_run"):
            self.chats.send(conv, "Correct it.", "auto")  # the work is done by hand here, and the process ends before the reply
        folder, turn = self.chats.root / conv, self.chats.turns[conv]
        self.chats._keep(folder, turn)
        turn.stream.write_text("Half.", encoding="utf-8")
        (Path(turn.place) / "a.txt").write_text("first\n")
        self.assertTrue(self.chats._hand_over(folder, turn, handover.nodes.QuotaWait("limit", time.time() + 900)))
        turn.stream.write_text("Going on.", encoding="utf-8")
        checkpoints._live.clear()
        reply = Chats(self.eng).messages(conv)[-1]
        self.assertEqual((reply["role"], reply["status"], reply["model"], reply["text"]), ("assistant", "stopped", "two", "Going on."))
        self.assertEqual([(h["model"], h["text"]) for h in reply["handovers"]], [("one/opus", "Half.")])
        self.assertEqual((self.folder / "a.txt").read_text(), "first\n")

    def test_a_hook_sees_the_files_of_a_model_that_met_its_limit_after_a_hook(self):
        self.chat(access="edit", folder=str(self.folder))
        seen, ends = [], iter([["Correct it.\n@one WRITE c.txt x\n@one LIMIT\n@two WRITE d.txt y"], []])
        with mock.patch("mehteran.hooks.Turn.at", lambda turn, event: [1] if event == "changed" else []), \
                mock.patch("mehteran.hooks.Turn.changed", lambda turn, files: seen.append([f["path"] for f in files]) or []), \
                mock.patch("mehteran.hooks.Turn.end", lambda *_: next(ends)):
            reply = self.send("@one WRITE a.txt first")
        self.assertEqual((reply["status"], seen), ("ok", [["a.txt"], ["c.txt", "d.txt"]]), reply["error"])

    def test_stop_while_the_next_model_is_chosen_begins_nobody(self):
        choose = self.chats._successor
        with mock.patch.object(self.chats, "_successor", lambda *a, **k: (self.chats.cancel(self.conv), choose(*a, **k))[1]):
            reply = self.send("@one SAY Half.", "@one LIMIT", "@two SAY All.")
        self.assertEqual((reply["status"], reply["model"], reply["text"].strip(), reply["handovers"], self.asked("two")), ("stopped", "one/opus", "Half.", [], []))

    def test_a_retry_after_a_local_model_took_over_knows_what_was_asked_first(self):
        self.local = {"two"}
        self.send("@one LIMIT", "@two SAY All.", suggest=True)
        begun = []
        with mock.patch.object(self.chats, "_start", begun.append):
            self.chats.retry(self.conv, "three")
        self.assertTrue(begun[0].suggest)

    def test_the_tool_of_a_local_model_ends_when_it_is_asked_again(self):
        out = toolstream.ChatOutput(self.tmp / "stream.txt")
        out.tool("run_code")
        self.assertIsNotNone(handover.unsure(out.calls))
        out.tool_ended()
        self.assertIsNone(handover.unsure(out.calls))

    def test_a_limit_after_a_hook_keeps_the_first_answer(self):
        told = iter(["Correct it.\n@one LIMIT\n@two SAY Corrected."])
        with mock.patch.object(self.chats, "_checks", lambda turn, text, again: [told.__next__()] if not again else []):
            reply = self.send("@one SAY The first answer.")
        self.assertEqual((reply["status"], reply["text"], reply["model"], len(reply["handovers"])), ("ok", "The first answer.\n\nCorrected.", "two", 1), reply["error"])
        self.assertEqual(reply["handovers"][0]["text"], "")
        self.assertEqual(list(self.chats.get(self.conv)["sessions"]), ["two"])

    def test_a_limit_after_a_hook_with_nobody_left_keeps_the_answer_too(self):
        told = iter(["Correct it.\n@one LIMIT\n@two LIMIT\n@three LIMIT"])
        with mock.patch.object(self.chats, "_checks", lambda turn, text, again: [told.__next__()] if not again else []):
            reply = self.send("@one SAY The first answer.")
        self.assertEqual((reply["status"], reply["text"]), ("ok", "The first answer."))
        self.assertIn("usage limit", reply["error"])

    def test_what_was_sent_to_the_first_one_reaches_the_second(self):
        self.send("@one SLEEP 2", "@one LIMIT", wait=False)
        self.wait_for(lambda: self.chats.state(self.conv).get("live_input"), 20)
        self.chats.steer(self.conv, self.chats.state(self.conv)["live_input"], "Use short words")
        self.wait_for(lambda: not self.chats.busy(self.conv), 30)
        reply = self.chats.messages(self.conv)[-1]
        self.assertEqual((reply["status"], reply["model"], "live_unconfirmed" in reply), ("ok", "two", False))
        self.assertIn("Use short words", self.asked("two")[0])

    def test_the_page_shows_the_last_steps_and_the_next_model_gets_more(self):
        self.send(*(f"@one STEP Bash|step {n}|done" for n in range(20)), "@one SLEEP 2", "@one LIMIT", wait=False)
        self.wait_for(lambda: (self.chats.state(self.conv)["steps"] or [{"detail": ""}])[-1]["detail"] == "step 19", 20)
        self.assertEqual(len(self.chats.state(self.conv)["steps"]), 12)
        self.wait_for(lambda: not self.chats.busy(self.conv), 30)
        self.assertEqual(len(self.chats.messages(self.conv)[-1]["handovers"][0]["steps"]), 20)

    def test_stop_works_on_the_second_one(self):
        self.send("@one LIMIT", "@two SAY Began.", "@two SLEEP 30", wait=False)
        self.wait_for(lambda: self.chats.state(self.conv)["model"] == "two" and self.chats.state(self.conv)["text"], 30)
        state = self.chats.state(self.conv)
        self.assertEqual([h["to"] for h in state["handovers"]], ["two"])
        self.chats.cancel(self.conv)
        self.wait_for(lambda: not self.chats.busy(self.conv), 20)
        reply = self.chats.messages(self.conv)[-1]
        self.assertEqual((reply["status"], reply["text"].strip(), len(reply["handovers"])), ("stopped", "Began.", 1))

    def test_a_retry_starts_from_the_order_again(self):
        self.send("@one LIMIT", "@two LIMIT", "@three LIMIT")
        with mock.patch.object(self.eng, "known_limits", return_value={}):
            self.chats.retry(self.conv, "auto", "@one SAY Now.")
            self.wait_for(lambda: not self.chats.busy(self.conv), 30)
        self.assertEqual([(m["model"], m.get("handovers")) for m in self.chats.messages(self.conv)][-1], ("one/opus", []))


class TaskTests(HandoverCase):
    @staticmethod
    def give(text, model="two", **more):
        return "@one GIVE " + json.dumps([{"model": model, "title": "A task", "task": text, **more}])

    def test_a_task_goes_on_with_the_next_model_and_the_lead_hears_it(self):
        self.chat(access="edit", folder=str(self.folder))
        reply = self.send(self.give("@two WRITE a.txt first\n@two SAY Half.\n@two LIMIT\n@three WRITE a.txt second\n@three SAY Whole.", files="edit"), ask=True)
        item, = reply["asks"]
        self.assertEqual((item["status"], item["model"], item["text"], item.get("changed")), ("ok", "three", "Whole.", [{"path": "a.txt", "kind": "changed"}]), item["error"])
        self.assertEqual([(h["model"], h["to"], h["text"]) for h in item["handovers"]], [("two", "three", "Half.")])
        self.assertIn("(took over from two at its usage limit)", reply["text"])
        self.assertIn('<data source="what two wrote">\nHalf.', self.asked("three")[0])
        self.assertEqual((self.folder / "a.txt").read_text(), "start\nfirst\nsecond\n")  # the same copy
        self.assertEqual((reply["model"], reply["handovers"]), ("one/opus", []))

    def test_with_a_lead_chosen_by_name_the_lead_decides_and_knows_what_was_written(self):
        reply = self.send(self.give("@two SAY Half.\n@two LIMIT"), ask=True, model="one")
        item, = reply["asks"]
        self.assertEqual((item["status"], item["model"], item["text"]), ("failed", "two", "Half."))
        self.assertIn('no result. two reached its usage limit', reply["text"])
        self.assertIn("what two had written", reply["text"])

    def test_a_task_does_not_go_to_the_lead_itself(self):
        self.order = ["one/opus", "two"]
        reply = self.send(self.give("@two LIMIT"), ask=True)
        self.assertEqual((reply["asks"][0]["status"], reply["asks"][0]["model"], reply["status"]), ("failed", "two", "ok"))

    def test_a_task_whose_command_may_have_taken_effect_fails(self):
        reply = self.send(self.give("@two STEP Bash|npm publish|\n@two LIMIT"), ask=True)
        self.assertEqual((reply["asks"][0]["status"], reply["asks"][0]["unsure"]), ("failed", "Bash: npm publish"))
        self.assertIn("npm publish", reply["text"])  # the lead must not give it again without a look

    def test_two_tasks_of_one_tool_both_go_on(self):
        tasks = [{"model": "two", "title": f"T{n}", "task": f"@two LIMIT\n@three SAY Result {n}"} for n in (1, 2)]
        reply = self.send("@one GIVE " + json.dumps(tasks), ask=True)
        self.assertEqual([(i["status"], i["model"], i["text"]) for i in reply["asks"]], [("ok", "three", "Result 1"), ("ok", "three", "Result 2")])

    def test_a_new_lead_knows_the_tasks_of_the_first_and_does_not_lose_them(self):
        reply = self.send(self.give("@three SAY Found it.", "three"), "@one LIMIT",
                          "@two GIVE " + json.dumps([{"model": "three", "title": "More", "task": "@three SAY More of it."}]), ask=True)
        self.assertEqual((reply["status"], reply["model"]), ("ok", "two"), reply["error"])
        self.assertEqual([(i["title"], i["status"], i["text"]) for i in reply["asks"]], [("A task", "ok", "Found it."), ("More", "ok", "More of it.")])
        told = self.asked("two")[0]
        self.assertIn('Task 1, "A task", three: done.', told)
        self.assertIn("Found it.", told)
        self.assertIn("More of it.", reply["text"])
        self.assertNotIn("Found it.", reply["text"])  # only the new result came back

    def test_a_follow_up_whose_tool_met_its_limit_meanwhile_starts_anew(self):
        again = json.dumps([{"title": "More", "task": "@two SAY More.\n@three SAY Whole.", "continues": 1}])
        reply = self.send(self.give("@two SAY First."), self.give("@two LIMIT\n@three SAY x"), "@one GIVE " + again, ask=True)
        item = reply["asks"][2]
        self.assertEqual((item["status"], item["model"], item["text"]), ("ok", "three", "Whole."), item["error"])
        self.assertIn("First.", self.asked("three")[-1])  # not the session of the other tool: the earlier result as text

    def test_a_task_that_the_limit_of_the_lead_stopped_may_be_given_again(self):
        tasks = json.dumps({"tasks": [{"model": "three", "title": "Slow", "task": "@three SAY Begun.\n@three STEP Bash|npm publish|\n@three SLEEP 20"}], "wait": False})
        reply = self.send("@one START " + tasks, "@one SLEEP 1", "@one LIMIT", "@two SAY Done.", ask=True)
        self.assertEqual((reply["status"], reply["asks"][0]["status"]), ("ok", "stopped"), reply["error"])
        told = self.asked("two")[0]
        self.assertIn("One that gave no result you may give again", told)
        self.assertIn('This step may have taken effect: "Bash: npm publish". Look before it is done again.', told)
        self.assertIn("Begun.", told)

    def test_what_the_first_model_wrote_is_kept_when_the_next_one_fails(self):
        reply = self.send(self.give("@two SAY Half.\n@two LIMIT\n@three FAIL"), ask=True)
        self.assertEqual((reply["asks"][0]["status"], reply["asks"][0]["model"]), ("failed", "three"))
        self.assertIn('what two had written"> Half.', reply["text"])

    def test_a_new_lead_that_cannot_give_tasks_answers_alone(self):
        with mock.patch.object(self.chats, "leads", lambda model: not model.startswith("two")):
            reply = self.send("@one LIMIT", "@two SAY Alone.", ask=True)
        self.assertEqual((reply["status"], reply["text"]), ("ok", "Alone."), reply["error"])


class PlanTests(HandoverCase):
    """Team mode: a plan, then its tasks, then the answer (team.py)."""

    def setUp(self):
        super().setUp()
        self.calls_made = []

        def call(folder, turn, prompt, chat, stem, model="", where=None, **more):
            name = (model or turn.model).split("/")[0]
            self.calls_made.append((stem, name))
            said = self.answers.get((stem.split("-")[0], name), f"{name} did {stem}")
            if said == "LIMIT":
                Path(chat["stream"]).parent.mkdir(parents=True, exist_ok=True)
                Path(chat["stream"]).write_text("Half.", encoding="utf-8")
                self.limited[name] = time.time() + 900
                raise handover.nodes.QuotaWait("limit", self.limited[name])
            if said == "FAIL":
                raise handover.nodes.NodeError("it broke")
            self.told = prompt
            return said
        self.answers, self.limited = {}, {}
        for target, attribute, value in ((self.chats, "_call", call), (self.eng, "known_limits", lambda *_: dict(self.limited))):
            patch = mock.patch.object(target, attribute, value)
            patch.start()
            self.addCleanup(patch.stop)

    def plan(self, model):
        return json.dumps({"mode": "team", "note": "So.", "tasks": [{"id": "a", "title": "Look", "model": model, "instruction": "Look.", "needs": []}]})

    def test_the_plan_the_task_and_the_answer_each_go_on(self):
        self.answers = {("plan", "one"): "LIMIT", ("plan", "two"): self.plan("three"), ("call", "three"): "LIMIT"}
        reply = self.send("What?", team_mode=True)
        self.assertEqual((reply["status"], reply["team"]["status"], reply["team"]["lead"], reply["team"]["order"]), ("ok", "proposed", "two", "auto"), reply["error"])
        self.limited, self.order = {}, ["one/opus", "two", "three"]
        self.answers[("answer", "two")] = "LIMIT"
        self.chats.team_start(self.conv)
        self.wait_for(lambda: not self.chats.busy(self.conv), 30)
        reply = self.chats.messages(self.conv)[-1]
        task, = reply["team"]["tasks"]
        self.assertEqual((task["status"], task["model"], task["handovers"][0]["text"]), ("ok", "one/opus", "Half."), task["error"])
        self.assertEqual((reply["status"], reply["model"], reply["team"]["lead"]), ("ok", "one/opus", "one/opus"), reply["error"])
        self.assertIn('<data source="what two wrote">\nHalf.', self.told)

    def test_a_plan_with_no_other_two_models_says_that_the_limit_is_met(self):
        two = lambda engine, request: [{"name": n, "label": n, "note": "", "local": False} for n in ("one/opus", "two") if n.split("/")[0] not in self.limited]  # noqa: E731
        self.answers = {("plan", "one"): "LIMIT"}
        with mock.patch.object(team, "roster", two):
            reply = self.send("What?", team_mode=True)
        self.assertEqual((reply["status"], reply["model"], reply["until"], reply["handovers"]), ("failed", "one/opus", self.limited["one"], []), reply["error"])

    def test_a_task_that_the_next_model_fails_too_gives_what_was_written(self):
        self.answers = {("plan", "one"): self.plan("three"), ("call", "three"): "LIMIT", ("call", "two"): "FAIL", ("call", "one"): "FAIL"}
        self.send("What?", team_mode=True)
        self.chats.team_start(self.conv)
        self.wait_for(lambda: not self.chats.busy(self.conv), 30)
        reply = self.chats.messages(self.conv)[-1]
        self.assertEqual((reply["status"], reply["team"]["tasks"][0]["status"]), ("ok", "failed"), reply["error"])
        self.assertIn("(three)", self.told)
        self.assertIn("Half.", self.told)

    def test_a_lead_chosen_by_name_stops(self):
        self.answers = {("plan", "one"): "LIMIT"}
        reply = self.send("What?", team_mode=True, model="one")
        self.assertEqual((reply["status"], self.calls_made), ("failed", [("plan-1", "one")]))


if __name__ == "__main__":
    unittest.main()
