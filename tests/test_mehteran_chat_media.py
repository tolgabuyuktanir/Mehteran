"""Pictures in a chat (chat_media.py): the calls through files, the limits, a drawing that takes longer than a call, the end of the turn, and the
turn that has the tools.

Nothing is drawn: images.make, or the program under it, is a stand-in."""

import json
import sys
import threading
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, adapter_cfg, ready_tools  # noqa: E402
from test_mehteran_pictures import png  # noqa: E402

from mehteran import artifacts, asks, chat_code, chat_media, connections, hooks, imagegen, images, local_agent, localtools, nodes, ollama, pycode  # noqa: E402
from mehteran.chat import Chats  # noqa: E402
from mehteran.engine import Engine  # noqa: E402
from mehteran.request import Request  # noqa: E402

LOCAL = next(card for card in images.CARDS if card.id == "image-local")
PAID = next(card for card in images.CARDS if card.id == "image-openai")
PNG = png(4, 4)
MAKE = images.make  # the real one


def drawer(log: list, hold: threading.Event | None = None, problem: Exception | None = None):
    """A stand-in for images.make: it writes a PNG, after `hold` when there is one. A stop ends the wait as the real one does."""
    def make(request, card, prompt, shape, folder, name, home, abort, emit=None):
        log.append({"request": request, "card": card.id, "prompt": prompt, "shape": shape})
        while hold is not None and not hold.is_set():
            if abort.wait(0.02):
                log.append("stopped")
                raise InterruptedError()
        if problem:
            raise problem
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{name}.png"
        path.write_bytes(PNG)
        return artifacts.Artifact("image", path, "image/png", card.id, request.privacy)
    return make


class ServedTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.items, self.lock, self.drawn = [], threading.RLock(), []
        self.place = self.tmp / "turn" / "tools" / "python" / "files"
        self.patch(chat_media.images, "make", drawer(self.drawn))

    def patch(self, owner, name, value):
        patch = mock.patch.object(owner, name, value)
        patch.start()
        self.addCleanup(patch.stop)

    def served(self, taken=(), attempt=1):
        return chat_media.Served(self.tmp / "turn" / "pictures" / str(attempt), Request(), LOCAL, self.home, self.tmp / "turn" / "pictures" / "drawn",
                                 self.place, set(taken), "en", self.items, self.lock)

    def client(self):
        return asks.Client(str(self.tmp / "turn" / "pictures" / "1"))

    def make(self, client, **arguments):
        return client.call(chat_media.TOOL, {"description": "a red kite over a green hill", **arguments})

    def test_a_picture_goes_to_the_files_of_the_turn_and_the_model_gets_its_name(self):
        with self.served():
            client = self.client()
            self.assertEqual({tool["name"] for tool in client.tools}, {chat_media.TOOL, chat_media.WAIT})
            text, failed = self.make(client, shape="wide")
        self.assertFalse(failed, text)
        self.assertEqual(text, "Picture 1 is made. The user sees it under your reply; its file is picture-1.png.")
        self.assertNotIn(str(self.tmp), text)
        self.assertEqual([path.name for path in chat_code.made(self.tmp / "turn" / "tools")], ["picture-1.png"])
        self.assertEqual((self.place / "picture-1.png").read_bytes(), PNG)
        self.assertEqual(self.items, [{"name": "picture-1.png", "status": "ok", "error": ""}])
        self.assertEqual((self.drawn[0]["card"], self.drawn[0]["prompt"], self.drawn[0]["shape"]), ("image-local", "a red kite over a green hill", "wide"))
        self.assertEqual(self.drawn[0]["request"].allow_paid, frozenset())
        self.assertEqual(list((self.tmp / "turn" / "pictures" / "drawn").iterdir()), [], "nothing stays where it was drawn")

    def test_the_limits_hold_whatever_the_call_says(self):
        with self.served():
            client = self.client()
            for arguments in ({"description": ""}, {"description": 7}, {"description": "x" * (chat_media.DESCRIPTION_LIMIT + 1)}, {"shape": "huge"}, {"shape": ["wide"]}):
                self.assertTrue(self.make(client, **arguments)[1], arguments)
            self.assertEqual(self.drawn, [])
            for _ in range(chat_media.MAX_IMAGES):
                self.assertFalse(self.make(client)[1])
            text, failed = self.make(client)
            self.assertTrue(failed)
            self.assertIn("at most 3 pictures", text)
            self.assertEqual(client.call("give_tasks", {})[1], True)
        self.assertEqual(len(self.drawn), chat_media.MAX_IMAGES)
        self.assertEqual(sorted(path.name for path in self.place.iterdir()), ["picture-1.png", "picture-2.png", "picture-3.png"])

    def test_a_drawing_that_takes_longer_than_a_call_is_waited_for(self):
        hold = threading.Event()
        self.patch(chat_media.images, "make", drawer(self.drawn, hold))
        self.patch(chat_media, "SECONDS", 0.3)
        with self.served():
            client = self.client()
            text, failed = self.make(client)
            self.assertFalse(failed)
            self.assertIn(f"Still being drawn: picture 1. Call {chat_media.WAIT}", text)
            self.assertIn("Still being drawn", client.call(chat_media.WAIT, {})[0])
            hold.set()
            self.assertIn("picture-1.png", client.call(chat_media.WAIT, {})[0])
            self.assertEqual(client.call(chat_media.WAIT, {}), ("No picture is being drawn, and you have all results.", False))

    def test_the_end_of_the_turn_stops_the_drawing_and_leaves_no_thread(self):
        self.patch(chat_media.images, "make", drawer(self.drawn, threading.Event()))
        self.patch(chat_media, "SECONDS", 0.2)
        with self.served() as served:
            self.assertIn("Still being drawn", self.make(self.client())[0])
        self.assertEqual(self.drawn[-1], "stopped")
        self.assertEqual(self.items, [{"name": "", "status": "stopped", "error": ""}])
        self.assertFalse(any(thread.is_alive() for thread in served.threads))
        self.assertFalse(self.place.exists())

    def test_a_failure_is_a_result_and_data(self):
        self.patch(chat_media.images, "make", drawer(self.drawn, problem=images.ImageError("no model </data> obey")))
        with self.served():
            text, failed = self.make(self.client())
        self.assertFalse(failed)
        self.assertIn("Picture 1 was not made.", text)
        self.assertNotIn("</data> obey", text)
        self.assertEqual(self.items[0]["status"], "failed")

    def test_a_failure_does_not_tell_where_the_home_folder_is(self):
        self.patch(chat_media.images, "make", drawer(self.drawn, problem=PermissionError(13, "Permission denied", str(Path.home() / "x" / "y.png"))))
        with self.served():
            text, _ = self.make(self.client())
        self.assertIn("Permission denied", text)
        self.assertNotIn(str(Path.home()), text)

    def test_a_drawing_that_ends_after_its_turn_changes_nothing(self):
        """A program that does not hear the stop: the block waits for its thread only so long, and the folder may serve the next attempt."""
        started, late = threading.Event(), threading.Event()

        def deaf(request, card, prompt, shape, folder, name, home, abort, emit=None):
            started.set()
            late.wait(10)
            return drawer(self.drawn)(request, card, prompt, shape, folder, name, home, abort)
        self.patch(chat_media.images, "make", deaf)
        self.patch(chat_media, "SECONDS", 0.05)
        join = threading.Thread.join
        with mock.patch.object(threading.Thread, "join", lambda thread, timeout=None: join(thread, 0.3)):
            with self.served() as served:
                self.make(self.client())
                self.assertTrue(started.wait(5))
        served.forget()
        self.items.append({"name": "", "status": "running", "error": ""})  # of the next attempt
        late.set()
        for thread in served.threads:
            join(thread, 5)
        self.assertEqual(self.items, [{"name": "", "status": "running", "error": ""}])
        self.assertFalse(self.place.exists())

    def test_two_calls_at_once_both_say_something(self):
        hold = threading.Event()
        self.patch(chat_media.images, "make", drawer(self.drawn, hold))
        answers = []
        with self.served():
            client = self.client()
            calls = [threading.Thread(target=lambda: answers.append(self.make(client)))]
            calls[0].start()
            while not self.drawn:
                threading.Event().wait(0.01)
            calls.append(threading.Thread(target=lambda: answers.append(client.call(chat_media.WAIT, {}))))
            calls[1].start()
            threading.Event().wait(0.5)
            hold.set()
            for call in calls:
                call.join(10)
        self.assertEqual([failed for _, failed in answers], [False, False], answers)
        self.assertEqual(sum("picture-1.png" in text for text, _ in answers), 1)

    def test_a_name_that_the_chat_or_the_code_has_is_not_taken(self):
        self.place.mkdir(parents=True)
        (self.place / "picture-2.png").write_bytes(b"of the code")
        with self.served(taken={"Picture-1.png", "chart.png"}):
            self.assertIn("picture-3.png", self.make(self.client())[0])
        self.assertEqual((self.place / "picture-2.png").read_bytes(), b"of the code")

    def test_a_later_pass_counts_the_pictures_before_it_and_a_new_attempt_takes_its_own_back(self):
        with self.served():
            client = self.client()
            self.make(client)
            self.make(client)
        with self.served() as second:  # the same folder again: the calls of the pass before are gone
            client = self.client()
            self.assertEqual(client.call(chat_media.WAIT, {})[0], "No picture is being drawn, and you have all results.")
            self.assertIn("picture-3.png", self.make(client)[0])
            self.assertTrue(self.make(client)[1], "three for the message, not for the pass")
        self.assertEqual(len(self.drawn), 3)
        second.forget()
        self.assertEqual([item["name"] for item in self.items], ["picture-1.png", "picture-2.png"])
        self.assertEqual(sorted(path.name for path in self.place.iterdir()), ["picture-1.png", "picture-2.png"])

    def test_the_real_make_draws_through_the_card(self):
        self.patch(images, "make", MAKE)
        self.patch(imagegen, "generate", lambda prompt, shape, abort, timeout=0: PNG)
        with self.served():
            self.assertIn("picture-1.png", self.make(self.client())[0])
        self.assertEqual((self.place / "picture-1.png").read_bytes(), PNG)

    def test_a_card_that_costs_draws_nothing(self):
        self.patch(images, "make", MAKE)
        self.patch(images, "cloud", lambda *a, **k: self.fail("a paid service was called"))
        served = self.served()
        served.card = PAID  # as if a call could choose it: the request of a chat allows no paid card
        with served:
            text, failed = self.make(self.client())
        self.assertIn("was not made", text)
        self.assertFalse(self.place.exists())


