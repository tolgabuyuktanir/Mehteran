"""The image step (mehteran/images.py, nodes "image.generate"): cloud requests and answers, the diagram's SVG cleaning,
the privacy rule, the schema rule and a run from the step to the picture on the run page."""

import base64
import json
import os
import sys
import threading
import unittest
import urllib.request
from dataclasses import replace
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, ai, workflow  # noqa: E402

from mehteran import artifacts, cards, images, imagegen, localtools, policy, schema, sockets, video_media  # noqa: E402
from mehteran.request import Request  # noqa: E402
from mehteran.web import App, make_handler  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
KEYS = {"openai_key": "fixture-openai-key", "gemini_key": "fixture-gemini-key"}


def image_node(node_id: str, source: str, prompt: str, **extra) -> str:
    more = "".join(f", {k}: {v}" for k, v in extra.items())
    return (f"  - {{id: {node_id}, type: image.generate, config: {{source: {source}, prompt: {json.dumps(prompt)}{more}}}}}\n")

BINARY = imagegen.binary  # HomeCase hides what this computer has installed


class CloudTests(HomeCase):
    def call(self, source, answer, shape="wide", config=KEYS):
        sent = []

        def post(url, headers, payload, service, abort):
            sent.append((url, headers, payload))
            return json.dumps(answer).encode()
        with mock.patch.object(video_media, "_post", side_effect=post):
            return images.cloud(source, "A lighthouse at dawn", shape, threading.Event(), config), sent

    def test_openai_asks_for_the_shape_and_reads_the_picture(self):
        (data, ext), sent = self.call("openai", {"data": [{"b64_json": base64.b64encode(PNG).decode()}]})
        self.assertEqual((data, ext), (PNG, "png"))
        url, headers, payload = sent[0]
        self.assertEqual(url, "https://api.openai.com/v1/images/generations")
        self.assertEqual(headers["Authorization"], "Bearer fixture-openai-key")
        self.assertEqual((payload["model"], payload["size"], payload["prompt"]), (images.OPENAI_MODEL, "1536x864", "A lighthouse at dawn"))

    def test_gemini_answers_of_both_shapes_are_read(self):
        encoded = base64.b64encode(PNG).decode()
        interaction = {"id": "i1", "steps": [{"type": "thought"}, {"type": "model_output", "content": [
            {"type": "text", "text": "Here it is"}, {"type": "image", "mime_type": "image/png", "data": encoded}]}]}
        older = {"candidates": [{"content": {"parts": [{"text": "x"}, {"inlineData": {"mimeType": "image/png", "data": encoded}}]}}]}
        for answer in (interaction, older):
            (data, ext), sent = self.call("gemini", answer, "tall")
            self.assertEqual((data, ext), (PNG, "png"))
        url, headers, payload = sent[0]
        self.assertTrue(url.endswith("/v1beta/interactions"))
        self.assertEqual(headers["x-goog-api-key"], "fixture-gemini-key")
        self.assertEqual(payload["response_format"]["aspect_ratio"], "9:16")

    def test_a_missing_key_or_a_wrong_answer_is_a_clear_error(self):
        with self.assertRaisesRegex(images.ImageError, "Setup"):
            self.call("gemini", {}, config={})
        for answer in ({"steps": [{"content": [{"type": "text", "text": "I cannot draw that."}]}]},
                       {"data": [{"b64_json": base64.b64encode(b"<html>").decode()}]}):
            with self.assertRaisesRegex(images.ImageError, "did not return an image"):
                self.call("gemini" if "steps" in answer else "openai", answer)


