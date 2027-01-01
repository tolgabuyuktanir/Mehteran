"""The tools of a local model: the files of the chat's folder (folder_tools.py), the loop (local_agent.py), and whole chat turns
of a fake Ollama and a fake OpenAI-compatible server through the worker."""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

from mehteran import connections, folder_tools, local_agent, memory, ollama, providers
from mehteran.chat import Chats
from mehteran.engine import Engine, RunError
from mehteran.folder_tools import Files
from tests import mehteran_mcp_fake as fake
from tests.mehteran_fake_ollama import FakeOllama
from tests.mehteran_support import HomeCase, adapter_cfg
from tests.test_mehteran_providers import FakeLocalServer


def asks(name: str, **arguments) -> dict:
    """What Ollama streams when the model asks for a tool."""
    return {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "function": {"name": name, "arguments": arguments}}]}


class FileCase(HomeCase):
    def setUp(self):
        super().setUp()
        self.folder = (self.tmp / "work").resolve()
        (self.folder / "src").mkdir(parents=True)
        (self.folder / "a.txt").write_text("one\ntwo\nTHREE ş\n", encoding="utf-8")
        (self.folder / "src/b.py").write_text("x = 1\nx = 1\n", encoding="utf-8")
        (self.tmp / "secret.txt").write_text("secret", encoding="utf-8")
        self.files = Files(str(self.folder), True, 1000)

    def ok(self, name, **given):
        text, failed = self.files.call(name, given)
        self.assertFalse(failed, text)
        return text

    def refused(self, part, name, **given):
        text, failed = self.files.call(name, given)
        self.assertTrue(failed, text)
        self.assertIn(part, text)


