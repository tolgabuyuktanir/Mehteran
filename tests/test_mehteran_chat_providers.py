"""A chat turn in the provider layer: the command of each access level, the tool's own session, the reply as it
arrives, the tools used, a lost session, and the whole conversation for a local model.

The calls go the way mehteran/chat.py makes them: nodes.ask_model(..., chat=...) and the worker process, with the
fake tools. The Antigravity CLI has no fake program: its command and its events (as the real tool printed them) are
checked without a call.
"""

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import uuid
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_fake_ollama import FakeOllama  # noqa: E402
from mehteran_support import FAKE, HomeCase, adapter_cfg, fake_cfg  # noqa: E402
from test_mehteran_providers import FakeLocalServer  # noqa: E402

from mehteran import agents, codex_acp, nodes, ollama, providers, team, toolstream  # noqa: E402
from mehteran.common import calls  # noqa: E402
from mehteran.providers import base  # noqa: E402

PERSONA = "You are a helpful assistant in a chat."


class TurnCase(HomeCase):
    def setUp(self):
        super().setUp()
        self.argv_file, self.cwd_file = self.tmp / "argv.jsonl", self.tmp / "cwd.txt"
        self.conversation = self.home / "conversations" / "c1"
        self.folder = self.tmp / "project"
        self.folder.mkdir()
        self.turns = 0
        env = mock.patch.dict(os.environ, {"MEHTERAN_FAKE_ARGV": str(self.argv_file), "MEHTERAN_FAKE_CWD": str(self.cwd_file),
                                           "MEHTERAN_FAKE_SESSIONS": str(self.tmp / "sessions")})
        env.start()
        self.addCleanup(env.stop)

    def chat(self, access="chat", session="", resume=False, **more) -> dict:
        self.turns += 1
        turn = self.conversation / "turns" / str(self.turns)
        turn.mkdir(parents=True)
        return {"system": PERSONA, "access": access, "folder": str(self.folder) if access != "chat" else "",
                "cwd": str(self.conversation / "work" / "claude"), "session": {"id": session, "resume": resume},
                "stream": str(turn / "stream.txt"), "result": str(turn / "result.json"), **more}

    def ask(self, provider: str, prompt: str, chat: dict, cfg: dict | None = None) -> str:
        cfg = cfg or adapter_cfg()
        turn = Path(chat["stream"]).parent
        ctx = nodes.Ctx(run_dir=self.conversation, node_dir=turn, node_id="chat", config={}, value=lambda ref: "",
                        wrapped=lambda ref: "", provider=provider, provider_cfg=cfg, abort=threading.Event(),
                        timeout=60, attempt=1, log=turn / "log.txt")
        path = turn / "prompt.txt"
        path.write_text(prompt, encoding="utf-8")
        return nodes.ask_model(ctx, path, "turn", chat=chat)

    def inside(self) -> str:
        """The rule path of the chosen folder: from the root of the disk, two slashes; a Windows drive as "//c/..."."""
        path = self.folder.resolve().as_posix()
        if path[1:2] == ":":
            path = "/" + path[0].lower() + path[2:]
        return f"/{path}/**"

    def argv(self, n: int = -1) -> list[str]:
        return json.loads(self.argv_file.read_text(encoding="utf-8").splitlines()[n])

    @staticmethod
    def stream(chat: dict) -> str:
        return Path(chat["stream"]).read_text(encoding="utf-8")

    @staticmethod
    def result(chat: dict) -> dict:
        return json.loads(Path(chat["result"]).read_text(encoding="utf-8"))


