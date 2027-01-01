"""Mehteran web server: Host and token checks, limits, path traversal, uploads, and a run from start to download."""

import json
import socket
import sys
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase  # noqa: E402

from mehteran import web  # noqa: E402
from mehteran.web import App, make_handler  # noqa: E402


class WebTests(HomeCase):
    def test_rerun_uses_saved_yaml_after_template_removal(self):
        from mehteran_support import ai, workflow
        engine = self.app.engine
        yaml = workflow(ai("a", "TASK:original"), [])
        old = engine.start(yaml, template="user:test-flow")
        self.assertEqual(engine.wait(old, 30), "succeeded")
        self.assertEqual(self.json("POST", f"/api/runs/{old}/estimate", {})[0], 200)
        status, data = self.json("POST", "/api/runs", {"from_run": old, "template": "user:missing"})
        self.assertEqual(status, 200, data)
        self.assertEqual(engine.wait(data["id"], 30), "succeeded")
        self.assertEqual(engine.get(data["id"])["workflow_yaml"], yaml)
        self.assertEqual(self.tags(), ["original", "original"])

    def setUp(self):
        super().setUp()
        self.app = App(self.engine())
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), None)
        self.port = self.server.server_address[1]
        self.server.RequestHandlerClass = make_handler(self.app, self.port)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, method, path, body=None, raw=None, token=True, host=None, lang="en"):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method)
        if token:
            req.add_header("X-Token", self.app.token if token is True else token)
        if host:
            req.add_header("Host", host)
        req.add_header("X-Lang", lang)
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                return res.status, res.read(), res.headers
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read(), e.headers

    def json(self, *args, **kwargs):
        status, body, _ = self.call(*args, **kwargs)
        return status, json.loads(body)

    def test_video_settings_are_write_only_and_support_environment_fallback(self):
        import os
        from mehteran import video_media

        url = "/api/video-settings"
        updates = {"openai_key": "fixture-openai-key", "gemini_key": "fixture-gemini-key", "elevenlabs_key": "fixture-eleven-key",
                   "voice_id": "FixtureVoiceId01"}
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-environment-key", "GEMINI_API_KEY": "",
                                          "ELEVENLABS_API_KEY": "", "MEHTERAN_VIDEO_VOICE_ID": ""}):
            self.assertEqual(self.json("GET", url, token=False)[0], 403)
            self.assertEqual(self.json("PUT", url, updates, token=False)[0], 403)
            status, response = self.json("PUT", url, updates)
            self.assertEqual(status, 200)
            self.assertEqual(response["sources"], {key: "saved" for key in updates})
            self.assertEqual(response["voice_id"], updates["voice_id"])
            self.assertNotIn(updates["openai_key"], json.dumps(response))
            self.assertNotIn(updates["elevenlabs_key"], json.dumps(self.json("GET", url)[1]))
            self.assertNotIn(updates["gemini_key"], json.dumps(self.json("GET", url)[1]))
            self.assertEqual(video_media.credentials(self.home), updates)
            file = self.home / "configurations" / video_media.SETTINGS_FILE
            if sys.platform != "win32":
                self.assertEqual(file.stat().st_mode & 0o777, 0o600)
            self.assertEqual(self.json("PUT", url, {"voice_id": "invalid/value", "openai_key": "fixture-other-key"})[0], 400)
            self.assertEqual(video_media.credentials(self.home), updates)
            status, removed = self.json("PUT", url, {"openai_key": None, "voice_id": None})
            self.assertEqual(status, 200)
            self.assertEqual(removed["sources"]["openai_key"], "environment")
            self.assertEqual(removed["voice_id"], video_media.DEFAULT_VOICE)
            self.assertEqual(video_media.credentials(self.home)["openai_key"], "fixture-environment-key")

    def test_restart_stops_the_server_only_when_nothing_runs(self):
        fake = mock.Mock()
        self.assertEqual(self.json("POST", "/api/restart", {})[0], 409)  # no server of serve() to stop
        self.app.server = fake
        with mock.patch.object(self.app.engine, "busy", return_value=True):
            status, body = self.json("POST", "/api/restart", {})
        self.assertEqual(status, 409)
        self.assertIn("run", body["error"].lower())
        self.assertFalse(self.app.restart_wanted)
        self.assertEqual(self.call("POST", "/api/restart", {}, token="wrong")[0], 403)
        status, body = self.json("POST", "/api/restart", {})
        self.assertEqual((status, body), (200, {"restarting": True}))
        self.assertTrue(self.app.restart_wanted)
        time.sleep(0.6)
        fake.shutdown.assert_called_once()

    def test_page_carries_token_and_safe_headers(self):
        status, body, headers = self.call("GET", "/", token=False)
        self.assertEqual(status, 200)
        self.assertIn(self.app.token.encode(), body)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertIn("default-src 'none'", headers["Content-Security-Policy"])
        self.assertEqual(self.call("GET", "/app.js", token=False)[0], 200)
        self.assertEqual(self.call("GET", "/../web.py", token=False)[0], 404)

    def test_token_and_host_are_required(self):
        self.assertEqual(self.json("GET", "/api/templates", token=False)[0], 403)
        self.assertEqual(self.json("GET", "/api/templates", token="wrong")[0], 403)
        status, data = self.json("GET", "/api/templates", host="evil.example:80")
        self.assertEqual(status, 403)
        self.assertEqual(data["error"], "Address not allowed.")
        self.assertEqual(self.call("GET", "/", token=False, host="attacker.test")[0], 403)
        self.assertEqual(self.json("GET", "/api/templates", host=f"localhost:{self.port}")[0], 200)
        # The query token (used by download links) is checked the same way.
        self.assertEqual(self.call("GET", "/api/templates?token=nope", token=False)[0], 403)
        self.assertEqual(self.call("GET", f"/api/templates?token={self.app.token}", token=False)[0], 200)
        _, data = self.json("GET", "/api/templates", token=False, lang="tr")
        self.assertIn("Oturum anahtarı", data["error"])

    def test_a_refusal_arrives_although_the_body_was_not_read(self):
        # closed with unread data, the connection is reset and the client gets an error in place of the answer
        body = b" " * 300_000
        for _ in range(10):
            with socket.create_connection(("127.0.0.1", self.port), timeout=10) as client:
                client.sendall(b"POST /api/chat HTTP/1.1\r\nHost: evil.example\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
                answer = b""
                while piece := client.recv(65536):
                    answer += piece
            self.assertIn(b" 403 ", answer.split(b"\r\n")[0])

    def test_json_limit(self):
        with mock.patch.object(web, "JSON_LIMIT", 100):
            status, data = self.json("POST", "/api/validate", body={"yaml": "x" * 500})
        self.assertEqual(status, 413)
        self.assertEqual(self.json("POST", "/api/validate", raw=b"[1, 2]")[0], 400)
        self.assertEqual(self.json("POST", "/api/validate", raw=b"{not json")[0], 400)

    def test_uploads_are_checked_and_names_sanitised(self):
        status, data = self.json("PUT", "/api/uploads?file=../../../etc/evil.md", raw=b"# hello")
        self.assertEqual(status, 200)
        stored = list((self.home / "executions" / ".uploads" / data["upload"]).iterdir())
        self.assertEqual([p.name for p in stored], ["evil.md"])
        self.assertEqual(self.json("PUT", "/api/uploads?file=run.exe", raw=b"MZ")[0], 400)
        self.assertEqual(self.json("PUT", "/api/uploads?file=a.md", raw=b"")[0], 413)
        with mock.patch.object(web, "UPLOAD_LIMIT", 10):
            self.assertEqual(self.json("PUT", "/api/uploads?file=a.md", raw=b"x" * 50)[0], 413)
        status, data = self.json("POST", "/api/runs", body={"template": "builtin:document-comparison",
                                                            "files": {"documents": "../../databases"}})
        self.assertEqual(status, 400)

    def run_comparison(self) -> str:
        uploads = []
        for name, text in (("old.md", "Notice: 30 days."), ("new.md", "Notice: 7 days.")):
            status, data = self.json("PUT", f"/api/uploads?file={name}", raw=text.encode())
            self.assertEqual(status, 200)
            uploads.append(data["upload"])
        status, data = self.json("POST", "/api/runs", body={
            "template": "builtin:document-comparison", "files": {"documents": uploads},
            "values": {"mode": "pair", "language": "en", "model": "fake/small@high", "writer_model": "claude"}})
        self.assertEqual(status, 200, data)
        return data["id"]

    def test_run_from_upload_to_download(self):
        status, items = self.json("GET", "/api/templates")
        self.assertLessEqual({"builtin:academic-paper-review", "builtin:document-comparison"}, {i["ref"] for i in items})
        run_id = self.run_comparison()
        end = time.time() + 60
        while time.time() < end:
            status, run = self.json("GET", f"/api/runs/{run_id}")
            if run["status"] in ("succeeded", "failed"):
                break
            time.sleep(0.2)
        self.assertEqual(run["status"], "succeeded", run.get("error"))
        self.assertEqual(run["providers"]["compare"], "fake/small@high")
        self.assertNotIn("provider_cfg", run)
        docx = next(o for o in run["outputs"] if o["id"] == "report_docx")["path"]
        status, body, headers = self.call("GET", f"/api/runs/{run_id}/files/{docx}?download=1&token={self.app.token}", token=False)
        self.assertEqual(status, 200)
        self.assertEqual(body[:2], b"PK")
        self.assertIn("attachment", headers["Content-Disposition"])
        # Model-written HTML is never rendered by this server, only downloaded.
        html = next(o for o in run["outputs"] if o["id"] == "report_html")["path"]
        status, _, headers = self.call("GET", f"/api/runs/{run_id}/files/{html}")
        self.assertIn("attachment", headers["Content-Disposition"])
        status, body, headers = self.call("GET", f"/api/runs/{run_id}/files/nodes/compare/text.md")
        self.assertTrue(headers["Content-Type"].startswith("text/plain"))
        self.assertIn(b"## Answer", body)
        status, runs = self.json("GET", "/api/runs")
        self.assertEqual(runs[0]["id"], run_id)
        # The uploads became the run's inputs; nothing is left in the upload folder.
        self.assertEqual(list((self.home / "executions" / ".uploads").iterdir()), [])
        self.assertEqual(self.json("POST", f"/api/runs/{run_id}/resume")[0], 400)  # nothing to resume

    def test_no_path_traversal(self):
        run_id = self.run_comparison()
        self.app.engine.wait(run_id, 60)
        for path in ("../../databases/mehteran.sqlite3", "..%2F..%2Fdatabases%2Fmehteran.sqlite3", "%2e%2e/%2e%2e/x",
                     "/etc/passwd", ".lock", "nodes/compare/attempt-1.job.json", "inputs/../../../../../etc/hosts"):
            status, _, _ = self.call("GET", f"/api/runs/{run_id}/files/{path}")
            self.assertEqual(status, 404, path)
        self.assertEqual(self.json("GET", "/api/runs/..%2F..%2Fx")[0], 404)
        self.assertEqual(self.json("GET", "/api/templates/user/..%2F..%2Fx")[0], 404)
        self.assertEqual(self.json("GET", "/api/templates/system/x")[0], 404)

    def test_template_management(self):
        status, data = self.json("POST", "/api/templates/builtin/document-comparison/customize", body={"id": "my-compare"})
        self.assertEqual((status, data["ref"]), (200, "user:my-compare"))
        status, tpl = self.json("GET", "/api/templates/user/my-compare")
        self.assertTrue(tpl["valid"])
        self.assertEqual(len(tpl["graph"]["nodes"]), 8)
        bad = tpl["yaml"] + "surprise: 1\nnodes2: []\n"
        status, data = self.json("PUT", "/api/templates/user/my-compare", body={"yaml": bad})
        self.assertEqual(status, 400)
        self.assertEqual(len(data["problems"]), 2)
        self.assertEqual(self.json("PUT", "/api/templates/user/my-compare", body={"yaml": tpl["yaml"]})[0], 200)
        self.assertEqual(self.json("DELETE", "/api/templates/builtin/document-comparison")[0], 403)
        status, body, headers = self.call("GET", "/api/templates/user/my-compare/download")
        self.assertIn("attachment", headers["Content-Disposition"])
        self.assertIn(b"id: my-compare", body)
        self.assertEqual(self.json("DELETE", "/api/templates/user/my-compare")[0], 200)
        status, data = self.json("POST", "/api/validate", body={"yaml": "schema_version: 1\n"})
        self.assertFalse(data["valid"])
        self.assertGreaterEqual(len(data["problems"]), 3)

    def test_info_lists_the_configured_providers(self):
        status, info = self.json("GET", "/api/info")
        fake = next(p for p in info["providers"] if p["name"] == "fake")
        self.assertEqual(fake["models"], ["small", "large"])
        self.assertEqual(fake["efforts"], ["low", "high"])
        self.assertNotIn("translation", info)  # the book translation is not part of Mehteran
        # The page's texts: in the asked language, and in English for a key that language lacks.
        status, strings = self.json("GET", "/api/strings", lang="tr")
        self.assertEqual(strings["approve"], {"tr": "Onayla", "en": "Approve"})
        status, strings = self.json("GET", "/api/strings", lang="de")
        self.assertEqual(strings["approve"], {"de": "Genehmigen", "en": "Approve"})
        status, registry = self.json("GET", "/api/languages")
        self.assertIn({"code": "ar", "native": "العربية", "english": "Arabic", "flag": "sa", "dir": "rtl", "ui": True}, registry["languages"])
        self.assertEqual(registry["ui"][:2], ["tr", "en"])

    def test_the_guide_has_every_page_in_both_languages(self):
        import re
        docs = Path(web.__file__).resolve().parents[1] / "docs"
        ids = {}
        for lang in ("en", "tr", "de"):
            status, guide = self.json("GET", "/api/docs", lang=lang)
            self.assertEqual((status, guide["lang"]), (200, "tr" if lang == "tr" else "en"))
            pages = [guide["home"]] + [page for group in guide["groups"] for page in group["pages"]]
            ids[lang] = [page["id"] for page in pages]
            folder = docs / guide["lang"]
            self.assertEqual(sorted(ids[lang]), sorted(f.relative_to(folder).with_suffix("").as_posix() for f in folder.rglob("*.md")),
                             "docs/sidebar.json names every page once")
            for page in pages:
                self.assertTrue(page["title"] and page["text"].startswith(f"# {page['title']}\n"), page["id"])
                for target in re.findall(r"\]\(([\w./-]+\.(?:md|jpg|png|svg))[#)]", page["text"]):
                    self.assertTrue((folder / page["id"]).parent.joinpath(target).is_file(), f"{lang}/{page['id']}: {target}")
        self.assertEqual(ids["en"], ids["tr"])
        self.assertEqual(self.json("GET", "/api/docs", token=False)[0], 403)

    def test_the_figures_of_the_guide(self):
        import re
        folder = Path(web.__file__).resolve().parents[1] / "docs"
        used = {m for page in folder.glob("*/*/*.md") for m in re.findall(r"assets/figures/([\w-]+\.svg)\)\n\*.+\*\n", page.read_text(encoding="utf-8"))}
        self.assertEqual(used, {f.name for f in (folder / "assets" / "figures").iterdir()}, "a page shows each figure, with a caption")
        self.assertEqual({name.replace("-tr.", "-en.") for name in used if "-tr." in name}, {name for name in used if "-en." in name})
        status, body, headers = self.call("GET", "/figures/processes-tr.svg", token=False)
        self.assertEqual((status, headers["Content-Type"]), (200, "image/svg+xml"))
        self.assertEqual(headers["Content-Security-Policy"], "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; sandbox")
        self.assertIn(b"<title>", body)
        for bad in ("/figures/none.svg", "/figures/../band/davul.svg", "/figures/%2e%2e/%2e%2e/sidebar.json", "/figures/"):
            self.assertEqual(self.call("GET", bad, token=False)[0], 404, bad)


if __name__ == "__main__":
    unittest.main()
