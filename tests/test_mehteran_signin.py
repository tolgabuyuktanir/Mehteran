"""The sign-in in the browser for an MCP server (mcp_signin.py) and what connections.py keeps of it."""

import json
import threading
import time
import unittest
import urllib.error
import urllib.request
from unittest import mock
from urllib.parse import parse_qs, urlsplit

from mehteran import connections, mcp_signin, plugins
from mehteran.connections import Calls
from mehteran.engine import RunError
from tests import mehteran_signin_fake as fake
from tests import test_mehteran_chat
from tests.mehteran_support import HomeCase


class Case(HomeCase):
    def setUp(self):
        super().setUp()
        self.server = fake.serve()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.addCleanup(lambda: [mcp_signin.cancel(one) for one in list(mcp_signin._flows)])

    def visit(self, url):
        """The browser: (the status, the page) after every redirect."""
        try:
            with urllib.request.urlopen(url, timeout=10) as page:
                return page.status, page.read().decode()
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read().decode()

    def ended(self, flow):
        self.wait_for(lambda: mcp_signin.status(flow["id"])["state"] != "waiting", 20)
        return mcp_signin.status(flow["id"])

    def signed_in(self):
        flow = connections.sign_in(self.home, server=self.server.url, name="Notes")
        self.assertEqual(self.visit(flow["url"])[0], 200)
        done = self.ended(flow)
        self.assertEqual(done["state"], "done", done)
        return done["result"]

    def refused(self, work, words):
        with self.assertRaises(RunError) as caught:
            work()
        self.assertIn(words, str(caught.exception))

    def calls(self):
        found = connections.serve(self.home, self.home / "turn", connections.load(self.home), False)
        calls = Calls.of(found["list"])
        self.addCleanup(calls.close)
        return calls


class SignInTests(Case):
    def test_the_user_signs_in_and_the_connection_is_there(self):
        with self.assertRaises(connections.SignIn):
            connections.add(self.home, server=self.server.url)
        flow = connections.sign_in(self.home, server=self.server.url, name="Notes")
        asked = {key: values[0] for key, values in parse_qs(urlsplit(flow["url"]).query).items()}
        self.assertEqual((asked["code_challenge_method"], asked["resource"], asked["scope"]), ("S256", self.server.url, "notes"))
        self.assertRegex(asked["redirect_uri"], r"\Ahttp://127\.0\.0\.1:\d+/callback\Z")
        self.assertEqual((self.server.app["redirect_uris"], connections.load(self.home)), ([asked["redirect_uri"]], []))
        self.assertEqual(self.visit(asked["redirect_uri"] + "?code=stolen&state=wrong")[0], 400)
        self.assertEqual(mcp_signin.status(flow["id"]), {"state": "waiting"}, "another page cannot end it")
        self.assertIn("You are signed in", self.visit(flow["url"])[1])
        done = self.ended(flow)
        self.assertEqual((done["result"]["name"], done["result"]["signin"], len(done["result"]["tools"])), ("Notes", True, 2))
        shown = json.dumps([done, connections.listing(self.home)]) + (self.home / "configurations" / "connections.json").read_text(encoding="utf-8")
        for secret in ("access-1", "refresh-1", "app-secret-1", "code-1"):
            self.assertNotIn(secret, shown)
        with self.assertRaises(OSError):  # its listener is gone
            for _ in range(50):
                urllib.request.urlopen(asked["redirect_uri"], timeout=2).close()
                threading.Event().wait(0.1)

    def test_a_service_that_is_not_what_it_says(self):
        evil = "http://evil.example"
        for service, about, words in (
                ({"issuer": evil}, {}, "does not say where"), ({"code_challenge_methods_supported": ["plain"]}, {}, "PKCE"), ({"code_challenge_methods_supported": None}, {}, "PKCE"),
                ({"token_endpoint": evil + "/token"}, {}, "not allowed"), ({"authorization_endpoint": "javascript:alert(1)"}, {}, "not allowed"),
                ({"registration_endpoint": evil}, {}, "not allowed"), ({"registration_endpoint": None}, {}, "approved"),
                ({}, {"resource": evil + "/mcp"}, "another address"), ({}, {"resource": self.server.url + "/deeper"}, "another address"), ({}, {"authorization_servers": [evil]}, "not allowed")):
            self.server.service, self.server.about = service, about
            self.refused(lambda: connections.sign_in(self.home, server=self.server.url), words)
        self.assertEqual((self.server.tokens, connections.load(self.home)), ([], []))

    def test_a_server_on_the_internet_names_no_address_of_this_computer(self):
        for url in ("http://a.example/x", "https://127.0.0.1/x", "https://10.0.0.1/x", "https://localhost/x", "https://me@a.example/", "file:///etc/passwd"):
            with self.assertRaises(mcp_signin.Failed, msg=url):
                mcp_signin._ask(url, False)

    def test_the_user_says_no_or_leaves(self):
        self.server.refuse = True
        flow = connections.sign_in(self.home, server=self.server.url, name="Notes")
        self.assertEqual(self.visit(flow["url"])[0], 400)
        self.assertIn("was not allowed", self.ended(flow)["error"])
        self.server.refuse = False
        flow = connections.sign_in(self.home, server=self.server.url)
        mcp_signin.cancel(flow["id"])
        self.assertEqual(mcp_signin.status(flow["id"])["state"], "failed")
        self.assertEqual(connections.load(self.home), [])

    def test_a_wrong_issuer_in_the_answer_ends_it(self):
        flow = connections.sign_in(self.home, server=self.server.url, name="Notes")
        asked = {key: values[0] for key, values in parse_qs(urlsplit(flow["url"]).query).items()}
        self.assertEqual(self.visit(f"{asked['redirect_uri']}?state={asked['state']}&code=code-1&iss=https://evil.example")[0], 400)
        self.assertEqual((self.ended(flow)["state"], self.server.tokens), ("failed", []))