class ClaudeTurnTests(TurnCase):
    def test_access_chat_has_no_tools_and_keeps_the_session_in_the_conversations_folder(self):
        session = str(uuid.uuid4())
        chat = self.chat(session=session)
        answer = self.ask("claude/haiku", "TASK:hello Say hello", chat)
        self.assertIn("Fake answer from model haiku for hello", answer)
        argv = self.argv()
        for flag in ("-p", "--safe-mode", "--strict-mcp-config", "--include-partial-messages"):
            self.assertIn(flag, argv)
        self.assertEqual(argv[argv.index("--tools") + 1], "")
        self.assertEqual(argv[argv.index("--system-prompt") + 1], PERSONA)
        self.assertEqual(argv[argv.index("--session-id") + 1], session)
        for flag in ("--no-session-persistence", "--resume", "--bare", "--dangerously-skip-permissions", "--add-dir",
                     "--append-system-prompt"):
            self.assertNotIn(flag, argv)
        self.assertNotIn("bypassPermissions", argv)
        self.assertEqual(Path(self.cwd_file.read_text(encoding="utf-8").strip()).resolve(),
                         (self.conversation / "work" / "claude").resolve())
        self.assertEqual(self.result(chat), {"session": session, "tools": [], "steps": [], "resume_failed": False, "model": "fake"})

    def test_the_reply_arrives_in_pieces_and_clean(self):
        chat = self.chat(session=str(uuid.uuid4()))
        answer = self.ask("claude", "TASK:pieces STREAM=2:0.01", chat)
        shown = self.stream(chat)
        self.assertEqual(" ".join(shown.split()), " ".join(answer.split()), "the deltas, once, and nothing else")
        self.assertNotIn("---", shown)
        self.assertNotIn("· tool", shown)
        self.assertIn("--- claude", (Path(chat["stream"]).parent / "log.txt").read_text(encoding="utf-8"))

    def test_the_next_turn_continues_the_session(self):
        session = str(uuid.uuid4())
        self.ask("claude", "TASK:first", self.chat(session=session))
        chat = self.chat(session=session, resume=True)
        self.ask("claude", "TASK:second", chat)
        argv = self.argv()
        self.assertEqual(argv[argv.index("--resume") + 1], session)
        self.assertNotIn("--session-id", argv)
        self.assertEqual(self.result(chat), {"session": session, "tools": [], "steps": [], "resume_failed": False, "model": "fake"})

    def test_a_session_that_the_tool_does_not_know_is_reported(self):
        chat = self.chat(session=str(uuid.uuid4()), resume=True)
        with self.assertRaises(nodes.NodeError) as caught:
            self.ask("claude", "TASK:lost", chat)
        self.assertIn("No conversation found", str(caught.exception))
        self.assertEqual(self.result(chat), {"session": "", "tools": [], "steps": [], "resume_failed": True})
        self.assertEqual(self.tags(), [], "the model was not called")

    def test_another_failure_is_not_a_lost_session(self):
        session = str(uuid.uuid4())
        self.ask("claude", "TASK:first", self.chat(session=session))
        chat = self.chat(session=session, resume=True)
        with self.assertRaises(nodes.NodeError):
            self.ask("claude", f"TASK:broken FAIL=1:{self.tmp / 'fail'}", chat)
        self.assertEqual(self.result(chat)["resume_failed"], False)

    def test_access_read_uses_the_folder_with_the_users_configuration_and_read_only_tools(self):
        chat = self.chat("read", session=str(uuid.uuid4()))
        self.ask("claude", "TASK:read TOOL=Read DENY=Write TOOL=Read", chat)
        argv = self.argv()
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        self.assertEqual(argv[argv.index("--permission-prompts") + 1], "none")
        start = argv.index("--allowedTools") + 1
        inside = self.inside()  # only the chosen folder, not every path of the computer
        self.assertEqual(argv[start:start + 5], [f"Read({inside})", f"Glob({inside})", f"Grep({inside})", "WebSearch", "WebFetch"])
        self.assertTrue(inside.startswith("//"), "an absolute path in a rule starts with two slashes")
        self.assertTrue(argv[start + 5].startswith("--"), "no tool that edits or runs a command")
        # the settings of the folder itself (hooks, allow rules) are not loaded: only the user's own
        self.assertEqual(argv[argv.index("--setting-sources") + 1], "user")
        # a deny rule wins over an allow rule of the user's settings
        start = argv.index("--disallowedTools") + 1
        self.assertEqual(argv[start:start + 5], ["Edit", "Write", "NotebookEdit", "Bash", "PowerShell"])
        self.assertTrue(argv[start + 5].startswith("--"))
        self.assertEqual(argv[argv.index("--add-dir") + 1], str(self.folder))
        self.assertEqual(argv[argv.index("--append-system-prompt") + 1], PERSONA)
        for flag in ("--safe-mode", "--tools", "--system-prompt", "--strict-mcp-config", "--bare",
                     "--dangerously-skip-permissions", "bypassPermissions", "--no-session-persistence"):
            self.assertNotIn(flag, argv)
        self.assertEqual(Path(self.cwd_file.read_text(encoding="utf-8").strip()).resolve(), self.folder.resolve())
        self.assertEqual(self.result(chat)["tools"], ["Read"], "the refused Write is not a tool that was used")
        self.assertNotIn("tool", self.stream(chat))

    def test_access_edit_accepts_edits_and_refuses_the_shell(self):
        self.ask("claude", "TASK:edit", self.chat("edit", session=str(uuid.uuid4())))
        argv = self.argv()
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "acceptEdits")
        self.assertEqual(argv[argv.index("--permission-prompts") + 1], "none")
        self.assertEqual(argv[argv.index("--setting-sources") + 1], "user")
        self.assertEqual(argv[argv.index("--allowedTools") + 1], f"Read({self.inside()})")
        # a deny rule wins over an allow rule "Bash" of the user's settings; the file tools stay for the folder
        start = argv.index("--disallowedTools") + 1
        self.assertEqual(argv[start:start + 2], ["Bash", "PowerShell"])
        self.assertTrue(argv[start + 2].startswith("--"))
        self.assertNotIn("bypassPermissions", argv)
        self.assertNotIn("--dangerously-skip-permissions", argv)
        # an allow rule "Write" of the user's settings would allow every path: a hook refuses the paths outside
        settings = json.loads(argv[argv.index("--settings") + 1])
        self.assertIs(settings["disableAllHooks"], False)
        [hook] = settings["hooks"]["PreToolUse"]
        self.assertEqual(hook["matcher"], "Write|Edit|MultiEdit|NotebookEdit")
        command = hook["hooks"][0]["command"]
        self.assertIn("folder_guard.py", command)
        self.assertEqual(shlex.split(command)[-1], str(self.folder))  # quoted for a POSIX shell (Windows: "C:\\...")

    def test_the_hook_for_the_changes_of_other_chats(self):
        from mehteran.providers import folder_news
        place = self.tmp / "no'tes"
        argv = providers.ADAPTERS["claude"].chat_argv("", "", Path("out"), {**self.chat("edit"), "news": str(place)})
        command = json.loads(argv[argv.index("--settings") + 1])["hooks"]["PostToolUse"][0]["hooks"][0]["command"]

        def call(**given):
            return subprocess.Popen(shlex.split(command), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True), json.dumps(given)

        def said(process, given):
            out, err = process.communicate(given)
            self.assertEqual((process.returncode, err), (0, ""))
            return json.loads(out)["hookSpecificOutput"] if out else None
        self.assertIsNone(said(*call(tool_name="Read")))  # no note, not even a folder
        folder_news.put(place, "ğ changed")
        self.assertIsNone(said(*call(tool_name="Read", agent_id="helper")))
        self.assertIsNone(said(*(call()[0], "no json")))
        found = [said(*one) for one in [call(tool_name="Read") for _ in range(8)]]  # tool calls that end together
        self.assertEqual([x for x in found if x], [{"hookEventName": "PostToolUse", "additionalContext": "ğ changed"}])

    def test_only_edit_has_the_folder_guard(self):
        for access in ("chat", "read"):
            argv = providers.ADAPTERS["claude"].chat_argv("", "", Path("out"), self.chat(access))
            self.assertNotIn("--settings", argv)

    def test_an_unattended_read_turn_cannot_fetch_a_web_page(self):
        # nobody reads along: a file of the folder could make the model send folder content to an address
        chat = self.chat("read", session=str(uuid.uuid4()), unattended=True)
        self.ask("claude", "TASK:scheduled", chat)
        argv = self.argv()
        inside = self.inside()
        start = argv.index("--allowedTools") + 1
        self.assertEqual(argv[start:start + 5], [f"Read({inside})", f"Glob({inside})", f"Grep({inside})", "WebSearch",
                                                 "--permission-prompts"])
        start = argv.index("--disallowedTools") + 1
        self.assertEqual(argv[start:start + 7], ["Edit", "Write", "NotebookEdit", "Bash", "PowerShell", "WebFetch",
                                                 "--append-system-prompt"])

    def test_a_folder_that_is_missing_stops_the_turn_before_the_tool(self):
        chat = self.chat("read", folder=str(self.tmp / "gone"))
        with self.assertRaises(nodes.NodeError):
            self.ask("claude", "TASK:nofolder", chat)
        self.assertFalse(self.argv_file.exists())

    def test_a_short_reply_about_rate_limits_is_a_reply(self):
        chat = self.chat(session=str(uuid.uuid4()))
        self.assertEqual(self.ask("claude", "ANSWER=rate_limit_reached", chat).strip(), "rate limit reached")
        with self.assertRaises(nodes.QuotaWait, msg="a workflow call keeps its rule"):
            ctx_chat = self.chat()
            turn = Path(ctx_chat["stream"]).parent
            ctx = nodes.Ctx(run_dir=self.conversation, node_dir=turn, node_id="n", config={}, value=lambda ref: "",
                            wrapped=lambda ref: "", provider="claude", provider_cfg=adapter_cfg(),
                            abort=threading.Event(), timeout=60, attempt=1)
            (turn / "prompt.txt").write_text("ANSWER=rate_limit_reached", encoding="utf-8")
            nodes.ask_model(ctx, turn / "prompt.txt", "step")

    def test_a_real_usage_limit_is_still_a_usage_limit(self):
        chat = self.chat(session=str(uuid.uuid4()))
        with self.assertRaises(nodes.QuotaWait) as caught:
            self.ask("claude", f"TASK:limit QUOTA=1:{self.tmp / 'quota'}", chat)
        self.assertGreater(caught.exception.until, 0)
        self.assertEqual(self.result(chat)["resume_failed"], False)

    def test_a_short_prompt_is_not_cut_out_of_the_error(self):
        adapter = providers.ADAPTERS["claude"]
        program = [sys.executable, "-c", "import sys; sys.stdin.read(); sys.stderr.write('token broke'); sys.exit(1)"]
        chat = self.chat()
        with self.assertRaises(base.CallError) as caught:
            base.run(adapter, {"program": program}, "", "", "ok", 30, chat=chat)
        self.assertIn("token broke", str(caught.exception))
        with self.assertRaises(base.CallError) as caught:
            base.run(adapter, {"program": program}, "", "", "ok", 30)
        self.assertIn("ten br", str(caught.exception), "a workflow call cuts its prompt out, as before")

    def test_the_workflow_command_did_not_change(self):
        adapter = providers.ADAPTERS["claude"]
        self.assertEqual(adapter.argv("opus", "high", Path("out")),
                         ["claude", "-p", "--safe-mode", "--tools", "", "--no-session-persistence", "--strict-mcp-config",
                          "--output-format", "stream-json", "--verbose", "--system-prompt", base.SYSTEM_PROMPT,
                          "--model", "opus", "--effort", "high"])
        self.assertEqual(providers.ADAPTERS["antigravity"].argv("", "", Path("out")),
                         ["agy", "--input-format", "stream-json", "--output-format", "stream-json", "--disable-slash-commands"])