class SvgTests(HomeCase):
    def test_only_shapes_text_and_styles_stay(self):
        answer = ('Sure:\n<svg viewBox="0 0 10 10" onload="x()"><script>x()</script><foreignObject><p>hi</p></foreignObject>'
                  '<defs><marker id="m"><path d="M0 0L5 5"/></marker></defs>'
                  '<line x1="0" y1="0" x2="5" y2="5" marker-end="url(#m)" onclick="y()"/>'
                  '<use href="#m"/><use href="https://example.com/s.svg#a"/><image href="data:image/png;base64,AAAA"/>'
                  '<text x="1" y="9" style="font-size: 3px">Ä <tspan fill="red">b</tspan> c</text></svg> done')
        clean = images.svg_clean(answer).decode()
        for gone in ("script", "onload", "onclick", "foreignObject", "example.com", "image", "data:", "<p>"):
            self.assertNotIn(gone, clean)
        for kept in ('marker-end="url(#m)"', '<use href="#m"', "Ä <tspan", "b</tspan> c</text>", 'viewBox="0 0 10 10"'):
            self.assertIn(kept, clean)
        self.assertTrue(clean.startswith('<?xml version="1.0" encoding="UTF-8"?>\n<svg '))
        self.assertIn('xmlns="http://www.w3.org/2000/svg"', clean)

    def test_an_answer_without_a_drawing_is_refused(self):
        for answer in ("I cannot draw.", "<svg><g></svg>", '<!DOCTYPE svg [<!ENTITY a "b">]><svg>&a;</svg>'):
            with self.assertRaises(images.ImageError):
                images.svg_clean(answer)


class SchemaTests(unittest.TestCase):
    def test_a_diagram_needs_a_model(self):
        with self.assertRaises(schema.WorkflowError) as caught:
            schema.parse(workflow(image_node("pic", "diagram", "A flow chart"), []))
        self.assertEqual([p.where for p in caught.exception.problems], ["nodes.pic.config.provider"])
        schema.parse(workflow(image_node("pic", "diagram", "A flow chart", provider="fake"), []))
        schema.parse(workflow(image_node("pic", "openai", "A photo"), []))

    def test_an_image_step_needs_no_connected_text(self):
        # Its description is enough: the editor must not say that it has no text to work on.
        text = workflow(image_node("pic", "openai", "A photo"), []) + "outputs:\n  - {id: picture, from: pic.image}\n"
        keys = [w.key for w in schema.warnings(schema.parse(text))]
        self.assertEqual(keys, [])

    def test_the_diagram_asks_for_a_description_read_to_people_who_cannot_see_it(self):
        prompt = images.diagram_prompt("A flow chart of an olive harvest", "wide")
        self.assertIn("<desc>", prompt)
        self.assertIn('viewBox="0 0 1536 864"', prompt)


class RunTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.app = App(self.engine())
        server = ThreadingHTTPServer(("127.0.0.1", 0), None)
        server.RequestHandlerClass = make_handler(self.app, server.server_address[1])
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.port = server.server_address[1]

    def get(self, run_id, rel, download=False):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/runs/{run_id}/files/{rel}" + ("?download=1" if download else ""))
        req.add_header("X-Token", self.app.token)
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.read(), res.headers

    def test_a_diagram_of_the_connected_text_is_cleaned_and_shown(self):
        engine = self.app.engine
        flow = workflow(ai("facts", "TASK:facts ANSWER=Sales_rose_in_2026") + image_node("pic", "diagram", "Draw the facts as a chart", provider="fake",
                                                                                          shape="wide"), [("facts", "pic")])
        run_id = engine.start(flow)
        self.assertEqual(engine.wait(run_id, 30), "succeeded", engine.get(run_id)["nodes"]["pic"].get("error"))
        rel = engine.get(run_id)["nodes"]["pic"]["outputs"]["image"]
        self.assertTrue(rel.endswith("image.svg"))
        prompt = (engine.run_dir(run_id) / "nodes" / "pic" / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 1536 864"', prompt)
        self.assertIn("Sales rose in 2026", prompt)
        body, headers = self.get(run_id, rel)
        self.assertEqual(headers["Content-Type"], "image/svg+xml")
        self.assertIn("sandbox", headers.get_all("Content-Security-Policy"))
        for gone in (b"script", b"onload", b"example.com", b"javascript", b"<image"):
            self.assertNotIn(gone, body)
        self.assertIn(b'fill="url(#g)"', body)
        self.assertIn(b"Sales <tspan", body)
        _, headers = self.get(run_id, rel, download=True)
        self.assertEqual(headers["Content-Type"], "application/octet-stream")

    def test_a_cloud_picture_is_saved_and_shown(self):
        video_media.save(self.home, KEYS)
        answer = json.dumps({"data": [{"b64_json": base64.b64encode(PNG).decode()}]}).encode()
        with mock.patch.object(video_media, "_post", return_value=answer) as post:
            run_id = self.app.engine.start(workflow(image_node("pic", "openai", "A red apple"), []))
            self.assertEqual(self.app.engine.wait(run_id, 30), "succeeded")
        self.assertEqual(post.call_args[0][2]["prompt"], "A red apple")
        body, headers = self.get(run_id, self.app.engine.get(run_id)["nodes"]["pic"]["outputs"]["image"])
        self.assertEqual((body, headers["Content-Type"]), (PNG, "image/png"))

    def test_a_cloud_source_is_refused_when_only_local_models_may_run(self):
        video_media.save(self.home, KEYS)
        with mock.patch.object(video_media, "_post") as post:
            run_id = self.app.engine.start(workflow(image_node("pic", "gemini", "A red apple"), []), privacy="local")
            self.assertEqual(self.app.engine.wait(run_id, 30), "failed")
        post.assert_not_called()
        self.assertIn("Gemini", self.app.engine.get(run_id)["nodes"]["pic"]["error"])
        self.assertIn("only local models", self.app.engine.get(run_id)["nodes"]["pic"]["error"])


class LocalTests(RunTests):
    """The "local" source: stable-diffusion.cpp, faked by mehteran_fake_sdcli.py (run through the real localtools.run)."""

    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ, {"MEHTERAN_RUNTIME_ROOT": str(self.tmp / "code")})
        env.start()
        self.addCleanup(env.stop)
        self.fake = Path(__file__).resolve().parent / "mehteran_fake_sdcli.py"
        self.seen = self.fake.parent / "args.json"
        self.addCleanup(self.seen.unlink, True)

    def installed(self):
        real_run = localtools.run
        return (mock.patch.object(imagegen, "binary", return_value=(Path("sd-cli"), "mehteran")),
                mock.patch.object(imagegen, "models_ready", return_value=True),
                mock.patch.object(imagegen, "run", side_effect=lambda argv, *a, **k: real_run(
                    [sys.executable, str(self.fake), *argv[1:]], *a, **{**k, "cwd": None})))

    def start(self, prompt):
        flow = workflow(ai("scene", "TASK:scene ANSWER=A_lighthouse_at_dawn") + image_node("pic", "local", prompt, shape="wide"),
                        [("scene", "pic")])
        return self.app.engine.start(flow)

    def test_a_picture_is_drawn_here_also_when_only_local_models_may_run(self):
        binary, ready, run = self.installed()
        with binary, ready, run:
            alone = self.app.engine.start(workflow(image_node("pic", "local", "A red apple"), []), privacy="local")
            self.assertEqual(self.app.engine.wait(alone, 30), "succeeded", self.app.engine.get(alone)["nodes"]["pic"].get("error"))
            run_id = self.start("Draw the scene")
            self.assertEqual(self.app.engine.wait(run_id, 30), "succeeded", self.app.engine.get(run_id)["nodes"]["pic"].get("error"))
        args = json.loads(self.seen.read_text(encoding="utf-8"))
        self.assertEqual(args[args.index("-W") + 1:args.index("-W") + 4], ["1344", "-H", "768"])
        self.assertEqual(args[args.index("--steps") + 1], "8")
        self.assertTrue(args[args.index("--diffusion-model") + 1].endswith("z_image_turbo-Q4_K.gguf"))
        self.assertEqual(args[args.index("-p") + 1], "Draw the scene\n\nA lighthouse at dawn")
        body, headers = self.get(run_id, self.app.engine.get(run_id)["nodes"]["pic"]["outputs"]["image"])
        self.assertEqual(headers["Content-Type"], "image/png")
        self.assertTrue(body.startswith(b"\x89PNG"))

    def test_a_missing_tool_and_a_failure_are_clear(self):
        run_id = self.start("Draw the scene")
        self.assertEqual(self.app.engine.wait(run_id, 30), "failed")
        self.assertIn("Setup", self.app.engine.get(run_id)["nodes"]["pic"]["error"])
        binary, ready, run = self.installed()
        with binary, ready, run:
            run_id = self.start("FAIL to draw")
            self.assertEqual(self.app.engine.wait(run_id, 30), "failed")
        self.assertIn("fake out of memory", self.app.engine.get(run_id)["nodes"]["pic"]["error"])

    def test_install_takes_the_pinned_files_and_skips_what_is_there(self):
        files = tuple((flag, repo, rev, name, sha, 5) for flag, repo, rev, name, sha, _ in imagegen.MODEL_FILES)
        got = []

        def archive(url, sha256, target):
            got.append((url, sha256))
            target.mkdir(parents=True)
            (target / localtools.exe("sd-cli")).write_text("program", encoding="utf-8")

        def download(url, dest, sha256):
            got.append((url, sha256))
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(b"12345")
        with mock.patch.object(imagegen, "binary", BINARY), mock.patch.object(imagegen, "MODEL_FILES", files), \
                mock.patch.object(imagegen, "install_archive", side_effect=archive), \
                mock.patch.object(imagegen, "download_verified", side_effect=download), \
                mock.patch.object(imagegen, "platform_key", return_value=("darwin", "arm64")), mock.patch("sys.stdout"):
            self.assertFalse(imagegen.status()["installed"])
            imagegen.install()
            self.assertTrue(imagegen.status()["installed"])
            imagegen.install()  # nothing is missing: nothing is downloaded again
        self.assertEqual(len(got), 4)
        self.assertEqual(got[0], (f"{imagegen.RELEASE}/{imagegen.ASSETS[('darwin', 'arm64')][0]}", imagegen.ASSETS[("darwin", "arm64")][1]))
        self.assertEqual(got[1], ("https://huggingface.co/leejet/Z-Image-Turbo-GGUF/resolve/c61c0e422dc8b541b7548cf33a4ef8302b0f8085/"
                                  "z_image_turbo-Q4_K.gguf", files[0][4]))


