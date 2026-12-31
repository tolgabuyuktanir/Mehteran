"""Importing a shared workflow from an https:// web address (mehteran/sharing.py, POST /api/templates/fetch):
link conversion for GitHub and Gist URLs, SSRF and scheme refusals before any connection, size/HTML/binary/type
refusals, and a successful fetch that feeds into POST /api/templates/preview without importing anything.
"""

import json
import socket
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, ai, workflow  # noqa: E402

from mehteran import i18n, sharing, urlfetch  # noqa: E402
from mehteran.web import App, make_handler  # noqa: E402

SAMPLE_FLOW = workflow(ai("sum", "TASK:sum Özetle."), [], inputs="  - {id: topic, type: text}\n")


class LinkConversionTests(unittest.TestCase):
    def test_github_blob_converts_to_raw(self):
        self.assertEqual(
            sharing.raw_workflow_url("https://github.com/octocat/flows/blob/main/dir/review.mehteran.yaml"),
            "https://raw.githubusercontent.com/octocat/flows/main/dir/review.mehteran.yaml",
        )
        self.assertEqual(
            sharing.raw_workflow_url("https://www.github.com/octocat/flows/blob/v1.0/a.yaml?plain=1#L5"),
            "https://raw.githubusercontent.com/octocat/flows/v1.0/a.yaml",
        )

    def test_gist_converts_to_raw_and_refuses_file_fragment(self):
        gist_id = "6cad326836d38bd3a7ae"
        rev = "0123456789abcdef0123456789abcdef01234567"
        self.assertEqual(
            sharing.raw_workflow_url(f"https://gist.github.com/octocat/{gist_id}"),
            f"https://gist.githubusercontent.com/octocat/{gist_id}/raw",
        )
        self.assertEqual(
            sharing.raw_workflow_url(f"https://gist.github.com/octocat/{gist_id}/"),
            f"https://gist.githubusercontent.com/octocat/{gist_id}/raw",
        )
        self.assertEqual(
            sharing.raw_workflow_url(f"https://gist.github.com/octocat/{gist_id}/{rev}"),
            f"https://gist.githubusercontent.com/octocat/{gist_id}/raw/{rev}",
        )
        self.assertEqual(
            sharing.raw_workflow_url(f"https://gist.github.com/octocat/{gist_id}/raw/{rev}/flow.yaml"),
            f"https://gist.githubusercontent.com/octocat/{gist_id}/raw/{rev}/flow.yaml",
        )
        with self.assertRaises(urlfetch.FetchError) as err:
            sharing.raw_workflow_url(f"https://gist.github.com/octocat/{gist_id}#file-second-yaml")
        self.assertEqual(str(err.exception), str(i18n.t("import_url_gist_file")))

    def test_other_addresses_are_left_unchanged(self):
        for url in (
            "https://raw.githubusercontent.com/octocat/flows/main/a.yaml",
            "https://example.org/workflows/demo.yaml?v=2",
            "https://github.com/octocat/flows",
            "https://github.com/octocat/flows/tree/main/dir",
            "https://gist.github.com/octocat/starred",
            "http://github.com/octocat/flows/blob/main/a.yaml",
        ):
            self.assertEqual(sharing.raw_workflow_url(url), url)


class FetchRouteTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.app = App(self.engine())
        self.addCleanup(self.app.automation.stop)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), None)
        self.port = self.server.server_address[1]
        self.server.RequestHandlerClass = make_handler(self.app, self.port)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def json(self, method, path, body=None, token=True):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method)
        if token:
            req.add_header("X-Token", self.app.token)
        req.add_header("X-Lang", "en")
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                return res.status, json.loads(res.read())
        except urllib.error.HTTPError as e:
            with e:
                return e.code, json.loads(e.read())

    def test_requires_token_and_non_empty_url(self):
        self.assertEqual(self.json("POST", "/api/templates/fetch", {"url": "https://example.org/a.yaml"}, token=False)[0], 403)
        for body in ({}, {"url": ""}, {"url": "   "}, {"url": 42}):
            status, data = self.json("POST", "/api/templates/fetch", body)
            self.assertEqual(status, 400, body)
            self.assertEqual(data["error"], str(i18n.t("import_url_missing")))

    def test_refuses_http_other_schemes_localhost_and_private_addresses_before_connecting(self):
        def no_connect(address, *args, **kwargs):  # the fetcher's own address check runs; a connection fails the test
            urlfetch.checked_addresses(*address)
            raise AssertionError("connected")

        with mock.patch.object(urlfetch, "_connect", no_connect):
            for url in (
                "http://example.org/flow.yaml",
                "http://github.com/octocat/flows/blob/main/flow.yaml",
                "ftp://example.org/flow.yaml",
                "file:///etc/passwd",
                "https://user:secret@example.org/flow.yaml",
                "https://localhost/flow.yaml",
                "https://127.0.0.1/flow.yaml",
                "https://10.0.0.1/flow.yaml",
                "https://172.16.0.1/flow.yaml",
                "https://192.168.1.1/flow.yaml",
                "https://169.254.169.254/latest/meta-data/",
                "https://[::1]/flow.yaml",
                "https://[fec0::1]/flow.yaml",  # IPv6 site-local: ipaddress calls it global
                "https://[::1",  # an open bracket: refused, not a server error
            ):
                status, data = self.json("POST", "/api/templates/fetch", {"url": url})
                self.assertEqual(status, 400, f"{url}: {data}")
                self.assertTrue(data["error"], url)

    def test_refuses_redirect_downgrade_to_http(self):
        with mock.patch.object(urlfetch, "fetch", return_value=("http://example.org/flow.yaml", "text/plain", "utf-8", SAMPLE_FLOW.encode())):
            status, data = self.json("POST", "/api/templates/fetch", {"url": "https://example.org/flow.yaml"})
        self.assertEqual(status, 400)
        self.assertEqual(data["error"], str(i18n.t("import_url_https", url="http://example.org/flow.yaml")))

    def test_refuses_too_large_body_and_accepts_exact_limit(self):
        too_big = b"#" + b"a" * sharing.FETCH_MAX_BYTES
        with mock.patch.object(urlfetch, "fetch", return_value=("https://example.org/big.yaml", "text/yaml", "utf-8", too_big)):
            status, data = self.json("POST", "/api/templates/fetch", {"url": "https://example.org/big.yaml"})
        self.assertEqual(status, 400)
        self.assertEqual(data["error"], str(i18n.t("import_url_too_large", limit=256)))

        exact = b"#" + b"a" * (sharing.FETCH_MAX_BYTES - 1)
        with mock.patch.object(urlfetch, "fetch", return_value=("https://example.org/ok.yaml", "text/yaml", "utf-8", exact)):
            status, data = self.json("POST", "/api/templates/fetch", {"url": "https://example.org/ok.yaml"})
        self.assertEqual(status, 200)
        self.assertEqual(len(data["yaml"]), sharing.FETCH_MAX_BYTES)

    def test_refuses_html_unsupported_media_types_binary_and_empty(self):
        cases = [
            ("text/html", b"<!doctype html><html><body>hi</body></html>", str(i18n.t("import_url_html"))),
            ("application/xhtml+xml", b"<html><body>hi</body></html>", str(i18n.t("import_url_html"))),
            ("text/plain", b"  <!DOCTYPE html><html><body>hi</body></html>", str(i18n.t("import_url_html"))),
            ("application/pdf", b"%PDF-1.4", str(i18n.t("import_url_type", type="application/pdf"))),
            ("image/png", b"\x89PNG\r\n\x1a\n", str(i18n.t("import_url_type", type="image/png"))),
            ("application/octet-stream", b"\x89PNG\r\n\x1a\n\xff\xfe", str(i18n.t("import_url_binary"))),
            ("text/plain", b"id: test\x00\n", str(i18n.t("import_url_binary"))),
            ("text/plain", b"id: test\x07\n", str(i18n.t("import_url_binary"))),
            ("text/plain", b"   \n\t ", str(i18n.t("import_url_empty"))),
        ]
        for media, body, expected in cases:
            with mock.patch.object(urlfetch, "fetch", return_value=("https://example.org/x", media, "", body)):
                status, data = self.json("POST", "/api/templates/fetch", {"url": "https://example.org/x"})
            self.assertEqual((status, data["error"]), (400, expected), (media, body[:20]))

    def test_successful_fetch_converts_link_does_not_import_and_previews(self):
        seen = []

        def fake_fetch(target, abort=None, https_only=False):
            seen.append(target)
            return target, "text/plain", "utf-8", b"\xef\xbb\xbf" + SAMPLE_FLOW.encode("utf-8")

        with mock.patch.object(urlfetch, "fetch", side_effect=fake_fetch):
            status, fetched = self.json(
                "POST",
                "/api/templates/fetch",
                {"url": "https://github.com/octocat/flows/blob/main/demo.mehteran.yaml"},
            )
        self.assertEqual(status, 200, fetched)
        self.assertEqual(seen, ["https://raw.githubusercontent.com/octocat/flows/main/demo.mehteran.yaml"])
        self.assertEqual(fetched["yaml"], SAMPLE_FLOW)
        # Fetching never imports anything.
        templates_dir = self.home / "templates"
        self.assertEqual(list(templates_dir.glob("*.yaml")) if templates_dir.exists() else [], [])
        # The fetched YAML feeds straight into the preview route.
        status, preview = self.json("POST", "/api/templates/preview", {"yaml": fetched["yaml"]})
        self.assertEqual(status, 200, preview)
        self.assertTrue(preview["valid"], preview)
        self.assertTrue(preview["prompts"])

    def test_accepted_media_types_all_succeed(self):
        for media in ("text/plain", "text/yaml", "application/yaml", "application/x-yaml", "application/octet-stream"):
            with mock.patch.object(urlfetch, "fetch", return_value=("https://example.org/flow.yaml", media, "utf-8", SAMPLE_FLOW.encode("utf-8"))):
                status, data = self.json("POST", "/api/templates/fetch", {"url": "https://example.org/flow.yaml"})
            self.assertEqual(status, 200, media)
            self.assertEqual(data["yaml"], SAMPLE_FLOW)

    def test_fetch_error_from_urlfetch_returns_400(self):
        with mock.patch.object(urlfetch, "fetch", side_effect=urlfetch.FetchError("boom")):
            status, data = self.json("POST", "/api/templates/fetch", {"url": "https://example.org/missing.yaml"})
        self.assertEqual((status, data["error"]), (400, "boom"))


if __name__ == "__main__":
    unittest.main()