class OtherToolTests(TurnCase):
    def test_access_levels_of_each_tool(self):
        with mock.patch.object(codex_acp, "ready", return_value=False):
            levels = {name: adapter.chat_access for name, adapter in providers.ADAPTERS.items()}
        self.assertEqual(levels, {"claude": ("chat", "read", "edit"), "antigravity": ("chat", "read", "edit"),
                                  "codex": ("chat",), "gemini": ("chat",), "ollama": ("chat",), "openai-local": ("chat",)})
        for name in ("ollama", "openai-local"):  # these models have no tools of their own: Mehteran's agent works for them
            self.assertEqual(agents.access({"adapter": name}), ("chat", "read", "edit"))

    def test_codex_keeps_its_flags_and_shows_the_answer_at_the_end(self):
        chat = self.chat()
        answer = self.ask("codex", "TASK:codex", chat)
        self.assertEqual(self.stream(chat), answer)
        self.assertEqual(self.result(chat), {"session": "", "tools": [], "steps": [], "resume_failed": False})
        adapter = providers.ADAPTERS["codex"]
        self.assertEqual(adapter.chat_argv("", "", Path("out"), chat), adapter.argv("", "", Path("out")))

    def test_a_tool_without_file_access_refuses_the_level(self):
        chat = self.chat("read")
        self.assertIsNone(providers.ADAPTERS["gemini"].chat_argv("", "", Path("out"), chat))
        with self.assertRaises(nodes.NodeError):  # codex-acp is not installed in the tests' runtime folder
            self.ask("codex", "TASK:refused", chat)
        self.assertEqual(self.tags(), [])

    def test_a_command_provider_gets_the_prompt_as_it_is(self):
        chat = self.chat()
        answer = self.ask("fake", "TASK:plain ANSWER=rate_limit_reached", chat, fake_cfg())
        self.assertEqual(answer.strip(), "rate limit reached")
        self.assertEqual(self.prompt_of("plain"), "TASK:plain ANSWER=rate_limit_reached")
        self.assertEqual(self.stream(chat), answer)
        self.assertEqual(self.result(chat), {"session": "", "tools": [], "steps": [], "resume_failed": False})

    def test_a_command_providers_usage_limit(self):
        with self.assertRaises(nodes.QuotaWait):
            self.ask("fake", f"TASK:limit QUOTA=1:{self.tmp / 'quota'}", self.chat(), fake_cfg())
        with self.assertRaises(calls.CommandError) as caught:
            calls.call_command("fake", {"command": [*FAKE[:1], "-c", "import sys; sys.stderr.write('token broke'); sys.exit(1)"]},
                               "", "", "ok", 30, chat=True)
        self.assertIn("token broke", str(caught.exception))