class FilesTests(FileCase):
    def test_list_search_and_read(self):
        (self.folder / ".git").mkdir()
        (self.folder / ".git/config").write_text("two")
        (self.folder / "bin.dat").write_bytes(b"two\0two")
        self.assertEqual(self.ok("list_files").splitlines(), ["a.txt", "bin.dat", "src/b.py"])
        self.assertEqual(self.ok("list_files", path="src"), "src/b.py")
        self.assertEqual(self.ok("search_files", text="TWO"), "a.txt:2: two")
        self.assertEqual(self.ok("search_files", text="x =", path="src/b.py").count("src/b.py:"), 2)
        self.assertEqual(self.ok("search_files", text="nowhere"), "Nothing was found.")
        self.assertEqual(self.ok("read_file", path="a.txt"), "one\ntwo\nTHREE ş\n")
        self.assertEqual(self.ok("read_file", path="a.txt", start=2, lines=1), "two\n\n[Lines 2 to 2 of 3. Call read_file with start=3 for the next ones.]")
        self.assertEqual(self.ok("read_file", path=str(self.folder / "a.txt"), start="3"), "THREE ş\n\n[Lines 3 to 3 of 3.]")
        self.refused("not a text file", "read_file", path="bin.dat")
        self.refused("no such file", "read_file", path="c.txt")
        self.refused("needs path", "read_file")

    def test_a_long_file_comes_in_parts(self):
        (self.folder / "long.txt").write_text("".join(f"line {n}\n" for n in range(1, 501)))
        first = self.ok("read_file", path="long.txt")
        self.assertLess(len(first), 1200)
        start = int(first.rpartition("start=")[2].split()[0])
        self.assertTrue(self.ok("read_file", path="long.txt", start=start).startswith(f"line {start}\n"))
        self.refused("Read all of it", "write_file", path="long.txt", content="short")
        (self.folder / "one-line.txt").write_text("y" * 5000)
        self.assertLess(len(self.ok("read_file", path="one-line.txt")), 1200)

    def test_nothing_outside_the_folder(self):
        (self.folder / "link.txt").symlink_to(self.tmp / "secret.txt")
        (self.folder / "out").symlink_to(self.tmp)
        for path in ("../secret.txt", str(self.tmp / "secret.txt"), "link.txt", "out/secret.txt", "src/../../secret.txt"):
            self.refused("outside", "read_file", path=path)
            self.refused("outside", "write_file", path=path, content="x")
            self.refused("outside", "edit_file", path=path, old_text="secret", new_text="x")
        self.refused("inside", "read_file", path="~/.ssh/config")
        self.refused("outside", "list_files", path="..")
        self.refused("outside", "write_file", path="out/new.txt", content="x")
        self.assertNotIn("secret", self.ok("search_files", text="secret"))
        self.assertEqual((self.tmp / "secret.txt").read_text(), "secret")
        self.assertFalse((self.tmp / "new.txt").exists())

    def test_edit_and_write(self):
        self.ok("edit_file", path="a.txt", old_text="two", new_text="2")
        self.assertEqual((self.folder / "a.txt").read_text(encoding="utf-8"), "one\n2\nTHREE ş\n")
        self.refused("2 times", "edit_file", path="src/b.py", old_text="x = 1", new_text="x = 2")
        self.refused("0 times", "edit_file", path="src/b.py", old_text="", new_text="x")
        self.refused("Read all of it", "write_file", path="src/b.py", content="y = 1\n")
        self.ok("read_file", path="src/b.py")
        os.chmod(self.folder / "src/b.py", 0o755)
        self.ok("write_file", path="src/b.py", content="y = 1\n")
        self.assertEqual((self.folder / "src/b.py").read_text(), "y = 1\n")
        if os.name == "posix":
            self.assertEqual((self.folder / "src/b.py").stat().st_mode & 0o777, 0o755)
        self.assertIn("Made docs/notes/new.md (1 lines)", self.ok("write_file", path="docs/notes/new.md", content="# New\n"))
        self.assertEqual(sorted(p.name for p in (self.folder / "docs/notes").iterdir()), ["new.md"], "no temporary file stays")

    def test_windows_line_ends_stay(self):
        (self.folder / "w.txt").write_bytes(b"a\r\nb\r\nc\r\n")
        self.ok("edit_file", path="w.txt", old_text="a\nb", new_text="a\nB")
        self.assertEqual((self.folder / "w.txt").read_bytes(), b"a\r\nB\r\nc\r\n")
        self.assertEqual(self.ok("read_file", path="w.txt"), "a\nB\nc\n")
        self.ok("write_file", path="w.txt", content="x\ny\n")
        self.assertEqual((self.folder / "w.txt").read_bytes(), b"x\r\ny\r\n")

    def test_what_the_undo_would_not_see_and_documents_are_not_written(self):
        for path in (".git/hooks/pre-commit", "node_modules/x/index.js", ".venv/a.py"):
            self.refused("cannot be changed", "write_file", path=path, content="x")
        self.refused("Only text files", "write_file", path="report.docx", content="x")
        self.assertFalse((self.folder / ".git").exists())

    def test_with_read_there_is_no_tool_that_writes(self):
        files = Files(str(self.folder), False, 1000)
        self.assertEqual([t["name"] for t in files.listing()], ["list_files", "search_files", "read_file"])
        self.assertEqual(files.call("write_file", {"path": "n.txt", "content": "x"}), ("This chat has no such tool.", True))
        self.assertFalse((self.folder / "n.txt").exists())

    def test_the_model_is_told_the_names(self):
        text = folder_tools.system("read", str(self.folder), 1000)
        self.assertIn("a.txt\nsrc/b.py", text)
        self.assertIn("cannot change", text)
        for n in range(200):
            (self.folder / f"file-{n}.txt").write_text("")
        self.assertIn("There are more", folder_tools.system("edit", str(self.folder), 500))


class FakeCalls:
    def own_tools(self):
        return []

    def has(self, name):
        return name in self.tools

    def __init__(self, count: int) -> None:
        self.tools = {f"hub__tool_{n}": None for n in range(count)} | {"hub__list_issues": None, "wiki__read_page": None}
        self.asked = []

    def listing(self):
        return [{"name": name, "description": f"[Hub] {name} " + "words " * 40, "inputSchema": {"type": "object", "properties": {}}} for name in self.tools]

    def call(self, name, arguments):
        self.asked.append((name, arguments))
        return "x" * 100_000, False