class MakeTests(HomeCase):
    """images.make: the one way to a picture, for the step and for a chat. The drawing is a fake."""

    LOCAL, OPENAI, GEMINI = images.CARDS

    def setUp(self):
        super().setUp()
        self.running, self.drawn = 0, []
        self.started, self.go_on = threading.Semaphore(0), threading.Event()
        self.go_on.set()
        generate = mock.patch.object(imagegen, "generate", side_effect=self.generate)
        self.fake = generate.start()
        self.addCleanup(generate.stop)

    def generate(self, prompt, shape, abort, timeout):
        self.running += 1
        self.drawn.append((prompt, self.running))
        self.started.release()
        try:
            while not self.go_on.wait(0.01):
                if abort.is_set():
                    raise InterruptedError()
            if prompt == "FAIL":
                raise localtools.ToolError("fake failure")
            return PNG
        finally:
            self.running -= 1

    def make(self, card=LOCAL, prompt="A red apple", name="apple", abort=None, emit=None, **limits):
        return images.make(Request(**limits), card, prompt, "wide", self.tmp / "out", name, self.home, abort or threading.Event(), emit)

    def in_thread(self, prompt, abort):
        result = []

        def work():
            try:
                result.append(self.make(prompt=prompt, name=prompt, abort=abort))
            except Exception as err:  # noqa: BLE001 - checked by the test
                result.append(err)
        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        return thread, result

    def test_the_picture_its_origin_and_the_events(self):
        events = []
        made = self.make(privacy="local", timeout=90, emit=lambda kind, **data: events.append((kind, data)))
        self.assertEqual(made, artifacts.Artifact("image", self.tmp / "out" / "apple.png", "image/png", "image-local", "local"))
        self.assertEqual(made.path.read_bytes(), PNG)
        self.assertEqual(events, [("progress", {"text": "Drawing the picture on this computer…"}), ("artifact", {"artifact": made})])
        self.assertEqual(self.fake.call_args.args[3], 90)

    def test_a_card_that_became_cloud_or_paid_is_refused_right_before_the_work(self):
        for change, limits, why in (({"runs": "cloud"}, {"privacy": "local"}, "chat_privacy_refused"), ({"cost": "paid"}, {}, "card_paid_refused")):
            now = replace(self.LOCAL, **change)
            self.assertIsNone(policy.check(Request(**limits), self.LOCAL))  # when the request was accepted
            with self.subTest(why), mock.patch.object(images, "CARDS", (now,)), self.assertRaises(images.ImageError) as caught:
                self.make(**limits)
            self.assertEqual(getattr(caught.exception.args[0], "key", caught.exception.args[0]), why)
        self.fake.assert_not_called()

    def test_a_card_that_changes_while_the_work_waits_is_refused(self):
        self.go_on.clear()
        first, _ = self.in_thread("first", threading.Event())
        self.assertTrue(self.started.acquire(timeout=10))
        second, result = self.in_thread("second", threading.Event())
        with mock.patch.object(images, "CARDS", (replace(self.LOCAL, cost="paid"),)):
            self.go_on.set()
            first.join(10)
            second.join(10)
        self.assertIsInstance(result[0], images.ImageError)
        self.assertEqual([prompt for prompt, _ in self.drawn], ["first"])

    def test_a_paid_source_runs_only_when_that_card_is_allowed(self):
        video_media.save(self.home, KEYS)
        answer = json.dumps({"data": [{"b64_json": base64.b64encode(PNG).decode()}]}).encode()
        with mock.patch.object(video_media, "_post", return_value=answer) as post:
            for allowed in ((), {self.GEMINI.id}):
                with self.assertRaises(images.ImageError):
                    self.make(self.OPENAI, allow_paid=allowed)
            post.assert_not_called()
            self.assertEqual(self.make(self.OPENAI, allow_paid={self.OPENAI.id}).made_by, "image-openai")

    def test_the_second_drawing_waits_for_the_first(self):
        self.go_on.clear()
        threads = [self.in_thread(prompt, threading.Event()) for prompt in ("first", "second")]
        self.assertTrue(self.started.acquire(timeout=10))
        self.assertFalse(self.started.acquire(timeout=0.4))
        self.go_on.set()
        for thread, result in threads:
            thread.join(10)
            self.assertIsInstance(result[0], artifacts.Artifact)
        self.assertEqual([running for _, running in self.drawn], [1, 1])

    def test_a_stop_ends_the_wait_and_leaves_the_first_alone(self):
        self.go_on.clear()
        first, drawn = self.in_thread("first", threading.Event())
        self.assertTrue(self.started.acquire(timeout=10))
        abort = threading.Event()
        second, stopped = self.in_thread("second", abort)
        second.join(0.3)
        self.assertTrue(second.is_alive())
        abort.set()
        second.join(1)
        self.assertFalse(second.is_alive())
        self.assertIsInstance(stopped[0], InterruptedError)
        self.assertTrue(first.is_alive())
        self.go_on.set()
        first.join(10)
        self.assertIsInstance(drawn[0], artifacts.Artifact)
        self.assertEqual([prompt for prompt, _ in self.drawn], ["first"])

    def test_the_next_drawing_begins_after_a_failure_or_a_stop(self):
        with self.assertRaises(localtools.ToolError):
            self.make(prompt="FAIL")
        self.go_on.clear()
        abort = threading.Event()
        thread, result = self.in_thread("stopped", abort)
        self.started.acquire(timeout=10)
        self.started.acquire(timeout=10)
        abort.set()
        thread.join(10)
        self.assertIsInstance(result[0], InterruptedError)
        self.go_on.set()
        self.assertEqual(self.make().kind, "image")

    def test_ready_says_what_is_missing(self):
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "", "GEMINI_API_KEY": ""}):
            self.assertIn("API key", cards.ready(self.GEMINI, self.home))
            video_media.save(self.home, KEYS)
            self.assertIsNone(cards.ready(self.GEMINI, self.home))
        for program, models in ((None, True), (Path("sd-cli"), False), (Path("sd-cli"), True)):
            with mock.patch.object(imagegen, "binary", return_value=(program, None)), \
                    mock.patch.object(imagegen, "models_ready", return_value=models):
                self.assertEqual(cards.ready(self.LOCAL, self.home) is None, bool(program and models))