class AntigravityTests(unittest.TestCase):
    """The events are the ones Antigravity CLI 1.5.17 printed in a real call (shortened)."""

    ID = "e0882f12-5590-4a30-9882-2bbeb1d89556"

    def setUp(self):
        self.adapter = providers.ADAPTERS["antigravity"]

    def events(self, conversation: str, status: str = "SUCCESS") -> str:
        lines = [{"event": "init", "conversation_id": conversation, "init": {"cwd": "/x", "tools": ["read_file"]}},
                 {"event": "step_update", "step_update": {"step_index": 0, "state": "DONE", "step_type": "user_input"}},
                 {"event": "step_update", "step_update": {"step_index": 2, "state": "ACTIVE", "step_type": "tool",
                                                         "tool_name": "read_file", "tool_info": {"name": "read_file"}}},
                 {"event": "step_update", "step_update": {"step_index": 2, "state": "DONE", "step_type": "tool",
                                                         "tool_name": "read_file", "tool_info": {"name": "read_file"}}},
                 {"event": "step_update", "step_update": {"step_index": 5, "state": "ACTIVE", "step_type": "agent_response",
                                                         "text_delta": "zeytin"}},
                 {"event": "step_update", "step_update": {"step_index": 5, "state": "DONE", "step_type": "agent_response",
                                                         "text_delta": "\n"}},
                 {"event": "result", "result": {"conversation_id": conversation, "status": status,
                                                "response": "zeytin\n" if status == "SUCCESS" else ""}}]
        return "".join(json.dumps(line) + "\n" for line in lines)

    def test_commands(self):
        chat = {"access": "chat", "cwd": "/w", "session": {"id": "", "resume": False}}
        self.assertEqual(self.adapter.chat_argv("m", "low", Path("out"), chat),
                         ["agy", "--input-format", "stream-json", "--output-format", "stream-json",
                          "--disable-slash-commands", "--mode", "plan", "--sandbox", "--model", "m", "--effort", "low"])
        again = {**chat, "session": {"id": self.ID, "resume": True}}
        self.assertEqual(self.adapter.chat_argv("", "", Path("out"), again)[-3:], ["--sandbox", "--conversation", self.ID])
        self.assertIsNone(self.adapter.acp(chat))
        for access in ("read", "edit"):  # over ACP, and never in the user's folder itself
            asked = {**chat, "access": access, "folder": "/project"}
            self.assertIsNone(self.adapter.chat_argv("", "", Path("out"), asked))
            server = self.adapter.acp(asked)
            self.assertEqual((server["argv"], server["mode"], server["apart"]), (["agy", "acp", "--sandbox"], "default", True))
            self.assertIn("/project", server["new"]["_meta"]["antigravity"]["systemPrompt"]["append"])

    def test_the_conversation_id_is_read_and_the_conversation_is_kept(self):
        with mock.patch.object(calls, "delete_conversation") as delete:
            answer, _, info = self.adapter.chat_parse(0, self.events(self.ID), "", Path("out"),
                                                      {"session": {"id": "", "resume": False}})
            self.assertEqual((answer, info), ("zeytin\n", {"session": self.ID, "resume_failed": False}))
            delete.assert_not_called()
            self.adapter.parse(0, self.events(self.ID), "", Path("out"))
            delete.assert_called_once_with(self.ID)  # a workflow call still removes it

    def test_a_lost_conversation(self):
        asked = {"session": {"id": self.ID, "resume": True}}
        other = "11111111-2222-3333-4444-555555555555"
        with mock.patch.object(calls, "delete_conversation") as delete:
            # the tool continued the conversation and then failed (the network, the account): the session is there
            _, _, info = self.adapter.chat_parse(1, self.events(self.ID, "ERROR"), "", Path("out"), asked)
            self.assertEqual(info, {"session": "", "resume_failed": False})
            first = self.events(self.ID, "ERROR").splitlines()[0] + "\n"  # only "init": it ended before a result
            self.assertEqual(self.adapter.chat_parse(1, first, "", Path("out"), asked)[2]["resume_failed"], False)
            delete.assert_not_called()  # a later turn may continue it
            # it ended before it named a conversation, or it started another one: the session is lost
            self.assertEqual(self.adapter.chat_parse(1, "", "boom", Path("out"), asked)[2]["resume_failed"], True)
            _, _, info = self.adapter.chat_parse(1, self.events(other, "ERROR"), "", Path("out"), asked)
            self.assertEqual(info, {"session": "", "resume_failed": True})
            delete.assert_called_once_with(other)
        with mock.patch.object(calls, "delete_conversation") as delete:
            answer, _, info = self.adapter.chat_parse(0, self.events(other), "", Path("out"), asked)
            delete.assert_called_once_with(other)
        self.assertEqual((answer, info), ("", {"session": "", "resume_failed": True}),
                         "an answer of a new conversation has not seen the earlier turns")

    def test_the_conversation_of_a_failed_first_turn_is_removed(self):
        with mock.patch.object(calls, "delete_conversation") as delete:
            _, _, info = self.adapter.chat_parse(1, self.events(self.ID, "ERROR"), "", Path("out"),
                                                 {"session": {"id": "", "resume": False}})
            self.assertEqual(info, {"session": "", "resume_failed": False})
            delete.assert_called_once_with(self.ID)  # no turn will continue it

    def test_text_and_tools_of_its_events(self):
        events = toolstream.ChatEvents()
        text = "".join(events.feed(line) for line in self.events(self.ID).splitlines())
        self.assertEqual((text, events.tools), ("zeytin\n", {"read_file": 1}))