class LoopTests(unittest.TestCase):
    def run_with(self, steps, tools=None, chars=30_000):
        sent, used = [], []

        def ask(messages, given):
            sent.append((messages, [t["name"] for t in given]))
            return steps[min(len(sent), len(steps)) - 1]
        answer = local_agent.run(ask, [{"role": "system", "content": "s"}, {"role": "user", "content": "q"}],
                                 tools or local_agent.Tools(None, FakeCalls(0), "q", 48_000), chars, used.append)
        return answer, sent, used

    def test_the_results_go_back_and_the_last_text_is_the_answer(self):
        call = {"id": "1", "name": "hub__list_issues", "arguments": {"a": 1}}
        answer, sent, used = self.run_with([("I look.", [call], "notes"), ("Two issues.", [], "")])
        self.assertEqual((answer, used), ("Two issues.", ["hub__list_issues"]))
        self.assertEqual([m["role"] for m in sent[1][0]], ["system", "user", "assistant", "tool"])
        self.assertEqual((sent[1][0][2]["thinking"], sent[1][0][3]["id"]), ("notes", "1"))
        self.assertLess(len(sent[1][0][3]["content"]), 10_000)

    def test_news_come_with_the_result_of_a_call(self):
        sent, news = [], ["b.txt changed", ""]
        steps = [("", [{"id": str(n), "name": "hub__list_issues", "arguments": {"n": n}}], "") for n in range(2)] + [("end", [], "")]

        def ask(messages, given):
            sent.append(list(messages))
            return steps[len(sent) - 1]
        local_agent.run(ask, [{"role": "user", "content": "q"}], local_agent.Tools(None, FakeCalls(0), "q", 48_000), 30_000, lambda name: None, lambda: news.pop(0))
        self.assertEqual([m["content"].endswith("\n\nb.txt changed") for m in sent[2] if m["role"] == "tool"], [True, False])

    def test_an_empty_answer_is_asked_for_once(self):
        self.assertEqual(self.run_with([("", [], ""), ("Here.", [], "")])[0], "Here.")
        answer, sent, _ = self.run_with([("", [], "")])
        self.assertEqual((answer, len(sent)), ("", 2))

    def test_the_same_call_again_and_again_ends_the_tools(self):
        call = {"id": "1", "name": "hub__list_issues", "arguments": {}}
        answer, sent, used = self.run_with([("", [call], "")] * 3 + [("Done.", [call], "")])
        self.assertEqual((answer, len(used)), ("Done.", 3))
        self.assertEqual(sent[-1][1], [])

    def test_the_number_of_steps_has_an_end(self):
        n = iter(range(1000))

        def ask(messages, given):
            return "end" if not given else "", [{"id": "1", "name": "hub__list_issues", "arguments": {"n": next(n)}}], ""
        used = []
        self.assertEqual(local_agent.run(ask, [{"role": "user", "content": "q"}], local_agent.Tools(None, FakeCalls(0), "q", 48_000), 9000, used.append), "end")
        self.assertEqual(len(used), local_agent.MAX_STEPS)

    def test_bad_calls_get_a_reason(self):
        tools = local_agent.Tools(None, FakeCalls(0), "q", 48_000)
        self.assertIn("not a JSON object", tools.call("hub__list_issues", None))
        self.assertIn("Your tools: hub__list_issues", tools.call("rm", {}))

    def test_old_results_give_way_first(self):
        call = {"id": "1", "name": "t", "arguments": {"content": "w" * 3000}}
        messages = [{"role": "system", "content": "s" * 100}]
        for n in range(3):
            messages += [{"role": "assistant", "content": "", "calls": [call]}, {"role": "tool", "name": "t", "id": "1", "content": str(n) * 3000}]
        out = local_agent.fit(messages, 10_000)
        self.assertEqual([len(m["content"]) for m in out if m["role"] == "tool"][1:], [3000, 3000])
        self.assertEqual(out[2]["content"], local_agent.LEFT_OUT)
        self.assertEqual(messages[2]["content"], "0" * 3000, "the messages themselves stay")
        self.assertEqual(local_agent.fit(messages, 100_000), messages)

    def test_many_tools_are_found_by_words(self):
        calls = FakeCalls(150)
        tools = local_agent.Tools(None, calls, "Show me the open issues", 48_000)
        names = [t["name"] for t in tools.definitions()]
        self.assertEqual((names[-1], "hub__list_issues" in names, "wiki__read_page" in names), ("find_tools", True, False))
        self.assertLess(len(json.dumps(tools.definitions())), 14_000)
        self.assertIn("wiki__read_page:", tools.call("find_tools", {"words": "wiki page"}))
        self.assertIn("wiki__read_page", [t["name"] for t in tools.definitions()])
        self.assertLess(len(json.dumps(tools.definitions())), 14_000)
        self.assertIn("Nothing fits", tools.call("find_tools", {"words": "zzz"}))
        few = local_agent.Tools(None, FakeCalls(0), "", 48_000)
        self.assertNotIn("find_tools", [t["name"] for t in few.definitions()])

    def test_a_schema_becomes_plain(self):
        given = {"type": "object", "$defs": {"S": {"type": "string", "enum": ["a"]}}, "required": ["s", "gone"], "additionalProperties": False, "properties": {
            "s": {"$ref": "#/$defs/S"}, "n": {"anyOf": [{"type": "null"}, {"type": "integer"}], "description": "how many"},
            "l": {"type": ["array", "null"], "items": True}, "r": {"$ref": "#"}}}
        out = local_agent.plain(given)
        self.assertEqual(out["required"], ["s"])
        self.assertEqual(out["properties"]["s"], {"type": "string", "enum": ["a"]})
        self.assertEqual(out["properties"]["n"], {"type": "integer", "description": "how many"})
        self.assertEqual(out["properties"]["l"], {"type": "array", "items": {"type": "string"}})
        self.assertEqual(out["properties"]["r"]["type"], "object", "a schema that names itself ends")
        self.assertEqual(local_agent.plain(None), {"type": "string"})
        wide = {"type": "object", "properties": {f"p{n}": {"$ref": "#"} for n in range(100)}}
        self.assertLess(len(json.dumps(local_agent.plain(wide))), 40_000, "and stays small")