class RefreshTests(Case):
    def test_it_is_refreshed_before_it_ends_and_when_the_server_refuses_it(self):
        self.server.seconds = 30  # ends within EARLY_SECONDS
        self.signed_in()
        self.server.seconds = 3600
        calls = self.calls()
        name = calls.listing()[0]["name"]
        self.assertFalse(calls.call(name, {})[1])
        self.assertEqual((self.server.count, connections._keys(self.home)["notes"]["oauth"]["refresh"]), (3, "refresh-3"))
        self.server.token = "changed"  # the service ended the access early, while the connection is open
        self.assertFalse(calls.call(name, {})[1])
        self.assertEqual(self.server.count, 4)
        self.server.token, self.server.closed = "changed", True
        text, failed = calls.call(name, {})
        self.assertTrue(failed)
        self.assertNotIn("refresh-4", text)
        self.refused(lambda: connections.check(self.home, "notes"), "Sign in again")

    def test_two_at_once_refresh_only_once(self):
        self.signed_in()
        old = connections._keys(self.home)["notes"]["oauth"]
        found = []
        threads = [threading.Thread(target=lambda: found.append(connections._refreshed(self.home, "notes", old)["access"])) for _ in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual((set(found), self.server.count), ({"access-2"}, 2))
        self.assertFalse((self.home / "configurations" / "connection-keys.lock").exists())

    def test_a_new_sign_in_takes_the_place_of_the_old_one(self):
        self.signed_in()
        self.server.closed, self.server.token = True, "changed"
        self.refused(lambda: connections.check(self.home, "notes"), "Sign in again")
        self.server.closed = False
        flow = connections.sign_in(self.home, "notes")
        self.visit(flow["url"])
        self.assertEqual(self.ended(flow)["state"], "done")
        self.assertEqual((len(connections.load(self.home)), len(connections.check(self.home, "notes")["tools"])), (1, 2))

    def test_a_slow_service_holds_nobody_up(self):
        self.signed_in()
        old = connections._keys(self.home)["notes"]["oauth"]
        go = threading.Event()
        with mock.patch.object(mcp_signin, "_answer", side_effect=lambda *a: go.wait(20)), mock.patch.object(mcp_signin, "ASK_SECONDS", 1.5):
            slow = threading.Thread(target=lambda: self.assertRaises(connections.mcp_client.McpError, connections._refreshed, self.home, "notes", old))
            slow.start()
            started = time.monotonic()
            connections.update(self.home, "notes", {"enabled": False})
            self.assertLess(time.monotonic() - started, 1, "a change waits for no service")
            slow.join(10)
            self.assertFalse(slow.is_alive(), "it ends although the service still sends")
        go.set()

    def test_a_lock_that_a_dead_process_left(self):
        lock = self.home / "configurations" / "connection-keys.lock"
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.touch()
        with mock.patch.object(connections, "LOCK_SECONDS", 0.2), connections._writing(self.home):
            self.assertTrue(lock.exists())
        self.assertFalse(lock.exists())

    def test_a_server_of_a_plugin(self):
        folder = self.home / "theirs"
        folder.mkdir(parents=True)
        (folder / "plugin.json").write_text(json.dumps({"name": "kit"}), encoding="utf-8")
        (folder / "mcp.json").write_text(json.dumps({"mcpServers": {"notes": {"url": self.server.url}}}), encoding="utf-8")
        plugins.add(self.home, plugins.find(self.home, str(folder))["token"], [])
        with self.assertRaises(connections.SignIn):
            plugins.connect(self.home, "kit", "notes", {})
        flow = plugins.sign_in(self.home, "kit", "notes", {})
        self.visit(flow["url"])
        self.assertEqual(self.ended(flow)["result"]["servers"][0]["connected"], "notes")
        plugins.remove(self.home, "kit")
        self.assertEqual((connections.load(self.home), connections._keys(self.home)), ([], {}))


class RouteTests(test_mehteran_chat.RouteTests):
    def test_start_ask_and_cancel(self):
        server = fake.serve()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.assertEqual(self.call("POST", "/api/connections", {"server": server.url})[0], 401)
        status, flow = self.call("POST", "/api/signin", {"server": server.url, "name": "Notes"})
        self.assertEqual((status, self.call("GET", f"/api/signin/{flow['id']}")[1]), (200, {"state": "waiting"}))
        self.assertEqual(self.call("DELETE", f"/api/signin/{flow['id']}")[0], 200)
        self.assertEqual(self.call("GET", f"/api/signin/{flow['id']}")[1]["state"], "failed")
        self.assertEqual(self.call("POST", "/api/signin", {"connection": "none"})[0], 404)
        self.assertEqual(self.call("POST", "/api/signin", {"server": "npx -y x"})[0], 400)


if __name__ == "__main__":
    unittest.main()