FAKE_AGY = """import json, os, pathlib, time
conversation, store = os.environ["FAKE_AGY_ID"], pathlib.Path(os.environ["FAKE_AGY_STORE"])
print(json.dumps({"event": "init", "conversation_id": conversation}), flush=True)
(store / "conversations").mkdir(parents=True, exist_ok=True)
(store / "conversations" / (conversation + ".db")).write_text("x")
(store / "brain" / conversation).mkdir(parents=True, exist_ok=True)
(store / "started").write_text(conversation)
time.sleep(60)
"""


class AntigravityStopTests(TurnCase):
    """A call that is stopped or runs out of time removes the conversation that Antigravity CLI stored for it (the
    id of its "init" event), after the tool has ended. A fake program stands for the tool: it prints "init", stores
    the conversation's files the way the tool does and waits."""
    ID = AntigravityTests.ID

    def setUp(self):
        super().setUp()
        user = self.tmp / "user"
        self.store = user / ".gemini" / "antigravity-cli"
        # Path.home() of the worker: AGY_DIR is under it
        env = mock.patch.dict(os.environ, {"HOME": str(user), "USERPROFILE": str(user), "FAKE_AGY_ID": self.ID,
                                           "FAKE_AGY_STORE": str(self.store)})
        env.start()
        self.addCleanup(env.stop)
        script = self.tmp / "fake_agy.py"
        script.write_text(FAKE_AGY, encoding="utf-8")
        cfg = adapter_cfg()
        cfg["providers"]["antigravity"] = {**providers.spec("antigravity", {"order": [], "providers": {}}),
                                           "program": [sys.executable, str(script)]}
        self.cfg = cfg

    def stored(self) -> bool:
        return (self.store / "conversations" / f"{self.ID}.db").exists() or (self.store / "brain" / self.ID).exists()

    def call(self, chat: dict, timeout: float = 60, stop: bool = False) -> None:
        turn = Path(chat["stream"]).parent
        abort = threading.Event()
        ctx = nodes.Ctx(run_dir=self.conversation, node_dir=turn, node_id="chat", config={}, value=lambda ref: "",
                        wrapped=lambda ref: "", provider="antigravity", provider_cfg=self.cfg, abort=abort,
                        timeout=timeout, attempt=1, log=turn / "log.txt")
        (turn / "prompt.txt").write_text("hello", encoding="utf-8")
        if stop:
            def stop_when_started():
                for _ in range(300):
                    if (self.store / "started").exists():
                        break
                    abort.wait(0.05)
                abort.set()
            threading.Thread(target=stop_when_started, daemon=True).start()
        nodes.ask_model(ctx, turn / "prompt.txt", "turn", chat=chat)

    @unittest.skipIf(os.name != "posix", "Windows stops the worker at once (taskkill /F): not yet removed there")
    def test_a_stopped_turn_removes_the_conversation_it_started(self):
        with self.assertRaises(nodes.Aborted):
            self.call(self.chat(), stop=True)
        self.assertTrue((self.store / "started").exists(), "the fake tool ran")
        self.assertFalse(self.stored())

    def test_a_stopped_turn_keeps_the_conversation_it_was_asked_to_continue(self):
        with self.assertRaises(nodes.Aborted):
            self.call(self.chat(session=self.ID, resume=True), stop=True)
        self.assertTrue(self.stored(), "an earlier turn's session: the next turn continues it")

    def test_a_call_that_runs_out_of_time_removes_its_conversation(self):
        with self.assertRaises(nodes.NodeError):
            self.call(self.chat(), timeout=3)
        self.assertTrue((self.store / "started").exists(), "the fake tool ran")
        self.assertFalse(self.stored())


