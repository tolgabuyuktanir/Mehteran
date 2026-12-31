"""The problem report is local, redacted and quick even when a diagnostic command hangs."""

import json
import os
import shlex
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, ROOT  # noqa: E402

from mehteran import bugreport, i18n, livelog, web  # noqa: E402


class BugReportTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.store = self.engine().store
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        env = mock.patch.dict(os.environ, {"PATH": str(self.bin)})
        env.start()
        self.addCleanup(env.stop)

    def test_redaction_of_basic_auth_and_address_credentials(self):
        text = bugreport._redact("Authorization: Basic dXNlcjpwYXNzd29yZA== from https://bob:pw@example.org/a?key=1")
        self.assertNotIn("dXNlcjpwYXNzd29yZA", text)
        self.assertNotIn("bob:pw", text)
        self.assertNotIn("key=1", text)

    def add_run(self, run_id, workflow, status, finished, error=""):
        self.store.create_run({"id": run_id, "workflow_id": workflow, "workflow_name": "Example",
                               "template": "", "inputs": {}, "providers": {}, "provider_cfg": {},
                               "workflow_yaml": "", "lang": "en"}, ["prepare", "summarize"])
        self.store.update_run(run_id, status=status, finished=finished)
        self.store.update_node(run_id, "summarize", status=status, finished=finished, error=error)

    def test_no_tools_and_no_failed_run(self):
        self.add_run("20261231-121200-123456", "example", "succeeded", 12)
        report = bugreport.report(self.home, self.store.path)
        for heading in ("System", "AI tools", "Doctor checks", "Most recent failed run"):
            self.assertIn(f"## {heading}\n", report)
        for label in ("Mehteran:", "Operating system:", "CPU architecture:", "Python:", "Interface language: en"):
            self.assertIn(label, report)
        self.assertEqual(report.count("installed: No, version: Unknown, signed in: No"), 4)
        self.assertIn("There are no installed AI tools to check.", report)
        self.assertIn("There are no failed runs.", report)

    def test_latest_failure_and_redacted_log_tail(self):
        run = "20261231-121200-123456"
        older = "20261231-121100-123456"
        error = f"Cannot use {Path.home() / 'sample.txt'} for reader@example.test. sk-ant-example1234567890"
        self.add_run(run, "example-flow", "failed", 12, error)
        self.add_run(older, "old-workflow", "failed", 11)
        log = self.home / "executions" / run / "nodes" / "summarize" / livelog.NAME
        log.parent.mkdir(parents=True)
        log.write_text("\n".join([*(f"line {n:02}" for n in range(44)),
                                  "fetch https://example.test/details?session=fake&email=another@example.test",
                                  "access_token=another-secret"]), encoding="utf-8")

        report = bugreport.report(self.home, self.store.path)
        self.assertIn("Workflow ID: example-flow", report)
        self.assertNotIn("old-workflow", report)
        self.assertIn("Failed step: summarize", report)
        self.assertIn("Cannot use ~", report)
        self.assertIn("sample.txt", report)
        self.assertIn("https://example.test/details\n", report)
        self.assertIn("line 06", report)
        self.assertIn("line 43", report)
        for hidden in (str(Path.home()), "reader@example.test", "sk-ant-example1234567890",
                       "?session=", "another@example.test", "another-secret", "line 05"):
            self.assertNotIn(hidden, report)

    def test_secrets_of_many_forms_are_hidden(self):
        body = "\n".join(["QUJD" * 16] * 3)
        for text in ("github_pat_" + "a1B2" * 8, "glpat-" + "a1B2" * 6, "hf_" + "a1B2" * 8, "sk_live_" + "a1B2" * 6, "sk_" + "a1b2" * 8,
                     "eyJhbGciOiJI.eyJzdWIiOiIx.c2lnbmF0dXJl", "aws_secret_access_key = " + "a1B2" * 10, "SECRET_KEY='hunter2x'", "db_passwd: hunter2x",
                     "secret: hunter2x", "PWD=hunter2x", "private_key=hunter2x", "Cookie: a=hunter2x; session=hunter2x", "Authorization: Digest hunter2x, b=hunter2x",
                     '"cookie": "a=hunter2x"', f"-----BEGIN RSA PRIVATE KEY-----\n{body}\n-----END RSA PRIVATE KEY-----",
                     "clientSecret=hunter2x", '"clientSecret": "hunter2x"', "clientsecret: hunter2x", "userPassword=hunter2x"):
            shown = bugreport._redact(f"before\n{text}\nafter")
            for part in ("a1B2", "a1b2", "hunter2x", "QUJD", "c2lnbmF0dXJl"):
                self.assertNotIn(part, shown, text)
            self.assertTrue(shown.startswith("before\n") and shown.endswith("\nafter"), shown)
        for plain in ("The token limit is 4096.", "It is no secret that this works.", "Read the cookie recipe.", "ask_the_model_for_a_summary_of_it", "sk_learn is installed"):
            self.assertEqual(bugreport._redact(plain), plain)

    def test_a_private_key_that_begins_above_the_tail_or_has_no_beginning(self):
        body = "\n".join(["QUJD" * 16] * 60 + ["QUJDQQ=="])  # the last line of a key is often short
        run = "20261231-121200-123456"
        self.add_run(run, "example-flow", "failed", 12, f"{body}\n-----END PRIVATE KEY-----\nafter the error")
        log = self.home / "executions" / run / "nodes" / "summarize" / livelog.NAME
        log.parent.mkdir(parents=True)
        log.write_text(f"start\n-----BEGIN PRIVATE KEY-----\n{body}\n-----END PRIVATE KEY-----\nafter the log", encoding="utf-8")
        report = bugreport.report(self.home, self.store.path)
        self.assertNotIn("QUJD", report)
        self.assertIn("    after the error", report)
        self.assertIn("    after the log", report)

    def test_route_requires_token_and_returns_localized_text(self):
        app = mock.Mock(home=self.home, engine=mock.Mock(store=self.store), token="test-token")
        handler = object.__new__(web.make_handler(app, 8766))
        handler.path = "/api/bug-report"
        handler.headers = {"Host": "127.0.0.1:8766", "X-Lang": "tr"}
        handler.send_json = mock.Mock()
        handler.drop_body = mock.Mock()
        self.addCleanup(i18n.set_request, None)

        handler.handle_any("GET")
        self.assertEqual(handler.send_json.call_args.args[0], 403)
        handler.headers["X-Token"] = app.token
        handler.handle_any("GET")
        status, payload = handler.send_json.call_args.args
        self.assertEqual(status, 200)
        self.assertEqual(set(payload), {"text"})
        self.assertIn("## Son başarısız çalıştırma", payload["text"])
        self.assertIn("Arayüz dili: tr", payload["text"])

    @unittest.skipIf(os.name == "nt", "the fake CLI is a shell script")
    def test_hanging_doctor_check_and_sign_in_privacy(self):
        tool = self.bin / "claude"
        help_called = self.tmp / "help-called"
        version = shlex.join([sys.executable, str(ROOT / "tests" / "mehteran_fake_tools.py"), "claude", "--version"])
        tool.write_text(f"""#!/bin/sh
case "$1" in
    --version) exec {version} ;;
    auth) printf '%s\n' '{{"loggedIn":true,"email":"person@example.test","name":"Private Name"}}' ;;
    --help) echo yes > {shlex.quote(str(help_called))}; exec /bin/sleep 30 ;;
    *) exit 1 ;;
esac
""", encoding="utf-8")
        tool.chmod(0o755)
        with mock.patch.object(bugreport, "CHECK_TIMEOUT", 1.5):
            started = time.monotonic()
            report = bugreport.report(self.home, self.store.path)
        self.assertLess(time.monotonic() - started, 4)
        self.assertTrue(help_called.exists())
        self.assertIn("'claude --help' gave no answer.", report)
        self.assertIn("Claude Code (installed: Yes, version: 1.0.0, signed in: Yes)", report)
        self.assertNotIn("Private Name", report)
        self.assertNotIn("person@example.test", report)


if __name__ == "__main__":
    unittest.main()