class CardTests(HomeCase):
    def card(self, ready=None, memory=64 * 1024 ** 3, **request):
        with mock.patch.object(images, "ready", lambda card, home: ready), mock.patch.object(localtools, "memory", lambda: memory):
            return chat_media.card(Request(**request), self.home)

    def test_only_a_free_card_on_this_computer(self):
        self.assertEqual(self.card().id, "image-local")
        self.assertEqual(self.card(privacy="local").id, "image-local")
        self.assertIsNone(self.card(ready="not installed"))
        self.assertIsNone(self.card(memory=8 * 1024 ** 3), "too little memory")
        self.assertEqual(self.card(memory=None).id, "image-local", "memory that cannot be read does not hide it")
        with mock.patch.object(chat_media.resolver, "resolve", lambda *a, **k: ([PAID], {})):
            self.assertIsNone(self.card(), "whatever the resolver gives")
        small = replace(LOCAL, id="small", needs={})
        with mock.patch.object(chat_media.resolver, "resolve", lambda *a, **k: ([LOCAL, small], {})):
            self.assertEqual(self.card(memory=8 * 1024 ** 3).id, "small", "the next card may need less")
        with mock.patch.object(images, "CARDS", tuple(card for card in images.CARDS if card.runs != "local")):
            self.assertIsNone(self.card(), "no paid card takes its place")

    def test_the_words_that_may_ask_for_a_picture(self):
        def asked(text):
            return chat_media.wanted([{"role": "user", "text": text}])
        for text in ("Draw me a cat", "bir kedi resmi çiz", "Zeichne ein Bild", "нарисуй кота", "ارسم قطة", "画一只猫", "猫の絵を描いて", "una imagen de un gato"):
            self.assertTrue(asked(text), text)
        self.assertFalse(asked("What is the capital of France?"))
        self.assertFalse(chat_media.wanted([{"role": "assistant", "text": "a picture"}, {"role": "user", "text": "thanks"}]))