class StreamTests(unittest.TestCase):
    def test_claude_events_as_the_tool_prints_them(self):
        def stream(inner, parent=None):
            return json.dumps({"type": "stream_event", "event": inner, "parent_tool_use_id": parent})
        tool = {"type": "tool_use", "id": "toolu_1", "name": "Read", "input": {}, "caller": {"type": "direct"}}
        lines = [json.dumps({"type": "system", "subtype": "init", "session_id": "s"}), "not json",
                 stream({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "Let me "}}),
                 stream({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "look."}}),
                 json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Let me look."}]}}),
                 stream({"type": "content_block_start", "index": 1, "content_block": tool}),
                 stream({"type": "content_block_delta", "index": 1, "delta": {"type": "input_json_delta", "partial_json": "{"}}),
                 json.dumps({"type": "assistant", "message": {"content": [tool]}}),
                 stream({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "inner"}}, "toolu_1"),
                 stream({"type": "content_block_delta", "index": 0, "delta": {"type": "thinking_delta", "thinking": "hm"}}),
                 stream({"type": "content_block_delta", "index": 1, "delta": {"type": "text_delta", "text": "zeytin"}}),
                 json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "zeytin"})]
        events = toolstream.ChatEvents()
        self.assertEqual("".join(events.feed(line) for line in lines), "Let me look.\n\nzeytin")
        self.assertEqual(events.tools, {"Read": 1})

    def test_the_steps_say_what_runs_now_and_how_long_each_took(self):
        def stream(inner):
            return json.dumps({"type": "stream_event", "event": inner})
        tool = {"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {}}
        whole = {**tool, "input": {"command": "npm test -- --token=abcdefghijklmnopqrstuvwx", "description": "Run the tests"}}
        events = toolstream.ChatEvents()
        events.feed(stream({"type": "content_block_start", "index": 0, "content_block": tool}))
        self.assertEqual([(c["name"], c["detail"], c["seconds"]) for c in events.calls], [("Bash", "", None)])
        events.feed(json.dumps({"type": "assistant", "message": {"content": [whole]}}))  # the input is whole only now
        self.assertEqual(events.calls[0]["detail"], "Run the tests")
        self.assertEqual(events.tools, {"Bash": 1}, "the whole message does not count the tool again")
        events.feed(json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "toolu_1", "content": "ok"}]}}))
        self.assertIsInstance(events.calls[0]["seconds"], float)
        # a command without its own words is shown, with a secret hidden; a long one is cut
        self.assertNotIn("abcdefghijklmnop", toolstream.step_detail({"command": "curl -H 'Authorization: Bearer abcdefghijklmnopqrstuvwxyz0123'"}))
        self.assertEqual(toolstream.step_detail({"command": whole["input"]["command"]}), "npm test -- --token=[hidden]")
        self.assertEqual(len(toolstream.step_detail({"file_path": "a" * 500})), toolstream.DETAIL_CHARS)
        # ACP: the call's title, done with its update
        acp_events = toolstream.ChatEvents()
        update = lambda **u: json.dumps({"method": "session/update", "params": {"update": u}})
        acp_events.feed(update(sessionUpdate="tool_call", toolCallId="c1", title="Read docs/status.md", kind="read"))
        acp_events.feed(update(sessionUpdate="tool_call_update", toolCallId="c1", status="completed"))
        self.assertEqual([(c["detail"], c["seconds"] is not None) for c in acp_events.calls], [("Read docs/status.md", True)])
        # only the last steps are kept
        for n in range(toolstream.STEPS_NOTED + 3):
            acp_events.feed(update(sessionUpdate="tool_call", toolCallId=f"x{n}", title=f"step {n}"))
        self.assertEqual(len(acp_events.calls), toolstream.STEPS_NOTED)
        self.assertEqual(acp_events.calls[-1]["detail"], f"step {toolstream.STEPS_NOTED + 2}")

    def test_whole_messages_when_there_are_no_deltas(self):
        events = toolstream.ChatEvents()
        line = json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Hello"},
                                                                         {"type": "tool_use", "name": "Grep"}]}})
        self.assertEqual((events.feed(line), events.tools), ("Hello", {"Grep": 1}))

    def test_a_reasoning_models_notes_are_left_out_of_pieces(self):
        for pieces in (["<think>hidden</think>Hello ", "there"], ["<thi", "nk>hid", "den</th", "ink>Hello", " there"],
                       ["Hello <", "think>x</think>there"], ["Hello ", "there"]):
            thoughts = toolstream.Thoughts()
            text = "".join(thoughts.feed(piece) for piece in pieces) + thoughts.close()
            self.assertEqual(text, "Hello there", pieces)
        thoughts = toolstream.Thoughts()
        self.assertEqual(thoughts.feed("a < b and x <t") + thoughts.close(), "a < b and x <t")


