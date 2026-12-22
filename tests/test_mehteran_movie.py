"""The video step (mehteran/movie.py, nodes "video.make"): scenes, subtitles, the frames' Typst source, the MP4 made with
fake Typst and FFmpeg (mehteran_fake_tools.py), the step in a run with its voices and the privacy rule, the video on
the run page (Range requests), and one real video when Typst and FFmpeg are on this computer."""

import base64
import errno
import json
import os
import struct
import subprocess
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import ai, workflow  # noqa: E402
from test_mehteran_converters import POSIX, ToolCase  # noqa: E402

from mehteran import estimate, history, movie, schema, sharing, speech, typst, video, video_media  # noqa: E402
from mehteran.web import App, make_handler  # noqa: E402


def png(width: int, height: int) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", width, height) + b"\x08\x02\x00\x00\x00"


def video_node(node_id: str, **config) -> str:
    return f"  - {{id: {node_id}, type: video.make, config: {json.dumps(config)}}}\n"


class SceneTests(unittest.TestCase):
    def test_paragraphs_are_shared_out_over_the_pictures_in_order(self):
        a, b = Path("a.png"), Path("b.png")
        self.assertEqual([(s.picture, s.text) for s in movie.scenes("One.\n\nTwo.\n\nThree.", [a, b])],
                         [(a, "One.\n\nTwo."), (b, "Three.")])
        self.assertEqual([s.text for s in movie.scenes("Only one.", [a, b])], ["Only one.", ""])
        self.assertEqual([(s.picture, s.text) for s in movie.scenes("One.\n\n\n\nTwo.", [])], [(None, "One."), (None, "Two.")])

    def test_markdown_marks_are_not_read(self):
        self.assertEqual(movie.plain("## A **bold** [link](https://example.com) and `code`"), "A bold link and code")
        self.assertEqual(movie.plain("- first\n- second"), "first second")
        self.assertEqual(movie.plain("***Both***, 这是**重要**的, _so_"), "Both, 这是重要的, so")
        self.assertEqual(movie.plain("snake_case_name is 5 * 3 * 2"), "snake_case_name is 5 * 3 * 2")

    def test_a_heading_and_a_rule_take_no_picture_of_their_own(self):
        a, b = Path("a.png"), Path("b.png")
        text = "# Harvest\n\n---\n\nFirst.\n\n* * *\n\n## Part two\n\nSecond."
        self.assertEqual([s.text for s in movie.scenes(text, [a, b])], ["Harvest\n\nFirst.", "Part two\n\nSecond."])
        self.assertEqual([s.text for s in movie.scenes("Text.\n\n# The end", [])], ["Text.", "The end"])

    def test_subtitles_are_sentences_in_parts_of_about_the_same_length(self):
        long = " ".join(["olive"] * 20) + "."  # 120 characters: two parts, not 84 and 36
        parts = movie.cues(f"Short one. {long}\n\nA heading")
        self.assertEqual(parts[0], "Short one.")
        self.assertEqual(parts[-1], "A heading")
        self.assertEqual(len(parts), 4)
        self.assertLess(abs(len(parts[1]) - len(parts[2])), 12)
        self.assertEqual(movie.cues("收获增加了。新工厂每天榨油。"), ["收获增加了。", "新工厂每天榨油。"])
        self.assertTrue(all(len(part) <= movie.CUE_CHARS for part in movie.cues("橄" * 200)))

    def test_times_are_written_as_srt_wants_them(self):
        self.assertEqual(movie.srt_time(3725.5), "01:02:05,500")
        self.assertEqual(movie.srt_time(0.0004), "00:00:00,000")

    def test_a_picture_fills_the_frame_only_when_its_shape_is_close(self):
        wide = (1280, 720)
        self.assertIn('fit: "cover"', movie.picture_markup("picture-0.png", png(1536, 864), wide))
        whole = movie.picture_markup("picture-0.png", png(1024, 1024), wide)
        self.assertIn("width: 540.0pt, height: 540.0pt", whole)
        self.assertNotIn("cover", whole)
        drawing = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"></svg>'
        self.assertIn('fit: "contain"', movie.picture_markup("picture-0.webp", b"RIFF....WEBP", wide))
        self.assertIn("block(fill: white", movie.picture_markup("picture-1.svg", drawing, wide))

    def test_every_subtitle_goes_into_typst_as_a_string(self):
        source = movie.frames_source((720, 1280), [(None, 'Say "#exec" here'), ("#place(image(\"p.png\"))", "")], "tr-TR")
        self.assertIn(typst.string('Say "#exec" here'), source)
        self.assertIn('lang: "tr"', source)
        self.assertIn("width: 540.0pt, height: 960.0pt", source)
        self.assertEqual(source.count("#pagebreak()"), 1)