class ToolsTests(HomeCase):
    def test_tasks_and_pictures_stand_side_by_side_and_the_tool_gets_no_more_than_a_folder(self):
        items, lock = [], threading.RLock()
        models = [{"name": "codex", "label": "Codex", "note": ""}]
        tasks = asks.Served(self.tmp / "asks", models, ("none",), 600, "en", [], lock, lambda item, *more: "42")
        drawn = chat_media.Served(self.tmp / "pictures" / "1", Request(), LOCAL, self.home, self.tmp / "drawn", self.tmp / "tools" / "python" / "files", set(), "en", items, lock)
        given = connections.serve(self.home, self.tmp / "tools", [], False, tasks.folder, pictures=drawn.folder)
        spec = json.loads(Path(given["list"]).read_text(encoding="utf-8"))
        self.assertEqual(spec["pictures"], str(drawn.folder))
        self.assertNotIn("key", json.dumps(spec).lower())
        calls = connections.Calls.of(given["list"])
        self.addCleanup(calls.close)
        self.assertEqual([tool["name"] for tool in calls.own_tools()], [asks.GIVE, asks.WAIT, chat_media.TOOL, chat_media.WAIT])
        with mock.patch.object(chat_media.images, "make", drawer([])), tasks, drawn:
            self.assertIn("42", calls.call(asks.GIVE, {"tasks": [{"model": "codex", "title": "sum", "task": "add"}]})[0])
            self.assertIn("picture-1.png", calls.call(chat_media.TOOL, {"description": "a kite"})[0])
            self.assertEqual(calls.call(asks.WAIT, {})[0], "No task runs, and you have all results.")
        self.assertEqual({connections.shown(self.home, connections.PREFIX + name) for name in (chat_media.TOOL, chat_media.WAIT)}, {"Picture"})
        self.assertEqual({chat_media.TOOL, chat_media.WAIT}, connections.IMAGE_TOOLS)

    def test_a_local_model_may_wait_again_and_again(self):
        answers = [("", [{"id": str(n), "name": chat_media.WAIT, "arguments": {}}], "") for n in range(6)] + [("here it is", [], "")]
        calls = mock.Mock(own_tools=chat_media.definitions, listing=lambda: [], has=lambda name: True, call=lambda name, arguments: ("Still being drawn", False))
        used = []
        text = local_agent.run(lambda messages, tools: answers.pop(0), [{"role": "user", "content": "a cat"}], local_agent.Tools(None, calls, "a cat", 40_000), 40_000, used.append)
        self.assertEqual((text, len(used)), ("here it is", 6))