class LocalModelTests(TurnCase):
    MESSAGES = [{"role": "system", "content": PERSONA + "\nFacts: the user likes olives."},
                {"role": "user", "content": "Hello"}, {"role": "assistant", "content": "Hi."},
                {"role": "user", "content": "What do I like?"}]

    def test_ollama_gets_the_whole_conversation(self):
        fake = FakeOllama().start()
        self.addCleanup(fake.stop)
        fake.answer = ["<thi", "nk>hidden</think>Oli", "ves."]
        cfg = adapter_cfg()
        cfg["providers"]["ollama"] = providers.spec("ollama", {"order": [], "providers": {}})
        chat = self.chat(messages=self.MESSAGES)
        with mock.patch.dict(os.environ, {"MEHTERAN_OLLAMA_URL": fake.url}):
            answer = self.ask("ollama/qwen2.5:0.5b", "What do I like?", chat, cfg)
        self.assertEqual(answer, "Olives.")
        sent = [r for r in fake.requests if r["path"] == "/api/chat"][-1]
        self.assertEqual(sent["messages"], self.MESSAGES)
        self.assertEqual(self.stream(chat), "Olives.")
        self.assertEqual(self.result(chat), {"session": "", "tools": [], "steps": [], "resume_failed": False})

    def test_a_lead_on_ollama_gets_the_plan_schema_as_the_answer_format(self):
        fake = FakeOllama().start()
        self.addCleanup(fake.stop)
        fake.answer = ['{"mode": "answer", "answer": "Yes."}']
        cfg = adapter_cfg()
        cfg["providers"]["ollama"] = providers.spec("ollama", {"order": [], "providers": {}})
        with mock.patch.dict(os.environ, {"MEHTERAN_OLLAMA_URL": fake.url}):
            self.ask("ollama/qwen2.5:0.5b", "Plan it.", {**self.chat(messages=self.MESSAGES), "shape": team.PLAN_SCHEMA}, cfg)
            self.ask("ollama/qwen2.5:0.5b", "Hello", self.chat(messages=self.MESSAGES), cfg)
        plan, reply = [r for r in fake.requests if r["path"] == "/api/chat"][-2:]
        self.assertEqual(plan["format"], team.PLAN_SCHEMA)
        self.assertNotIn("format", reply)

    def test_num_ctx_counts_every_message(self):
        fake = FakeOllama().start()
        self.addCleanup(fake.stop)
        long = [self.MESSAGES[0], {"role": "user", "content": "a" * 40_000}, {"role": "assistant", "content": "b" * 40_000},
                {"role": "user", "content": "short"}]
        with mock.patch.dict(os.environ, {"MEHTERAN_OLLAMA_URL": fake.url}), \
                mock.patch.object(ollama, "memory_context", return_value=131072):
            ollama.chat("qwen2.5:0.5b", "short", "", 30, messages=long)
            whole = fake.requests[-1]["options"]["num_ctx"]
            ollama.chat("qwen2.5:0.5b", "short", "", 30)
            one = fake.requests[-1]["options"]["num_ctx"]
        self.assertGreater(whole, 80_000 // ollama.CHARS_PER_TOKEN)
        self.assertGreater(whole, one)

    def test_the_local_server_gets_the_whole_conversation(self):
        fake = FakeLocalServer()
        self.addCleanup(fake.stop)
        cfg = adapter_cfg()
        cfg["providers"]["openai-local"] = providers.spec(
            "openai-local", {"order": [], "providers": {"openai-local": {"url": fake.url, "model": "qwen-local"}}})
        chat = self.chat(messages=self.MESSAGES)
        answer = self.ask("openai-local", "What do I like?", chat, cfg)
        self.assertEqual(answer, "Hello from the local server.")
        self.assertEqual(fake.requests[-1]["messages"], self.MESSAGES)
        self.assertEqual(self.stream(chat), "Hello from the local server.")
        self.assertEqual(self.result(chat), {"session": "", "tools": [], "steps": [], "resume_failed": False})

    def local_server(self, pieces):
        fake = FakeLocalServer()
        self.addCleanup(fake.stop)
        fake.pieces = pieces
        cfg = adapter_cfg()
        cfg["providers"]["openai-local"] = providers.spec(
            "openai-local", {"order": [], "providers": {"openai-local": {"url": fake.url, "model": "qwen-local"}}})
        return cfg

    def test_a_reasoning_models_notes_are_not_in_the_local_servers_answer(self):
        chat = self.chat(messages=self.MESSAGES)
        answer = self.ask("openai-local", "What do I like?", chat, self.local_server(["<thi", "nk>secret notes</think>Oli", "ves."]))
        self.assertEqual((answer, self.stream(chat)), ("Olives.", "Olives."))
        with self.assertRaises(nodes.NodeError) as caught:
            self.ask("openai-local", "What do I like?", self.chat(messages=self.MESSAGES), self.local_server(["<think>only notes</think>"]))
        self.assertIn("empty answer", str(caught.exception))

    def test_a_result_file_that_cannot_be_written_does_not_lose_the_answer(self):
        from mehteran import worker
        chat = self.chat(messages=self.MESSAGES)
        turn = Path(chat["stream"]).parent
        (turn / "prompt.txt").write_text("What do I like?", encoding="utf-8")
        job = {"root": str(self.tmp), "prompt": str(turn / "prompt.txt"), "log": None, "name": "openai-local",
               "cfg": self.local_server(["Olives."]), "chat": chat, "answer": str(turn / "answer.txt"),
               "error": str(turn / "error.txt"), "timeout": 30}
        (turn / "job.json").write_text(json.dumps(job), encoding="utf-8")
        real = os.replace

        def refuse(src, dst):  # Windows, while the server reads result.json
            if str(dst).endswith("result.json"):
                raise PermissionError(13, "Access is denied", str(dst))
            return real(src, dst)

        with mock.patch.object(os, "replace", refuse), mock.patch.object(worker, "_end_with_parent"):
            self.assertEqual(worker.main(str(turn / "job.json")), 0)
        self.assertEqual((turn / "answer.txt").read_text(encoding="utf-8"), "Olives.")
        self.assertFalse((turn / "error.txt").exists())
        # and where the system only needs a moment (Windows), the write waits for it
        refused = []

        def once(src, dst):
            if str(dst).endswith("result.json") and not refused:
                refused.append(dst)
                raise PermissionError(13, "Access is denied", str(dst))
            return real(src, dst)

        with mock.patch.object(os, "replace", once), mock.patch.object(sys, "platform", "win32"):
            worker._write(turn / "result.json", "{}")
        self.assertEqual(((turn / "result.json").read_text(encoding="utf-8"), len(refused)), ("{}", 1))


if __name__ == "__main__":
    unittest.main()


class FolderGuard(unittest.TestCase):
    """folder_guard.py as Claude Code runs it: the tool call on stdin, exit code 2 refuses it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.folder, self.outside = self.tmp / "folder", self.tmp / "outside"
        self.folder.mkdir()
        self.outside.mkdir()
        self.guard = Path(providers.__file__).with_name("folder_guard.py")

    def code(self, call, folder=None) -> int:
        given = call if isinstance(call, str) else json.dumps(call)
        done = subprocess.run([sys.executable, "-I", str(self.guard), str(folder or self.folder)], input=given,
                            capture_output=True, text=True, timeout=30)
        return done.returncode

    def write(self, path, tool="Write", key="file_path") -> int:
        return self.code({"tool_name": tool, "tool_input": {key: str(path)}, "cwd": str(self.folder)})

    def test_a_file_inside_the_folder_passes(self):
        self.assertEqual(self.write(self.folder / "a.txt"), 0)
        self.assertEqual(self.write(self.folder / "sub" / "new" / "b.txt", "Edit"), 0)
        self.assertEqual(self.write("rel.txt"), 0, "a relative path is read from the folder")

    def test_a_file_outside_the_folder_is_refused(self):
        for tool, key in (("Write", "file_path"), ("Edit", "file_path"), ("MultiEdit", "file_path"),
                          ("NotebookEdit", "notebook_path")):
            self.assertEqual(self.write(self.outside / "x.ipynb", tool, key), 2, tool)
        self.assertEqual(self.write("../outside/x.txt"), 2)
        self.assertEqual(self.write(self.tmp / "folder-other" / "x.txt"), 2, "a name that starts the same is not inside")

    def test_a_link_inside_the_folder_that_points_outside_is_refused(self):
        (self.folder / "link").symlink_to(self.outside)
        self.assertEqual(self.write(self.folder / "link" / "x.txt"), 2)

    def test_other_tools_pass_and_an_unreadable_call_is_refused(self):
        self.assertEqual(self.code({"tool_name": "Read", "tool_input": {"file_path": "/etc/hosts"}}), 0)
        self.assertEqual(self.code("not json"), 2)
        self.assertEqual(self.code({"tool_name": "Write", "tool_input": {}}), 2)