VOICES = """Albert              en_US    # Hello! My name is Albert.
Daniel              en_GB    # Hello! My name is Daniel.
Eddy (English (US)) en_US    # Hello! My name is Eddy.
Eddy (Finnish (Finland)) fi_FI    # Hei! Nimeni on Eddy.
Majed               ar_001   # Hello
Meijia              zh_TW    # Hello
Samantha            en_US    # Hello! My name is Samantha.
Tingting            zh_CN    # Hello
"""


class VoiceTests(unittest.TestCase):
    def test_macos_speaks_with_a_natural_voice_of_the_language(self):
        with mock.patch.object(video.shutil, "which", side_effect=lambda name: "/usr/bin/say" if name == "say" else None), \
                mock.patch.object(video.subprocess, "check_output", return_value=VOICES):
            for lang, name in (("en", "Samantha"), ("en-GB", "Daniel"), ("ar", "Majed"), ("zh", "Tingting"), ("zh-TW", "Meijia"),
                               ("fi", "Eddy (Finnish (Finland))")):  # the only one it has
                self.assertEqual(video.narration_voice(lang), ("/usr/bin/say", name), lang)
            with self.assertRaises(ValueError):
                video.narration_voice("sq")

    def test_an_ffmpeg_without_h264_makes_mpeg4(self):
        with mock.patch.object(movie.subprocess, "run", return_value=mock.Mock(stdout=" V....D mpeg4   MPEG-4 part 2\n")):
            self.assertIn("mpeg4", movie.encoder(Path("ffmpeg")))