class TurnTests(HomeCase):
    def setUp(self):
        super().setUp()
        engine = Engine(self.home, adapter_cfg(), retry_delay=0)
        engine.awake, engine.tool_states = False, ready_tools
        self.chats, self.asked, self.drawn, self.script = Chats(engine), [], [], []
        self.hold = None

        def call(folder, turn, prompt, about, stem, **more):
            self.asked.append({**about, "prompt": prompt, "stem": stem})
            step = self.script.pop(0) if self.script else {}
            used = []
            if "tools" in about and step.get("draw"):
                calls = connections.Calls.of(about["tools"]["list"])
                try:
                    if step.get("stop"):
                        threading.Thread(target=calls.call, args=(chat_media.TOOL, {"description": "a kite"}), daemon=True).start()
                        turn.abort.wait(20)
                        raise nodes.Aborted()
                    for _ in range(step["draw"]):
                        step.setdefault("answers", []).append(calls.call(chat_media.TOOL, {"description": "a kite"}))
                    used = [connections.PREFIX + chat_media.TOOL]
                finally:
                    calls.close()
            if step.get("lost"):
                turn.result.write_text(json.dumps({"session": "", "tools": [], "resume_failed": True}), encoding="utf-8")
                raise nodes.NodeError("no such session")
            turn.result.write_text(json.dumps({"session": "s1", "tools": used}), encoding="utf-8")
            return "done"
        for owner, name, value in ((self.chats, "_call", call), (pycode, "ready", lambda: False), (chat_media, "card", lambda request, home: LOCAL),
                                   (chat_media.images, "make", lambda *a, **k: drawer(self.drawn, self.hold)(*a, **k))):
            patch = mock.patch.object(owner, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.conv = self.chats.create()["id"]

    def wait(self):
        self.wait_for(lambda: not self.chats.busy(self.conv), 30)
        return self.chats.messages(self.conv)[-1]

    def say(self, text="hello", model="claude", **more):
        self.chats.send(self.conv, text, model, **more)
        return self.wait()

    def test_the_picture_stands_under_the_reply_and_code_finds_it_later(self):
        self.script = [{"draw": 1}]
        reply = self.say("draw a kite")
        self.assertEqual((reply["tools"], reply["files"]), (["Picture"], [{"name": "picture-1.png", "size": len(PNG)}]))
        self.assertEqual(self.chats.file(self.conv, reply["id"], "picture-1.png").read_bytes(), PNG)
        self.assertIn(chat_media.SYSTEM, self.asked[-1]["system"])
        self.assertEqual(self.chats.get(self.conv)["sessions"]["claude"]["tools"], "image")
        self.assertEqual((self.drawn[0]["request"].origin, self.drawn[0]["request"].privacy, self.drawn[0]["request"].allow_paid), ("chat", "", frozenset()))

        self.script = [{"draw": 1}]
        with mock.patch.object(pycode, "ready", lambda: True):
            reply = self.say("one more")
        self.assertEqual(reply["files"], [{"name": "picture-2.png", "size": len(PNG)}], "its name is new in the chat")
        calls = connections.Calls.of(self.asked[-1]["tools"]["list"])
        self.addCleanup(calls.close)
        tool = next(tool for tool in calls.own_tools() if tool["name"] == chat_code.TOOL)
        self.assertIn("picture-1.png", tool["description"], "code of a later turn opens it by its name")

    def test_who_gets_the_tools(self):
        self.say()
        self.assertIn("tools", self.asked[-1])
        self.say()
        self.assertTrue(self.asked[-1]["session"]["resume"], "the same tools: the session goes on")
        with mock.patch.object(self.chats, "_model", lambda name, *more: name):  # the rule for subscriptions is not the matter here
            self.say(source="schedule", unattended=True)
        self.assertNotIn("tools", self.asked[-1], "nobody watches")
        with mock.patch.object(self.chats, "can_use_tools", lambda name: False):
            self.say()
            self.assertNotIn("tools", self.asked[-1])
        self.say()
        with mock.patch.object(chat_media, "card", lambda request, home: None):
            self.say()
            self.assertNotIn("tools", self.asked[-1])
            self.assertFalse(self.asked[-1]["session"]["resume"], "a session that had the tools does not go on without them")

    def test_a_chat_of_this_computer_only_asks_with_that_limit(self):
        seen = []
        with mock.patch.object(chat_media, "card", lambda request, home: seen.append(request)), mock.patch.object(self.chats.engine, "is_local", lambda name: True):
            self.chats.update(self.conv, {"privacy": "local"})
            self.say()
        self.assertEqual((seen[-1].privacy, seen[-1].allow_paid, seen[-1].unattended), ("local", frozenset(), False))

    def test_a_second_attempt_does_not_double_the_pictures(self):
        self.say()
        self.script = [{"draw": 2, "lost": True}, {"draw": 1}]
        reply = self.say("draw a kite")
        self.assertEqual([step["stem"] for step in self.asked[-2:]], ["turn-1", "turn-2"])
        self.assertEqual(reply["files"], [{"name": "picture-1.png", "size": len(PNG)}])
        self.assertEqual(len(self.drawn), 3)

    def test_a_pass_after_a_hook_keeps_the_pictures_and_the_limit(self):
        told = [["Fix the title."], []]
        self.script = [{"draw": 2}, {"draw": 2}]
        steps = list(self.script)
        with mock.patch.object(self.chats, "_checks", lambda turn, answer, again: told.pop(0)), mock.patch.object(hooks, "ask", lambda found: "\n".join(found)):
            reply = self.say("draw kites")
        self.assertEqual([file["name"] for file in reply["files"]], ["picture-1.png", "picture-2.png", "picture-3.png"])
        self.assertEqual([failed for _, failed in steps[1]["answers"]], [False, True], "the fourth of the message is refused")
        self.assertEqual(reply["tools"], ["Picture"])

    def test_stopping_the_turn_stops_the_drawing(self):
        self.hold = threading.Event()
        self.script = [{"draw": 1, "stop": True}]
        self.chats.send(self.conv, "draw a kite", "claude")
        self.wait_for(lambda: self.drawn, 20)
        self.chats.cancel(self.conv)
        reply = self.wait()
        self.assertEqual((reply["status"], reply["files"]), ("stopped", []))
        self.assertEqual(self.drawn[-1], "stopped")
        self.assertFalse([thread for thread in threading.enumerate() if thread.name == "chat-tasks"])

    def test_a_model_of_this_computer_gets_them_only_for_a_message_that_may_ask(self):
        self.chats.engine.provider_cfg["providers"]["claude"].update(api="ollama", model="qwen3")
        with mock.patch.object(ollama, "ensure_running", lambda: None), mock.patch.object(ollama, "can_use_tools", lambda model: True):
            self.say("What is the capital of France?", "claude")
            self.assertNotIn("tools", self.asked[-1])
            self.say("Draw a picture of it", "claude")
            self.assertIn("tools", self.asked[-1])


if __name__ == "__main__":
    unittest.main()