class StepTests(HomeCase):
    """What the step asks sockets.make for."""

    def test_a_step_allows_only_the_paid_source_that_it_names(self):
        engine, asked = self.engine(), {}

        def make(request, card, prompt, shape, folder, name, *rest):
            asked[card.connect["source"]] = request
            (folder / f"{name}.png").write_bytes(PNG)
            return artifacts.Artifact("image", folder / f"{name}.png", "image/png", card.id, request.privacy)
        with mock.patch.object(sockets, "make", side_effect=make):
            for source, privacy in (("openai", ""), ("gemini", ""), ("local", "local")):
                run_id = engine.start(workflow(image_node("pic", source, "A red apple", shape="wide"), []), privacy=privacy)
                self.assertEqual(engine.wait(run_id, 30), "succeeded")
        self.assertEqual({source: (set(r.allow_paid), r.privacy, r.origin) for source, r in asked.items()}, {
            "openai": ({"image-openai"}, "", "run"), "gemini": ({"image-gemini"}, "", "run"), "local": (set(), "local", "run")})

    def test_a_refusal_keeps_its_key_so_that_it_can_be_shown_in_another_language(self):
        engine = self.engine()
        run_id = engine.start(workflow(image_node("pic", "openai", "A red apple"), []), privacy="local")
        self.assertEqual(engine.wait(run_id, 30), "failed")
        self.assertEqual(engine.get(run_id)["nodes"]["pic"]["error_key"], "privacy_refused")

    def test_a_missing_tool_keeps_its_key_so_that_the_run_page_offers_it(self):
        engine = self.engine()
        with mock.patch.object(imagegen, "binary", return_value=(None, None)):
            run_id = engine.start(workflow(image_node("pic", "local", "A red apple"), []))
            self.assertEqual(engine.wait(run_id, 30), "failed")
        info = engine.get(run_id)["nodes"]["pic"]
        self.assertEqual((info["error_key"], info["needs"]), ("image_local_missing", "image"))

    def test_the_timeout_of_a_step_keeps_its_message(self):
        def draw(prompt, shape, abort, timeout):
            self.assertGreater(timeout, 1)
            abort.wait(20)
            raise InterruptedError()
        engine = self.engine()
        step = image_node("pic", "local", "A red apple").replace("config:", "timeout: 1, retries: 0, config:")
        with mock.patch.object(imagegen, "generate", side_effect=draw):
            run_id = engine.start(workflow(step, []))
            self.assertEqual(engine.wait(run_id, 30), "failed")
        self.assertEqual(engine.get(run_id)["nodes"]["pic"]["error_key"], "node_timeout")


if __name__ == "__main__":
    unittest.main()