@unittest.skipUnless(POSIX, "the fake programs are shell scripts")
class MakeTests(ToolCase):
    def setUp(self):
        super().setUp()
        self.tool("typst", "ffmpeg")
        self.out = self.tmp / "out"

    def make(self, text, pictures=(), voice="none", **extra):
        return movie.make(text, list(pictures), voice, "en", extra.pop("shape", "wide"), extra.pop("burn", True), self.out,
                          threading.Event(), **extra)

    def test_a_silent_video_has_a_frame_per_subtitle_timed_by_reading(self):
        picture = self.tmp / "p.png"
        picture.write_bytes(png(1280, 720))
        video, subtitles = self.make("First scene. Second sentence.\n\nAnother picture-less part.", [picture])
        listing = video.read_bytes()
        self.assertEqual(listing[4:8], b"ftyp")
        self.assertEqual(listing.count(b"file 'frame-"), 4)  # one scene of three subtitles, and the last frame again
        cues = subtitles.read_text(encoding="utf-8").split("\n\n")
        self.assertTrue(cues[0].startswith("1\n00:00:00,000 --> "))
        self.assertIn("Another picture-less part.", cues[2])
        self.assertTrue((self.out / "video.vtt").read_text(encoding="utf-8").startswith("WEBVTT\n\n00:00:00.000 --> "))

    def test_a_voice_sets_the_time_of_each_scene(self):
        spoken = []

        def speak(line, mp3):
            spoken.append(line)
            mp3.write_bytes(b"ID3 fake")
        video, subtitles = self.make("One.\n\nTwo.", voice="elevenlabs", speak_cloud=speak)
        self.assertEqual(spoken, ["One.", "Two."])
        text = subtitles.read_text(encoding="utf-8")  # fake ffmpeg: one second of sound a scene, then a pause
        self.assertIn("00:00:00,000 --> 00:00:01,000\nOne.", text)
        self.assertIn("00:00:01,400 --> 00:00:02,400\nTwo.", text)

    def test_without_drawn_subtitles_a_scene_is_one_frame(self):
        video, _ = self.make("One. Two. Three.", burn=False)
        self.assertEqual(video.read_bytes().count(b"file 'frame-"), 2)

    def test_the_temporary_folder_may_be_on_another_disk(self):
        other = OSError(errno.EXDEV, "Cross-device link")
        with mock.patch.object(os, "rename", side_effect=other), mock.patch.object(os, "replace", side_effect=other):
            video_file, _ = self.make("Text.", voice="elevenlabs", speak_cloud=lambda line, mp3: mp3.write_bytes(b"ID3"))
        self.assertEqual(video_file.read_bytes()[4:8], b"ftyp")

    def test_the_cloud_voice_is_asked_only_for_what_is_still_missing(self):
        spoken = []

        def speak(line, mp3):
            spoken.append(line)
            if spoken == ["One.", "Two."]:
                raise ValueError("ElevenLabs: HTTP 500")
            mp3.write_bytes(b"ID3 fake")
        with self.assertRaisesRegex(ValueError, "HTTP 500"):
            self.make("One.\n\nTwo.", voice="elevenlabs", speak_cloud=speak)
        self.make("One.\n\nTwo.", voice="elevenlabs", speak_cloud=speak)
        self.assertEqual(spoken, ["One.", "Two.", "Two."])
        self.assertFalse((self.out / "voice").exists())
        spoken.clear()
        with self.assertRaises(movie.VideoError):  # the frames cannot be drawn: nothing is paid for
            self.make("FAIL_TYPST", voice="elevenlabs", speak_cloud=speak)
        self.assertEqual(spoken, [])

    def test_an_error_of_typst_is_shown_not_its_warnings(self):
        (self.runtime / "typst" / "typst").write_text(
            "#!/bin/sh\necho 'frames.typ:3:7: error: failed to decode image' >&2\n"
            "for i in 1 2 3 4 5 6 7 8; do echo 'frames.typ:2:16: warning: unknown font family: helvetica neue' >&2; done\nexit 1\n",
            encoding="utf-8")
        with self.assertRaisesRegex(movie.VideoError, "failed to decode image"):
            self.make("Text.")

    def test_the_track_of_the_player_is_valid_webvtt(self):
        self.make("Input --> output of a <b> tag & more.")
        self.assertIn("Input --&gt; output of a &lt;b&gt; tag &amp; more.", (self.out / "video.vtt").read_text(encoding="utf-8"))
        self.assertIn("Input --> output of a <b> tag & more.", (self.out / "video.srt").read_text(encoding="utf-8"))

    def test_an_abort_stops_between_the_scenes(self):
        abort = threading.Event()

        def speak(line, mp3):
            mp3.write_bytes(b"ID3 fake")
            abort.set()
        with self.assertRaises(InterruptedError):
            movie.make("One.\n\nTwo.", [], "elevenlabs", "en", "wide", True, self.out, abort, speak)
        self.assertFalse((self.out / "video.mp4").exists())

    def test_limits_and_missing_tools_are_clear(self):
        with self.assertRaisesRegex(movie.VideoError, "no text"):
            self.make("  \n\n ")
        with self.assertRaisesRegex(movie.VideoError, "at most 40 scenes"):
            self.make("\n\n".join(["Scene."] * 41))
        with mock.patch.object(typst, "binary", return_value=(None, None)), self.assertRaisesRegex(movie.VideoError, "Typst"):
            self.make("Text.")
        with mock.patch.object(speech, "ffmpeg", return_value=(None, None)), self.assertRaisesRegex(movie.VideoError, "FFmpeg"):
            self.make("Text.")
        (self.runtime / "typst" / "typst").write_text("#!/bin/sh\necho broken >&2\nexit 1\n", encoding="utf-8")
        with self.assertRaisesRegex(movie.VideoError, "could not be made: typst: broken"):
            self.make("Text.")
        self.assertFalse((self.out / "video.mp4").exists())


