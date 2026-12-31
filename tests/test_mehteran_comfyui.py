"""The user's cards (mehteran/cards.py) and the socket "comfyui" (comfyui.py, sockets.py), with a fake ComfyUI on 127.0.0.1 that answers as
server.py and execution.py of ComfyUI 0.50.0 do. The first test is the one that decides: a new model is two files and no code."""

import contextlib
import copy
import json
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, workflow  # noqa: E402

from mehteran import cards, chat_media, comfyui, estimate, images, needs, resolver, schema, sockets  # noqa: E402
from mehteran.engine import RunError  # noqa: E402
from mehteran.i18n import t  # noqa: E402
from mehteran.request import Request  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64
WEBM = b"\x1a\x45\xdf\xa3\x01\x00\x00\x00\x00\x00\x00\x1f\x42\x86\x81\x01\x42\x82\x84webm" + b"\x00" * 64
# As ComfyUI exports it (script_examples/basic_api_example.py): an id -> a class and its inputs; a list is a link to another node.
PICTURE = {
    "3": {"class_type": "KSampler", "inputs": {"seed": 5, "steps": 20, "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["5", 0]}},
    "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
    "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "a girl", "clip": ["4", 1]}, "_meta": {"title": "Positive"}},
    "7": {"class_type": "CLIPTextEncode", "inputs": {"text": "bad hands", "clip": ["4", 1]}},
    "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "ComfyUI", "images": ["8", 0]}}}
VIDEO = {
    "1": {"class_type": "LoadImage", "inputs": {"image": "example.png"}},
    "2": {"class_type": "PrimitiveStringMultiline", "inputs": {"value": "a boat"}},
    "3": {"class_type": "CLIPTextEncode", "inputs": {"text": ["2", 0]}},
    "4": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry"}},
    "5": {"class_type": "WanImageToVideo", "inputs": {"width": 832, "height": 480, "length": 81, "positive": ["3", 0], "negative": ["4", 0], "start_image": ["1", 0]}},
    "6": {"class_type": "KSamplerAdvanced", "inputs": {"noise_seed": 1, "positive": ["5", 0], "negative": ["5", 1], "latent_image": ["5", 2]}},
    "8": {"class_type": "SaveVideo", "inputs": {"video": ["7", 0], "filename_prefix": "video/ComfyUI", "format": "auto"}}}


class Comfy:
    """The server. jobs run when `go` is set; `answer(job, workflow)` gives the entry of the history. old: like v0.3.0, which makes its own job
    ids, has no /jobs and interrupts whatever runs."""

    def __init__(self, old=False):
        self.old, self.go, self.lock = old, threading.Event(), threading.Lock()
        self.go.set()
        self.running, self.pending, self.history, self.sent, self.asked, self.uploads, self.cancelled = [], [], {}, [], [], [], []
        self.files = {"ComfyUI_00001_.png": PNG, "ComfyUI_00001_.mp4": MP4}
        self.module, self.reject, self.cut, self.count = {}, None, 0, 0
        self.saved = {"9": {"images": [{"filename": "ComfyUI_00001_.png", "subfolder": "", "type": "output"}]},
                      "8": {"images": [{"filename": "ComfyUI_00001_.mp4", "subfolder": "video", "type": "output"}], "animated": [True]}}
        self.status = {"status_str": "success", "completed": True, "messages": [["execution_success", {}]]}
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def reply(self, data, code=200, length=None):
                body = data if isinstance(data, bytes) else json.dumps(data).encode()
                self.send_response(code)
                self.send_header("Content-Length", str(length or len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                fake.get(self, urlsplit(self.path))

            def do_POST(self):
                fake.post(self, self.path, self.rfile.read(int(self.headers["Content-Length"] or 0)))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def work(self):
        """One step of the queue, whenever somebody asks: the first job starts, and ends when `go` is set."""
        if not self.running and self.pending:
            self.running.append(self.pending.pop(0))
        if self.running and self.go.is_set():
            job = self.running.pop(0)
            types = {node["class_type"] for node in job[2].values()}
            outputs = {node: value for node, value in self.saved.items() if (node == "8") == ("SaveVideo" in types)}
            self.history[job[1]] = {"prompt": job, "outputs": outputs, "status": self.status}

    def get(self, to, url):
        path = url.path.removeprefix("/api")
        self.asked.append(url.path)
        with self.lock:
            if path == "/system_stats":
                return to.reply({"system": {"comfyui_version": "0.50.0"}, "devices": []})
            if path.startswith("/object_info/"):
                kind = unquote(path.rpartition("/")[2])
                module = self.module.get(kind, "nodes")
                return to.reply({kind: {"name": kind, "python_module": module, "api_node": module == "comfy_api_nodes.nodes_x"}} if module else {})
            if path == "/queue":
                self.work()
                return to.reply({"queue_running": self.running, "queue_pending": self.pending})
            if path.startswith("/history/"):
                self.work()
                job = path.rpartition("/")[2]
                return to.reply({job: self.history[job]} if job in self.history else {})
            if path == "/view":
                data = self.files.get(parse_qs(url.query)["filename"][0])
                return to.reply(data, length=len(data) + self.cut) if data else to.reply({}, 404)
        to.reply({}, 404)

    def post(self, to, path, body):
        path = path.removeprefix("/api")
        with self.lock:
            if path == "/prompt":
                data = json.loads(body)
                if self.reject:
                    return to.reply(self.reject, 400)
                self.count += 1
                job = f"server-{self.count}" if self.old else data["prompt_id"]
                self.sent.append(data["prompt"])
                self.pending.append([self.count, job, data["prompt"], {}, []])
                return to.reply({"prompt_id": job, "number": self.count, "node_errors": {}})
            if path == "/upload/image":
                self.uploads.append(body)
                name = body.partition(b'filename="')[2].partition(b'"')[0].decode()
                return to.reply({"name": name, "subfolder": "", "type": "temp"})
            if path.startswith("/jobs/") and not self.old:
                return to.reply({"cancelled": self.end(path.split("/")[2])})
            if path == "/queue":
                for job in json.loads(body)["delete"]:
                    self.pending = [item for item in self.pending if item[1] != job]
                return to.reply(b"")
            if path == "/interrupt":
                for item in list(self.running) if self.old else ():
                    self.end(item[1])
                return to.reply(b"")
        to.reply({}, 404)

    def end(self, job):
        found = any(item[1] == job for item in self.running + self.pending)
        self.running, self.pending = ([item for item in line if item[1] != job] for line in (self.running, self.pending))
        self.cancelled += [job] if found else []
        return found


class ComfyCase(HomeCase):
    def setUp(self):
        super().setUp()
        poll = mock.patch.object(comfyui, "POLL", 0.02)
        poll.start()
        self.addCleanup(poll.stop)
        self.comfy = self.server()

    def server(self, **how):
        comfy = Comfy(**how)
        self.addCleanup(comfy.close)
        return comfy

    def data(self, flow=PICTURE, **changes):
        found = comfyui.propose(flow)
        return {"name": "My model", "provides": found["provides"], "socket": "comfyui",
                "connect": {"url": self.comfy.url, "inputs": found["inputs"]}, **changes}

    def files(self, card_id, flow=PICTURE, **changes):
        """Puts the two files there by hand, as a user may do it."""
        folder = self.home / "configurations" / "cards"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{card_id}.workflow.json").write_text(json.dumps(flow), encoding="utf-8")
        (folder / f"{card_id}.json").write_text(json.dumps(self.data(flow, **changes)), encoding="utf-8")
        return folder

    def make(self, card_id="mine", prompt="A red apple", shape="square", abort=None, emit=None, picture=None, **limits):
        limits.setdefault("allow_paid", {card_id})
        return sockets.make(Request(**limits), cards.find(card_id, self.home), prompt, shape, self.tmp / "out", "result", self.home,
                            abort or threading.Event(), emit, picture)

    def fails(self, key, error=ValueError, **how):
        with self.assertRaises(error) as caught:
            self.make(**how)
        self.assertEqual(getattr(caught.exception.args[0], "key", None) or str(caught.exception).partition(":")[0], key)


class NewModelTests(ComfyCase):
    def test_a_second_model_is_two_files_and_no_code(self):
        self.files("first")
        other = copy.deepcopy(PICTURE)
        other["6"] = {"class_type": "CLIPTextEncodeFlux", "inputs": {"clip_l": "x", "t5xxl": "x", "guidance": 3.5}}
        self.files("second", other, name="Second")
        for card_id in ("first", "second"):
            self.assertEqual([c.id for c in resolver.resolve(Request(), "image.generate", self.home, card_id)[0]], [])  # not tried yet
            self.assertEqual(sockets.verify(card_id, self.home, threading.Event())["trust"], "verified")
        with mock.patch.object(images.imagegen, "binary", return_value=(None, None)):  # only the user's cards can draw
            usable = resolver.resolve(Request(privacy="local", origin="schedule"), "image.generate", self.home)[0]
        self.assertEqual([card.id for card in usable], ["first", "second"])
        # the entry of the built-in sources (a chat calls this), then a step
        made = images.make(Request(privacy="local"), usable[1], "A red apple", "square", self.tmp / "out", "apple", self.home, threading.Event())
        self.assertEqual((made.kind, made.path.name, made.made_by, made.privacy), ("image", "apple.png", "second", "local"))
        self.assertEqual(self.comfy.sent[-1]["6"]["inputs"], {"clip_l": "A red apple", "t5xxl": "A red apple", "guidance": 3.5})
        engine = self.engine()
        run_id = engine.start(workflow('  - {id: pic, type: image.generate, config: {source: "card:second", prompt: A boat}}\n', []), privacy="local")
        self.assertEqual(engine.wait(run_id, 30), "succeeded", engine.get(run_id)["nodes"]["pic"].get("error"))
        self.assertTrue(engine.get(run_id)["nodes"]["pic"]["outputs"]["image"].endswith("image.png"))
        self.assertEqual(self.comfy.sent[-1]["6"]["inputs"]["t5xxl"], "A boat")


class CardFileTests(ComfyCase):
    def problem(self, card_id):
        text = cards.problem(card_id, self.home)
        return getattr(text, "key", text)

    def test_a_bad_file_gives_a_message_and_leaves_the_others(self):
        folder = self.files("good")
        connect = self.data()["connect"]
        for card_id, changes, key in (
                ("extra", {"colour": "red"}, "card_unknown_field"), ("builtin", {"trust": "builtin"}, "card_unknown_field"),
                ("free", {"cost": "free"}, "card_unknown_field"), ("socket", {"socket": "ftp"}, "card_bad_value"),
                ("inside", {"socket": "builtin"}, "card_bad_value"), ("kind", {"provides": "text.write"}, "card_bad_value"),
                ("list", {"provides": ["image.generate"]}, "card_bad_value"), ("name", {"name": "a\nb"}, "card_bad_value"),
                ("away", {"connect": {**connect, "url": "http://192.168.1.5:8188"}}, "comfy_bad_url"),
                ("link", {"connect": {**connect, "inputs": {"prompt": [["3", "positive"]]}}}, "card_bad_value"),
                ("gone", {"connect": {**connect, "inputs": {"prompt": [["66", "text"]]}}}, "card_bad_value"),
                ("half", {"connect": {**connect, "inputs": {"prompt": [["6", "text"]], "width": [["5", "width"]]}}}, "card_bad_value"),
                ("start", {"connect": {**connect, "inputs": {"prompt": [["6", "text"]], "picture": [["6", "text"]]}}}, "card_unknown_field"),
                ("image-local", {}, "card_id_taken"), ("Big", {}, "card_bad_value")):
            self.files(card_id, **changes)
            with self.subTest(card_id):
                self.assertEqual(self.problem(card_id), key)
        self.files("screen", {**PICTURE}).joinpath("screen.workflow.json").write_text('{"nodes": [], "links": []}', encoding="utf-8")
        (folder / "torn.json").write_text("{", encoding="utf-8")
        self.assertEqual((self.problem("screen"), self.problem("torn")), ("comfy_not_api", "card_unreadable"))
        self.assertEqual([card.id for card in cards.capabilities(self.home)], [*(card.id for card in images.CARDS), "good"])
        self.assertEqual(cards.find("image-local", self.home).trust, "builtin")
        shown = {entry["id"]: entry["problem"] for entry in cards.overview(self.home)}
        self.assertIsNone(shown["good"])
        self.assertTrue(shown["torn"])

    def test_a_file_that_is_nested_too_deep_and_a_name_of_a_device(self):
        folder = self.files("good")
        (folder / "deep.json").write_text("[" * 200_000, encoding="utf-8")
        self.files("flow").joinpath("flow.workflow.json").write_text('{"a":' * 200_000, encoding="utf-8")
        self.assertEqual((self.problem("deep"), self.problem("flow")), ("card_unreadable", "comfy_not_api"))
        self.assertEqual([card.id for card in cards.capabilities(self.home)], [*(card.id for card in images.CARDS), "good"])
        for card_id in ("con", "nul", "aux", "prn", "com1", "lpt9"):
            self.assertTrue(cards.reserved(card_id))
            with self.assertRaises(cards.CardError):
                cards.add(self.home, card_id, self.data(), PICTURE)
        self.assertFalse(cards.reserved("con-2") or cards.reserved("com10"))
        for size in (0, -1024):
            flow = copy.deepcopy(PICTURE)
            flow["5"]["inputs"]["width"] = size
            self.assertEqual(comfyui.propose(flow)["missing"], ["size"])
            with self.assertRaises(cards.CardError) as caught:
                cards.add(self.home, "flat", {**self.data(), "connect": self.data()["connect"]}, flow)
            self.assertEqual(getattr(caught.exception.args[0], "key", None) or str(caught.exception).partition(" ")[0], "card_bad_value")

    def test_a_file_of_states_that_cannot_be_read_is_not_written_over(self):
        self.files("mine")
        self.files("other")
        sockets.verify("other", self.home, threading.Event())
        states = self.home / "configurations" / cards.STATES
        for torn in (states.read_text(encoding="utf-8")[:-3], "[]", "[" * 200_000):
            states.write_text(torn, encoding="utf-8")
            for change in (lambda: cards.switch(self.home, "mine", False), lambda: cards.remove(self.home, "mine"),
                           lambda: cards.tried(self.home, "mine", "x", "local", "free")):
                with self.assertRaises(cards.CardError) as caught:
                    change()
                self.assertEqual(getattr(caught.exception.args[0], "key", None) or str(caught.exception).partition(" ")[0], "card_states_unreadable")
            self.assertEqual(states.read_text(encoding="utf-8"), torn)
            self.assertEqual(cards.find("mine", self.home).trust, "unverified")  # still there, and reading goes on

    def test_add_update_switch_and_remove(self):
        cards.add(self.home, "mine", self.data(), PICTURE)
        for card_id in ("mine", "image-openai", "../up"):
            with self.assertRaises(cards.CardError):
                cards.add(self.home, card_id, self.data(), PICTURE)
        with self.assertRaises(cards.CardError):
            cards.update(self.home, "mine", self.data(socket="ftp"))
        cards.update(self.home, "mine", self.data(name="New name"))
        self.assertEqual(cards.find("mine", self.home).name, "New name")
        cards.switch(self.home, "mine", False)
        self.assertIsNone(cards.find("mine", self.home))
        self.assertEqual(self.problem("mine"), "card_off")
        self.assertEqual([(entry["id"], entry["on"], entry["name"]) for entry in cards.overview(self.home)], [("mine", False, "New name")])
        cards.switch(self.home, "mine", True)
        cards.remove(self.home, "mine")
        self.assertEqual(self.problem("mine"), "card_missing")
        self.assertEqual([path.name for path in (self.home / "configurations" / "cards").iterdir()], [])
        for unknown in ("mine", "../connections"):
            with self.assertRaises(cards.CardError):
                cards.remove(self.home, unknown)

    def test_a_card_that_is_switched_off_is_refused_right_before_the_work(self):
        self.files("mine")
        card = cards.find("mine", self.home)
        cards.switch(self.home, "mine", False)
        with self.assertRaises(images.ImageError) as caught:
            images.make(Request(allow_paid={"mine"}), card, "x", "square", self.tmp, "x", self.home, threading.Event())
        self.assertEqual(getattr(caught.exception.args[0], "key", caught.exception.args[0]), "card_off")
        self.assertEqual(self.comfy.sent, [])


class TrialTests(ComfyCase):
    def trust(self):
        card = cards.find("mine", self.home)
        return card.trust, card.runs, card.cost

    def test_a_change_of_either_file_ends_the_trust(self):
        folder = self.files("mine")
        self.assertEqual(self.trust(), ("unverified", "unknown", "unknown"))
        for name in ("mine.json", "mine.workflow.json"):
            entry = sockets.verify("mine", self.home, threading.Event())
            self.assertEqual((entry["verified"], self.trust()), (time.strftime("%Y-%m-%d"), ("verified", "local", "free")))
            (folder / name).write_text((folder / name).read_text(encoding="utf-8") + "\n", encoding="utf-8")
            self.assertEqual(self.trust(), ("unverified", "unknown", "unknown"))

    def test_a_card_that_changes_during_its_trial_is_not_verified(self):
        folder = self.files("mine")
        with mock.patch.object(comfyui, "_result", side_effect=lambda *a: (folder / "mine.json").write_text(json.dumps(self.data(name="Other")), encoding="utf-8")):
            self.assertEqual(sockets.verify("mine", self.home, threading.Event())["trust"], "unverified")

    def test_a_trial_is_small_and_one_that_may_cost_needs_a_yes(self):
        self.files("mine")
        sockets.verify("mine", self.home, threading.Event())
        self.assertEqual([self.comfy.sent[0]["5"]["inputs"][key] for key in ("width", "height")], [512, 512])
        self.comfy.module["KSampler"] = "comfy_api_nodes.nodes_x"
        cards.update(self.home, "mine", self.data(name="Paid"))
        with self.assertRaises(images.ImageError):
            sockets.verify("mine", self.home, threading.Event())
        self.assertEqual(len(self.comfy.sent), 1)
        entry = sockets.verify("mine", self.home, threading.Event(), allow_paid=True)
        self.assertEqual((entry["trust"], entry["runs"], entry["cost"]), ("verified", "cloud", "paid"))

    def test_a_failed_trial_changes_nothing(self):
        self.files("mine")
        self.comfy.status = {"status_str": "error", "completed": False, "messages": []}
        with self.assertRaises(comfyui.ComfyError):
            sockets.verify("mine", self.home, threading.Event())
        self.assertEqual(self.trust()[0], "unverified")


class HonestyTests(ComfyCase):
    def test_what_the_nodes_say(self):
        self.assertEqual(comfyui.look(self.comfy.url, PICTURE), {"runs": "local", "cost": "free", "missing": [], "cloud": [], "unknown": []})
        for module, runs, cost, where in (("custom_nodes.pack", "unknown", "unknown", "unknown"), ("comfy_api_nodes.nodes_x", "cloud", "paid", "cloud"),
                                          ("comfy_api_nodes.other", "unknown", "unknown", "unknown"), (None, "unknown", "unknown", "missing")):
            self.comfy.module["KSampler"] = module
            found = comfyui.look(self.comfy.url, PICTURE)
            self.assertEqual((found["runs"], found["cost"], found[where]), (runs, cost, ["KSampler"]))

    def trust(self, card_id="mine"):
        return next((one["trust"], one["runs"], one["cost"]) for one in cards.overview(self.home) if one["id"] == card_id)

    def step(self, card="mine", **more):
        """(its state, the key of its error, its attempts) of a watched run with one image step."""
        engine = self.engine()
        run_id = engine.start(workflow(f'  - {{id: pic, type: image.generate, config: {{source: "card:{card}", prompt: A boat}}}}\n', []), **more)
        engine.wait(run_id, 30)
        node = engine.get(run_id)["nodes"]["pic"]
        return node["status"], node.get("error_key"), node["attempts"]

    def test_a_node_that_changed_since_the_trial_is_refused_before_the_work(self):
        self.files("mine")
        for module in ("comfy_api_nodes.nodes_x", "custom_nodes.pack"):
            for limits in ({"privacy": "local"}, {"allow_paid": ()}, {}):  # {}: the user named the card, but agreed to another state of it
                self.comfy.module.clear()
                sockets.verify("mine", self.home, threading.Event())
                self.comfy.module["SaveImage"], sent = module, len(self.comfy.sent)
                with self.subTest(module=module, **limits):
                    self.fails("card_changed", images.ImageError, **limits)
                    self.assertEqual((self.trust(), len(self.comfy.sent)), (("unverified", "unknown", "unknown"), sent))
        self.fails("card_try_first", images.ImageError)  # not tried any more, so nothing runs by itself now
        self.fails("card_runs_unknown", images.ImageError, privacy="local")
        self.comfy.module["SaveImage"] = None
        self.fails("comfy_nodes_missing")

    def test_only_the_trial_agrees_to_work_that_may_cost(self):
        self.files("mine")
        self.assertEqual(self.step()[0], "succeeded")  # not tried, but free and here
        for module, runs, cost, key in (("comfy_api_nodes.nodes_x", "cloud", "paid", "card_try_first"),
                                        ("custom_nodes.pack", "unknown", "unknown", "card_changed")):  # tried as "paid" by now
            self.comfy.module["KSampler"], sent = module, len(self.comfy.sent)
            with self.subTest(module):
                self.assertEqual((self.step(), len(self.comfy.sent)), (("failed", key, 1), sent))
                sockets.verify("mine", self.home, threading.Event(), allow_paid=True)
                self.assertEqual((self.trust(), self.step()[0], self.step(unattended=True)[0]), (("verified", runs, cost), "succeeded", "succeeded"))
        self.comfy.module["KSampler"], sent = "comfy_api_nodes.nodes_x", len(self.comfy.sent)  # tried as "unknown", and paid now
        self.assertEqual((self.step(), len(self.comfy.sent)), (("failed", "card_changed", 1), sent))
        self.assertEqual((self.step(), len(self.comfy.sent)), (("failed", "card_try_first", 1), sent))
        self.comfy.module.clear()
        self.assertEqual(self.step()[0], "succeeded")

    def test_a_card_that_is_another_one_by_now_keeps_its_state(self):
        self.files("mine")
        self.files("other")
        for card_id in ("mine", "other"):
            sockets.verify(card_id, self.home, threading.Event())
        card, states = cards.find("mine", self.home), self.home / "configurations" / cards.STATES
        cards.switch(self.home, "mine", False)
        before = states.read_bytes()
        self.assertFalse(cards.changed(card, self.home))
        self.assertEqual(states.read_bytes(), before)
        cards.switch(self.home, "mine", True)
        self.assertTrue(cards.changed(card, self.home))
        self.assertFalse(cards.changed(card, self.home))
        self.assertEqual((self.trust()[0], self.trust("other")[0]), ("unverified", "verified"))


class JobTests(ComfyCase):
    def setUp(self):
        super().setUp()
        self.files("mine")

    def in_thread(self, **how):
        result = []

        def work():
            try:
                result.append(self.make(**how))
            except Exception as err:  # noqa: BLE001 - checked by the test
                result.append(err)
        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        return thread, result

    def until(self, true):
        end = time.monotonic() + 10
        while not true():
            self.assertLess(time.monotonic(), end)
            time.sleep(0.01)

    def test_prompt_size_and_a_new_seed(self):
        for shape in ("square", "wide"):
            made = self.make(shape=shape)
        first, second = self.comfy.sent
        self.assertEqual((first["6"]["inputs"]["text"], first["7"]["inputs"]["text"]), ("A red apple", "bad hands"))
        self.assertNotEqual(first["3"]["inputs"]["seed"], second["3"]["inputs"]["seed"])
        self.assertEqual([[flow["5"]["inputs"][key] for key in ("width", "height")] for flow in (first, second)], [[1024, 1024], [1376, 768]])
        self.assertEqual((made.path.name, made.path.read_bytes()), ("result.png", PNG))
        self.assertEqual([path.name for path in made.path.parent.iterdir()], ["result.png"])
        self.assertTrue(all(path.startswith("/api/") for path in self.comfy.asked))

    def test_the_progress_is_waiting_then_working(self):
        self.comfy.go.clear()
        self.comfy.running.append([0, "of-somebody", {}, {}, []])
        lines = []
        thread, result = self.in_thread(emit=lambda kind, **data: lines.append((kind, getattr(data.get("text"), "key", data.get("text")))))
        self.until(lambda: lines)
        with self.comfy.lock:
            self.comfy.running.clear()
        self.until(lambda: len(lines) > 1)
        self.comfy.go.set()
        thread.join(10)
        self.assertEqual(lines, [("progress", "comfy_waiting"), ("progress", "comfy_working"), ("artifact", None)])

    def test_a_stop_ends_our_job_and_no_other(self):
        for old in (False, True):
            for place in ("running", "pending"):
                with self.subTest(old=old, place=place):
                    self.comfy = self.server(old=old)
                    self.comfy.go.clear()
                    if place == "pending":
                        self.comfy.running.append([0, "of-somebody", {}, {}, []])
                    self.files("mine")
                    abort = threading.Event()
                    thread, result = self.in_thread(abort=abort)
                    self.until(lambda: any(len(item[2]) for item in getattr(self.comfy, place)))
                    abort.set()
                    thread.join(10)
                    self.assertIsInstance(result[0], InterruptedError)
                    self.assertEqual([item[1] for item in self.comfy.running + self.comfy.pending], ["of-somebody"] if place == "pending" else [])

    def test_a_stop_is_heard_while_the_server_is_slow(self):
        self.files("mine")
        abort, asked = threading.Event(), []

        def ask(url, path, body=None, timeout=0):
            asked.append(path)
            abort.set()
            return {path.rpartition("/")[2]: {"python_module": "nodes"}}
        with mock.patch.object(comfyui, "_ask", ask), self.assertRaises(InterruptedError):
            self.make(abort=abort)
        self.assertEqual(len(asked), 1)
        abort = threading.Event()

        def drip(to, url):
            if not url.path.endswith("/view"):
                return get(to, url)
            to.send_response(200)
            to.send_header("Content-Length", "1000")
            to.end_headers()
            abort.set()
            with contextlib.suppress(OSError):  # the client goes away
                for _ in range(100):
                    to.wfile.write(b"x")
                    to.wfile.flush()
                    time.sleep(0.05)
        get = self.comfy.get
        began = time.monotonic()
        with mock.patch.object(self.comfy, "get", drip), self.assertRaises(InterruptedError):
            self.make(abort=abort)
        self.assertLess(time.monotonic() - began, 3)

    def test_a_chat_asks_no_server_which_card_draws(self):
        self.files("mine")
        sockets.verify("mine", self.home, threading.Event())
        with mock.patch.object(comfyui, "_ask", side_effect=AssertionError("asked")):
            self.assertEqual(chat_media.card(Request(), self.home).id, "mine")
        self.assertEqual(self.files("other") and [card.id for card in resolver.resolve(Request(), "image.generate", self.home, ask=False)[0]], ["mine"])

    def test_a_timeout_ends_the_job(self):
        self.comfy.go.clear()
        self.fails("tool_timeout", timeout=0.2)
        self.assertEqual((len(self.comfy.cancelled), self.comfy.running), (1, []))

    def test_a_server_that_disappears_and_one_that_starts_anew(self):
        self.comfy.go.clear()
        thread, result = self.in_thread()
        self.until(lambda: self.comfy.running)
        with self.comfy.lock:
            self.comfy.running.clear()
        thread.join(10)
        self.assertEqual(getattr(result[0].args[0], "key", result[0].args[0]), "comfy_stopped")
        thread, result = self.in_thread()
        self.until(lambda: self.comfy.running)
        with mock.patch.object(comfyui, "SILENT", 0.1):
            self.comfy.close()
            thread.join(20)
        self.assertEqual(getattr(result[0].args[0], "key", result[0].args[0]), "comfy_unreachable")
        why = cards.ready(cards.find("mine", self.home), self.home)
        self.assertEqual(getattr(why, "key", why), "comfy_unreachable")

    def test_a_rejected_workflow_says_which_node(self):
        self.comfy.reject = {"error": {"type": "prompt_outputs_failed_validation", "message": "Prompt outputs failed validation", "details": ""}, "node_errors": {
            "4": {"class_type": "CheckpointLoaderSimple", "errors": [{"message": "Value not in list", "details": "ckpt_name: 'x' not in []"}]}}}
        with mock.patch.object(comfyui, "t", side_effect=lambda key, **values: f"{key}: {values.get('error')}"), self.assertRaises(comfyui.ComfyError) as caught:
            self.make()
        self.assertEqual(str(caught.exception), "comfy_rejected: CheckpointLoaderSimple (#4): Value not in list ckpt_name: 'x' not in []")

    def test_a_failed_and_a_stopped_job(self):
        self.comfy.status = {"status_str": "error", "completed": False, "messages": [
            ["execution_error", {"node_type": "KSampler", "exception_message": "out of memory\n"}]]}
        with mock.patch.object(comfyui, "t", side_effect=lambda key, **values: f"{key}: {values.get('error')}"), self.assertRaises(comfyui.ComfyError) as caught:
            self.make()
        self.assertEqual(str(caught.exception), "comfy_failed: KSampler: out of memory")
        self.comfy.status["messages"] = [["execution_interrupted", {}]]
        self.fails("comfy_stopped")

    def test_only_a_whole_picture_is_a_result(self):
        for change in ({"files": {}}, {"files": {"ComfyUI_00001_.png": b"<html>" * 20}}, {"files": {"ComfyUI_00001_.png": MP4}}, {"cut": 9}, {"saved": {}},
                       {"saved": {"9": {"images": [{"filename": 3}, "x"], "text": ["a"]}}}):
            with self.subTest(change), mock.patch.multiple(self.comfy, **change):
                self.fails("comfy_no_result")
        with mock.patch.object(comfyui, "RESULT_LIMIT", {"image": 10}):
            self.fails("comfy_no_result")
        self.assertEqual(list((self.tmp / "out").iterdir()), [])

    def test_a_picture_that_comes_in_small_pieces(self):
        def get(to, url, real=self.comfy.get):
            if not url.path.endswith("/view"):
                return real(to, url)
            to.send_response(200)
            to.send_header("Content-Length", str(len(PNG)))
            to.end_headers()
            for n in range(0, len(PNG), 5):
                to.wfile.write(PNG[n:n + 5])
                to.wfile.flush()
                time.sleep(0.005)
        with mock.patch.object(self.comfy, "get", side_effect=get):
            self.assertEqual(self.make().path.read_bytes(), PNG)
        self.assertEqual(comfyui._video(WEBM[:64]), "webm")

    def test_an_answer_of_another_form_is_a_message(self):
        for path, answer in (("/prompt", 5), ("/prompt", ["x"]), ("/view", None)):
            def ask(url, asked, *more, real=comfyui._ask, **kw):
                return answer if asked == path else real(url, asked, *more, **kw)
            with self.subTest(path, answer=answer), mock.patch.object(comfyui, "_ask", side_effect=ask):
                if path == "/view":
                    with mock.patch.dict(self.comfy.status, {"status_str": "error", "messages": [5]}):
                        self.fails("comfy_unreachable")
                else:
                    self.fails("comfy_unreachable")
        self.files("film", VIDEO)
        start = self.tmp / "start.png"
        start.write_bytes(PNG)
        for saved in (None, [], 5, {"name": 7}):
            with self.subTest(saved), mock.patch.object(comfyui.json, "loads", side_effect=lambda data, real=json.loads, saved=saved: saved if data == b"{}saved" else real(data)), \
                    mock.patch.object(self.comfy, "post", side_effect=lambda to, path, body: to.reply(b"{}saved")):
                self.fails("comfy_unreachable", card_id="film", picture=start)

    def test_a_name_of_the_server_is_no_path_here_and_a_saved_file_comes_before_a_preview(self):
        name = "../../evil.png"
        self.comfy.files = {name: PNG, "preview.png": PNG + b"preview"}
        self.comfy.saved = {"9": {"images": [{"filename": "preview.png", "subfolder": "", "type": "temp"},
                                             {"filename": name, "subfolder": "../..", "type": "output"}]}}
        made = self.make()
        self.assertEqual((made.path, made.path.read_bytes()), (self.tmp / "out" / "result.png", PNG))

    def test_no_redirect_is_followed(self):
        other = self.server()

        def away(to, url):
            to.send_response(302)
            to.send_header("Location", other.url + url.path)
            to.send_header("Content-Length", "0")
            to.end_headers()
        with mock.patch.object(self.comfy, "get", side_effect=away):
            self.fails("comfy_unreachable")
        self.assertEqual(other.asked, [])

    def test_all_sockets_share_one_place_in_the_memory(self):
        self.comfy.go.clear()
        thread, result = self.in_thread()
        self.until(lambda: self.comfy.running)
        with mock.patch.object(images.imagegen, "generate", return_value=PNG) as draw:
            second = threading.Thread(target=images.make, daemon=True, args=(
                Request(), images.CARDS[0], "x", "square", self.tmp / "two", "x", self.home, threading.Event()))
            second.start()
            second.join(0.3)
            draw.assert_not_called()
            self.comfy.go.set()
            thread.join(10)
            second.join(10)
            draw.assert_called_once()

    def waiting(self):
        """A run whose step waits for the memory, which this test holds."""
        engine = self.engine()
        text = workflow('  - {id: pic, type: image.generate, timeout: 1, retries: 0, config: {source: "card:mine", prompt: A boat}}\n', [])
        self.assertTrue(sockets._MEMORY.acquire(timeout=5))
        self.addCleanup(lambda: sockets._MEMORY.locked() and sockets._MEMORY.release())
        run_id = engine.start(text)
        self.until(lambda: any(event.get("key") == "card_waits" for event in engine.store.events(run_id)))
        return engine, run_id

    def test_the_wait_for_other_work_is_no_time_of_the_step(self):
        engine, run_id = self.waiting()
        try:
            time.sleep(1.6)  # longer than the step may take
            self.assertEqual((engine.get(run_id)["nodes"]["pic"]["status"], self.comfy.sent), ("running", []))
        finally:
            sockets._MEMORY.release()
        self.assertEqual(engine.wait(run_id, 30), "succeeded", engine.get(run_id)["nodes"]["pic"].get("error"))

    def test_the_time_of_the_step_counts_again_after_the_wait(self):
        self.comfy.go.clear()
        engine, run_id = self.waiting()
        time.sleep(0.6)
        sockets._MEMORY.release()
        started = time.monotonic()
        self.assertEqual(engine.wait(run_id, 30), "failed")
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(engine.get(run_id)["nodes"]["pic"]["error_key"], "node_timeout")
        self.assertEqual(len(self.comfy.cancelled), 1)

    def test_a_stop_is_heard_during_the_wait(self):
        engine, run_id = self.waiting()
        try:
            started = time.monotonic()
            engine.cancel(run_id)
            self.assertEqual(engine.wait(run_id, 10), "cancelled")
            self.assertLess(time.monotonic() - started, 2)
        finally:
            sockets._MEMORY.release()
        self.assertEqual(self.comfy.sent, [])


class ProposeTests(unittest.TestCase):
    def test_the_inputs_of_a_picture_and_of_a_video(self):
        self.assertEqual(comfyui.propose(PICTURE), {"provides": "image.generate", "missing": [], "inputs": {
            "prompt": [["6", "text"]], "width": [["5", "width"]], "height": [["5", "height"]], "seed": [["3", "seed"]]}})
        self.assertEqual(comfyui.propose(VIDEO), {"provides": "video.generate", "missing": [], "inputs": {
            "prompt": [["2", "value"]], "width": [["5", "width"]], "height": [["5", "height"]], "seed": [["6", "noise_seed"]], "picture": [["1", "image"]]}})

    def test_a_guider_and_two_sizes(self):
        flow = copy.deepcopy(PICTURE)
        flow["3"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["10", 0], "guider": ["11", 0], "latent_image": ["5", 0]}}
        flow["10"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": 1}}
        flow["11"] = {"class_type": "BasicGuider", "inputs": {"conditioning": ["12", 0]}}
        flow["12"] = {"class_type": "FluxGuidance", "inputs": {"guidance": 3.5, "conditioning": ["6", 0]}}
        flow["13"] = {"class_type": "ImageScale", "inputs": {"width": 2048, "height": 2048}}
        found = comfyui.propose(flow)
        self.assertEqual((found["missing"], found["inputs"]["prompt"], found["inputs"]["width"], found["inputs"]["seed"]),
                         ([], [["6", "text"]], [["5", "width"]], [["10", "noise_seed"]]))

    def test_the_text_of_the_unwanted_picture_is_never_taken(self):
        flow = copy.deepcopy(PICTURE)  # the wanted text comes from a node that is no single value
        flow["6"]["inputs"]["text"] = ["10", 0]
        flow["10"] = {"class_type": "StringConcatenate", "inputs": {"string_a": "a girl", "string_b": ", masterpiece"}}
        found = comfyui.propose(flow)
        self.assertEqual((found["missing"], "prompt" in found["inputs"]), (["prompt"], False))
        flow["7"]["inputs"]["text"] = ["11", 0]
        flow["11"] = {"class_type": "PrimitiveString", "inputs": {"value": "bad hands"}}
        self.assertEqual(comfyui.propose(flow)["missing"], ["prompt"])
        odd = {"1": {"class_type": "OddGuider", "inputs": {"cond1": ["2", 0], "negative": ["3", 0]}},  # it does not say "positive"
               "2": {"class_type": "OddText", "inputs": {"words": "a girl"}},
               "3": {"class_type": "ConditioningSetArea", "inputs": {"conditioning": ["4", 0]}},
               "4": {"class_type": "CLIPTextEncode", "inputs": {"text": "bad hands"}}}
        self.assertIn("prompt", comfyui.propose(odd)["missing"])

    def test_an_unwanted_picture_that_is_made_from_the_wanted_text(self):
        flow = copy.deepcopy(PICTURE)  # as the workflows of ComfyUI for Flux
        flow["7"] = {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["6", 0]}}
        self.assertEqual(comfyui.propose(flow)["inputs"]["prompt"], [["6", "text"]])

    def test_pictures_that_no_step_can_give(self):
        load = {"class_type": "LoadImage", "inputs": {"image": "mine.png"}}
        for flow in ({**PICTURE, "20": load}, {**VIDEO, "20": load}):
            found = comfyui.propose(flow)
            self.assertEqual((found["missing"], "picture" in found["inputs"]), (["picture"], False))

    def test_it_says_what_it_did_not_find(self):
        found = comfyui.propose({"1": {"class_type": "Odd", "inputs": {"words": "x"}}, "2": {"class_type": "SaveImage", "inputs": {}}})
        self.assertEqual((found["missing"], found["inputs"]), (["prompt", "size", "seed"], {}))
        two = {str(n): {"class_type": "CLIPTextEncode", "inputs": {"text": "x"}} for n in range(2)}
        self.assertIn("prompt", comfyui.propose(two)["missing"])  # nothing says which one is the wanted picture
        for other in ({"nodes": [], "links": []}, [], {}, None):
            with self.assertRaises(cards.CardError):
                comfyui.propose(other)


class VideoStepTests(ComfyCase):
    def run_step(self, card="card:film", before="", links=(), privacy="", unattended=False):
        engine = self.engine()
        flow = workflow(before + f'  - {{id: film, type: video.generate, config: {{card: "{card}", prompt: A boat sails}}}}\n', list(links))
        run_id = engine.start(flow, privacy=privacy, unattended=unattended)
        engine.wait(run_id, 30)
        return engine, run_id, engine.get(run_id)["nodes"]["film"]

    def picture_step(self, *names):
        self.files("still")
        return "".join(f'  - {{id: {name}, type: image.generate, config: {{source: "card:still", prompt: A boat}}}}\n' for name in names)

    def test_a_video_from_a_connected_picture(self):
        self.files("film", VIDEO)
        engine, run_id, node = self.run_step(before=self.picture_step("pic"), links=[("pic", "film")])
        self.assertEqual(node["status"], "succeeded", node.get("error"))
        self.assertTrue(node["outputs"]["video"].endswith("video.mp4"))
        self.assertEqual((engine.run_dir(run_id) / node["outputs"]["video"]).read_bytes(), MP4)
        sent = self.comfy.sent[-1]
        self.assertEqual((sent["2"]["inputs"]["value"], sent["5"]["inputs"]["width"], sent["5"]["inputs"]["height"]), ("A boat sails", 832, 480))
        self.assertRegex(sent["1"]["inputs"]["image"], r"^mehteran-[0-9a-f]{32}\.png \[temp\]$")
        self.assertIn(PNG, self.comfy.uploads[0])
        self.assertIn(b'name="type"\r\n\r\ntemp\r\n', self.comfy.uploads[0])

    def test_no_picture_two_pictures_and_one_too_many(self):
        self.files("film", VIDEO)
        self.assertEqual(self.key(self.run_step()[2]), "card_needs_picture")
        two = self.run_step(before=self.picture_step("a", "b"), links=[("a", "film"), ("b", "film")])[2]
        self.assertEqual(self.key(two), "card_needs_picture")
        plain = copy.deepcopy(VIDEO)
        del plain["1"], plain["5"]["inputs"]["start_image"]
        self.files("film", plain)
        self.assertEqual(self.key(self.run_step(before=self.picture_step("a"), links=[("a", "film")])[2]), "card_no_picture")
        self.assertEqual(self.run_step()[2]["status"], "succeeded")

    def key(self, node):
        return node.get("error_key") or node["error"]

    def test_a_scheduled_run_takes_only_a_card_that_was_tried(self):
        plain = copy.deepcopy(VIDEO)
        del plain["1"], plain["5"]["inputs"]["start_image"]
        self.files("film", plain)
        with self.assertRaises(RunError) as refused:
            self.run_step(unattended=True)
        self.assertEqual(refused.exception.messages, ["nodes.film: " + t("card_unverified", name="My model")])
        sockets.verify("film", self.home, threading.Event())
        self.assertEqual(self.run_step(unattended=True)[2]["status"], "succeeded")
        engine = self.engine()  # its file changes after the run was accepted: the step asks again
        run_id = engine.start(workflow('  - {id: film, type: video.generate, config: {card: "card:film", prompt: A boat sails}}\n', []),
                              unattended=True, launch=False)
        self.files("film", {**plain, "99": {"class_type": "SaveVideo", "inputs": {}}})
        sent = len(self.comfy.sent)
        engine.launch(run_id)
        engine.wait(run_id, 30)
        self.assertEqual((self.key(engine.get(run_id)["nodes"]["film"]), len(self.comfy.sent)), ("card_unverified", sent))

    def test_a_trial_gives_a_start_picture_itself(self):
        self.files("film", VIDEO)
        self.assertEqual(sockets.verify("film", self.home, threading.Event())["trust"], "verified")
        self.assertIn(b"\x89PNG", self.comfy.uploads[0])

    def test_webm_is_a_video_too(self):
        self.files("film", VIDEO)
        self.comfy.files["ComfyUI_00001_.mp4"] = WEBM
        made = self.make("film", picture=self.png())
        self.assertEqual((made.path.name, made.mime), ("result.webm", "video/webm"))

    def png(self):
        path = self.tmp / "start.png"
        path.write_bytes(PNG)
        return path

    def test_a_card_that_goes_while_the_run_is_checked(self):
        flow = schema.parse(workflow('  - {id: film, type: video.generate, config: {card: "card:film", prompt: x}}\n', []))
        with mock.patch.object(needs, "missing_cards", return_value={}):
            self.assertEqual(len(needs.card_problems(flow, self.home, True)), 1)

    def test_a_missing_card_and_one_of_another_kind_are_named(self):
        with mock.patch.object(cards, "t", side_effect=lambda key, **values: f"{key} {values}"), self.assertRaises(RunError) as refused:
            self.run_step()
        self.assertEqual(refused.exception.messages, ["nodes.film: card_missing {'name': 'film'}"])
        self.files("still")
        self.assertEqual(self.key(self.run_step("card:still")[2]), "card_wrong_kind")

    def parsed(self, card):
        return schema.parse(workflow(f'  - {{id: film, type: video.generate, config: {{card: "{card}", prompt: A boat}}}}\n', []))

    def test_the_workflow_file(self):
        self.parsed("card:any-1")
        for wrong in ("film", "card:", "card:../x", "card:A"):
            with self.assertRaises(schema.WorkflowError):
                self.parsed(wrong)
        flow = self.parsed("card:film")
        self.assertEqual(list(needs.missing_cards(flow, self.home)), ["film"])
        self.files("film", VIDEO)
        self.assertEqual(needs.missing_cards(flow, self.home), {})
        self.assertEqual(needs.missing(flow, {}), {})

    def test_the_estimate_names_a_card_that_is_not_known_to_run_here(self):
        flow, cfg = self.parsed("card:film"), self.engine().provider_cfg
        self.files("film", VIDEO)
        found = estimate.estimate(flow, {}, cfg, privacy="local", home=self.home)["services"]
        self.assertEqual([(one["sent_to"], one["refused"]) for one in found], [("My model", True)])
        self.assertEqual(estimate.estimate(flow, {}, cfg)["services"][0]["sent_to"], "film")
        sockets.verify("film", self.home, threading.Event())
        self.assertEqual(estimate.estimate(flow, {}, cfg, home=self.home)["services"], [])


if __name__ == "__main__":
    unittest.main()