class ChatTests(FileCase):
    """Whole turns: the chat, the worker's process, a fake local server."""

    def setUp(self):
        super().setUp()
        self.ollama = FakeOllama().start()
        self.addCleanup(self.ollama.stop)
        self.ollama.models = {"plain:1b": 1, "qwen:7b": 1}
        self.ollama.capabilities = {"plain:1b": ["completion"], "qwen:7b": ["completion", "tools"]}
        self.ollama.answer = ["Done."]
        # num_ctx in the tests is not that of the computer's memory (the worker gets it from this process)
        room = mock.patch.object(ollama, "memory_context", return_value=32768)
        room.start()
        self.addCleanup(room.stop)
        env = mock.patch.dict(os.environ, {"MEHTERAN_OLLAMA_URL": self.ollama.url})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(providers.forget_status)
        providers.forget_status()
        cfg = adapter_cfg()
        cfg["providers"]["ollama"] = providers.spec("ollama", {"order": [], "providers": {}})
        self.server = FakeLocalServer()
        self.addCleanup(self.server.stop)
        cfg["providers"]["openai-local"] = providers.spec("openai-local", {"order": [], "providers": {"openai-local": {"url": self.server.url, "model": "m"}}})
        self.chats = Chats(Engine(self.home, cfg))

    def say(self, conv, model="ollama/qwen:7b", **more):
        self.chats.send(conv["id"], "hello", model, **more)
        self.wait_for(lambda: not self.chats.busy(conv["id"]), 60)
        return self.chats.messages(conv["id"])[-1]

    def sent(self):
        return [r for r in self.ollama.requests if r["path"] == "/api/chat"]

    def notes(self):
        return connections.add(self.home, server=json.dumps({"mcpServers": {"Notes": {"command": sys.executable, "args": [fake.__file__, str(self.home / "mcp.log")]}}}))

    def test_a_model_changes_a_file_and_the_change_can_be_undone(self):
        self.ollama.steps = [asks("read_file", path="a.txt"), {**asks("edit_file", path="a.txt", old_text="two", new_text="2"), "content": "I change it."}]
        conv = self.chats.create(access="edit", folder=str(self.folder))
        reply = self.say(conv)
        self.assertEqual((reply["status"], reply["text"], reply["tools"]), ("ok", "Done.", ["read_file", "edit_file"]), reply["error"])
        self.assertEqual([f["path"] for f in reply["changes"]["files"]], ["a.txt"])
        first, _, last = self.sent()
        self.assertEqual({r["options"]["num_ctx"] for r in self.sent()}, {16384}, "one size: Ollama loads the model once")
        self.assertIn("src/b.py", first["messages"][0]["content"])
        self.assertEqual([t["function"]["name"] for t in first["tools"]], [t["name"] for t in folder_tools.READ + folder_tools.EDIT])
        self.assertEqual(last["messages"][3], {"role": "tool", "content": "one\ntwo\nTHREE ş\n", "tool_name": "read_file"})
        self.assertEqual(last["messages"][2]["tool_calls"][0]["function"], {"name": "read_file", "arguments": {"path": "a.txt"}})
        message = reply["changes"]["message"]
        self.chats.undo(conv["id"], message, self.chats.undo_plan(conv["id"], message, False)["mark"], False)
        self.assertIn("two", (self.folder / "a.txt").read_text(encoding="utf-8"))

    def test_a_connection_and_what_the_model_then_knows(self):
        self.notes()
        memory.add(self.home, "Only for local models", source="user", local=True)
        self.ollama.steps = [asks("notes__notes_read"), asks("notes__notes_write", text="x")]
        reply = self.say(self.chats.create())
        self.assertEqual((reply["status"], reply["tools"]), ("ok", ["Notes: notes_read", "notes__notes_write"]), reply["error"])
        first, second, last = self.sent()
        self.assertEqual([t["function"]["name"] for t in first["tools"]], ["notes__notes_read"], "writing is not switched on")
        self.assertIn("notes_read {}", second["messages"][-1]["content"])
        self.assertIn("no such tool", last["messages"][-1]["content"])
        self.assertIn("connected these services", first["messages"][0]["content"])
        self.assertNotIn("Only for local models", json.dumps(first), "a tool could send it on")
        self.ollama.requests.clear()
        self.say(self.chats.create(privacy="local"))
        self.assertNotIn("tools", self.sent()[0])
        self.assertIn("Only for local models", json.dumps(self.sent()[0]))

    def test_a_model_without_tools_only_chats(self):
        self.notes()
        reply = self.say(self.chats.create(), "ollama/plain:1b")
        self.assertEqual((reply["status"], "tools" in self.sent()[0]), ("ok", False))
        conv = self.chats.create(access="read", folder=str(self.folder))
        with self.assertRaises(RunError) as raised:
            self.chats.send(conv["id"], "hello", "ollama/plain:1b")
        self.assertIn("cannot use tools", str(raised.exception))

    def test_automatic_takes_a_model_that_can(self):
        self.ollama.models = {"bge:1b": 1, **self.ollama.models}
        self.ollama.capabilities["bge:1b"] = ["embedding"]
        self.assertEqual(providers.ADAPTERS["ollama"].list_models(), ["qwen:7b", "plain:1b"])
        self.assertEqual(providers.ADAPTERS["ollama"].without_tools(), ["bge:1b", "plain:1b"])
        self.chats.engine.tool_states = lambda: {"ollama": providers.status("ollama", True)}
        self.assertEqual(self.chats._model("auto:local", False, False, "edit"), "ollama/qwen:7b")

    def test_a_schedule_only_reads_and_has_no_connection_next_to_a_folder(self):
        self.notes()
        self.say(self.chats.create(access="read", folder=str(self.folder)), unattended=True)
        self.assertEqual([t["function"]["name"] for t in self.sent()[0]["tools"]], [t["name"] for t in folder_tools.READ])

    def test_a_local_server_gets_the_calls_in_its_own_form(self):
        call = {"tool_calls": [{"index": 0, "id": "c9", "function": {"name": "read_file", "arguments": ""}}]}
        self.server.deltas = [[call, *({"tool_calls": [{"index": 0, "function": {"arguments": part}}]} for part in ('{"pa', 'th": "a.txt"}'))]]
        reply = self.say(self.chats.create(access="read", folder=str(self.folder)), "openai-local/m")
        self.assertEqual((reply["text"], reply["tools"]), ("Hello from the local server.", ["read_file"]), reply["error"])
        asked, result = self.server.requests[-1]["messages"][-2:]
        self.assertEqual(asked["tool_calls"], [{"id": "c9", "type": "function", "function": {"name": "read_file", "arguments": '{"path": "a.txt"}'}}])
        self.assertEqual((result["role"], result["tool_call_id"], result["content"][:3]), ("tool", "c9", "one"))

    def test_an_ollama_that_does_not_say_is_tried(self):
        self.ollama.capabilities = {}
        self.assertTrue(ollama.can_use_tools("qwen:7b"))
        self.assertEqual(providers.ADAPTERS["ollama"].without_tools(), [])


if __name__ == "__main__":
    unittest.main()