@unittest.skipUnless(POSIX, "the fake programs are shell scripts")
class RunTests(ToolCase):
    def setUp(self):
        super().setUp()
        self.tool("typst", "ffmpeg")
        self.app = App(self.engine())
        server = ThreadingHTTPServer(("127.0.0.1", 0), None)
        server.RequestHandlerClass = make_handler(self.app, server.server_address[1])
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.port = server.server_address[1]

    def get(self, run_id, rel, headers=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/runs/{run_id}/files/{rel}", headers=headers or {})
        req.add_header("X-Token", self.app.token)
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.status, res.read(), res.headers

    def run_flow(self, text, privacy=None):
        engine = self.app.engine
        run_id = engine.start(text, privacy=privacy) if privacy else engine.start(text)
        engine.wait(run_id, 30)
        return run_id, engine.get(run_id)

    def test_the_pictures_and_the_text_become_a_video_on_the_run_page(self):
        video_media.save(self.home, {"openai_key": "fixture-openai-key"})
        answer = json.dumps({"data": [{"b64_json": base64.b64encode(png(1536, 1024)).decode()}]}).encode()
        flow = workflow(ai("story", "TASK:story ANSWER=The_grove_at_dawn.")
                        + "  - {id: pic, type: image.generate, config: {source: openai, prompt: An olive grove}}\n"
                        + video_node("vid", voice="none", shape="square", lang="tr"), [("pic", "vid"), ("story", "vid")])
        with mock.patch.object(video_media, "_post", return_value=answer):
            run_id, run = self.run_flow(flow)
        self.assertEqual(run["status"], "succeeded", run["nodes"]["vid"].get("error"))
        outputs = run["nodes"]["vid"]["outputs"]
        self.assertEqual(Path(outputs["video"]).name, "video.mp4")
        status, body, headers = self.get(run_id, outputs["video"])
        self.assertEqual((status, headers["Content-Type"], headers["Accept-Ranges"]), (200, "video/mp4", "bytes"))
        self.assertIn(b"file 'frame-1.png'", body)
        status, part, headers = self.get(run_id, outputs["video"], {"Range": "bytes=4-7"})
        self.assertEqual((status, part, headers["Content-Range"]), (206, b"ftyp", f"bytes 4-7/{len(body)}"))
        _, tail, _ = self.get(run_id, outputs["video"], {"Range": "bytes=-3"})
        self.assertEqual(tail, body[-3:])
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.get(run_id, outputs["video"], {"Range": f"bytes={len(body)}-"})
        self.assertEqual(caught.exception.code, 416)
        _, srt, _ = self.get(run_id, outputs["subtitles"])
        self.assertIn(b"The grove at dawn.", srt)
        _, vtt, headers = self.get(run_id, outputs["video"].replace(".mp4", ".vtt"))
        self.assertEqual(headers["Content-Type"], "text/vtt; charset=utf-8")
        self.assertTrue(vtt.startswith(b"WEBVTT"))
        frames = (self.app.engine.run_dir(run_id) / "nodes" / "vid").iterdir()
        self.assertEqual(sorted(p.name for p in frames), ["log.txt", "video.mp4", "video.srt", "video.vtt"])

    def test_a_file_that_is_not_an_mp4_is_only_downloaded(self):
        run_id, _ = self.run_flow(workflow(video_node("vid", voice="none", script="Text."), []))
        path = self.app.engine.run_dir(run_id) / "nodes" / "vid" / "video.mp4"
        path.write_bytes(b"<html>not a video</html>")
        _, _, headers = self.get(run_id, "nodes/vid/video.mp4")
        self.assertEqual(headers["Content-Type"], "application/octet-stream")

    def test_elevenlabs_needs_its_key_only_and_is_refused_when_only_local_models_may_run(self):
        flow = workflow(video_node("vid", voice="elevenlabs", script="Hola.", lang="es"), [])
        with mock.patch.object(video_media, "_post") as post:
            _, run = self.run_flow(flow)
            self.assertIn("ElevenLabs needs an API key", run["nodes"]["vid"]["error"])
            video_media.save(self.home, {"elevenlabs_key": "fixture-elevenlabs-key"})
            _, run = self.run_flow(flow, privacy="local")
            self.assertIn("only local models", run["nodes"]["vid"]["error"])
            post.assert_not_called()
            post.return_value = b"ID3 fake"
            _, run = self.run_flow(flow)
        self.assertEqual(run["status"], "succeeded", run["nodes"]["vid"].get("error"))
        self.assertEqual(post.call_args[0][2]["language_code"], "es")
        self.assertEqual(post.call_args[0][1], {"xi-api-key": "fixture-elevenlabs-key"})

    def test_the_narration_language_is_the_workflows(self):
        video_media.save(self.home, {"elevenlabs_key": "fixture-elevenlabs-key"})
        flow = workflow(video_node("vid", voice="elevenlabs", script="Hallo."), [],
                        inputs="  - {id: language, type: language, default: de}\n")
        with mock.patch.object(video_media, "_post", return_value=b"ID3 fake") as post:
            self.run_flow(flow)
        self.assertEqual(post.call_args[0][2]["language_code"], "de")
        _, run = self.run_flow(workflow(video_node("vid", voice="none", script="Hallo.", lang="German"), []))
        self.assertIn("'German' is not a known language code", run["nodes"]["vid"]["error"])

    def test_the_video_is_a_result_also_when_the_outputs_do_not_name_it(self):
        flow = workflow(ai("story", "TASK:story ANSWER=A_story.") + video_node("vid", voice="none"), [("story", "vid")])
        _, run = self.run_flow(flow + "outputs:\n  - {id: result, from: story.text}\n")
        self.assertEqual([name for name, _ in history.results(self.app.engine, run)], ["result.md", "video.mp4", "video.srt"])
        _, run = self.run_flow(flow + "outputs:\n  - {id: film, from: vid.video}\n")
        self.assertEqual([name for name, _ in history.results(self.app.engine, run)], ["video.mp4", "video.srt"])

    def test_what_a_run_needs_and_pays_is_known_before_it(self):
        wf = schema.parse(workflow("  - {id: pic, type: image.generate, config: {source: gemini, prompt: A tree}}\n"
                                   + video_node("vid", voice="elevenlabs") + video_node("quiet", script="Text."),
                                   [("pic", "vid")]))
        found = estimate.estimate(wf, {}, self.app.engine.provider_cfg)
        self.assertEqual([(s["node"], s["sent_to"], s["refused"]) for s in found["services"]],
                         [("pic", "Gemini", False), ("vid", "ElevenLabs", False)])
        self.assertEqual(estimate.estimate(wf, {}, self.app.engine.provider_cfg, privacy="local")["refused"], 2)
        self.assertEqual(sharing._local_tools(wf), ["typst"])
        for problem in (None, ValueError("no voice")):
            with mock.patch.object(video, "narration_voice", side_effect=problem):
                req = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/narration-voice/sq", headers={"X-Token": self.app.token})
                with urllib.request.urlopen(req, timeout=30) as res:
                    self.assertEqual("'sq'" in json.loads(res.read())["problem"], problem is not None)

    def test_a_video_step_needs_no_connected_text(self):
        text = workflow(video_node("vid", script="A typed narration."), [])  # and its video is always a result
        self.assertEqual([w.key for w in schema.warnings(schema.parse(text))], [])
        text = workflow("  - {id: pic, type: image.generate, config: {source: openai, prompt: A tree}}\n" + video_node("vid"),
                        [("pic", "vid")]) + "outputs:\n  - {id: film, from: vid.video}\n"
        self.assertEqual([w.key for w in schema.warnings(schema.parse(text))], ["warn_step_no_input"])  # pictures, no text


@unittest.skipUnless(typst.binary()[0] and speech.ffmpeg()[0], "Typst and FFmpeg are not on this computer")
class RealTests(unittest.TestCase):
    def test_a_real_video_plays(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            drawing = Path(tmp) / "chart.svg"
            drawing.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><rect x="50" y="100" '
                               'width="80" height="150" fill="#2563eb"/></svg>', encoding="utf-8")
            video, _ = movie.make("Sales rose.\n\nThe end.", [drawing], "none", "en", "tall", True, Path(tmp) / "out",
                                  threading.Event())
            probe = subprocess.run([str(speech.ffmpeg()[0]), "-hide_banner", "-i", str(video)], capture_output=True,
                                   text=True).stderr
        self.assertIn("Video: ", probe)
        self.assertIn("720x1280", probe)
        self.assertIn("Audio: aac", probe)


if __name__ == "__main__":
    unittest.main()
