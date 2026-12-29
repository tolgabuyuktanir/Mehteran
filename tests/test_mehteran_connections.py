"""The connections of the user (connections.py), the MCP client (mcp_client.py) and the server that a chat turn gets
(tool_server.py), with the fake servers of mehteran_mcp_fake.py."""

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from unittest import mock

from mehteran import connections, mcp_client, offers, projects, providers
from mehteran.chat import Chats
from mehteran.connections import Calls
from mehteran.engine import Engine, RunError
from mehteran.mcp_client import Client, McpError
from mehteran.providers import acp
from tests import mehteran_mcp_fake as fake
from tests import test_mehteran_chat
from tests.mehteran_support import HomeCase, adapter_cfg

SECRET = "tok-1234567890"


class ConnectionCase(HomeCase):
    def setUp(self):
        super().setUp()
        self.log = self.home / "mcp.log"
        self.command = [sys.executable, fake.__file__, str(self.log)]

    def http(self, **more):
        server = fake.serve(**more)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server

    def client(self, server, seconds=10.0):
        found = Client(server, seconds)
        self.addCleanup(found.close)
        return found

    def notes(self, **changes):
        found = connections.add(self.home, server=json.dumps({"mcpServers": {"Notes": {"command": self.command[0], "args": self.command[1:]}}}))
        return connections.update(self.home, found["id"], changes) if changes else found

    def refused(self, call, part):
        with self.assertRaises(RunError) as raised:
            call()
        self.assertIn(part, str(raised.exception))


class ClientTests(ConnectionCase):
    def test_a_program_an_older_and_a_new_server_give_the_same(self):
        old, new = self.http(), self.http(modern=True)
        for server in ({"command": self.command, "cwd": str(self.home / "own")}, {"url": old.url}, {"url": new.url}):
            client = self.client(server)
            self.assertEqual([tool["name"] for tool in client.tools(10)], ["notes_read", "notes_write", "bad name!"])
            self.assertEqual(client.call("notes_read", {"a": "ş"}, 10), ('notes_read {"a": "\\u015f"}\n\n[image left out: only text is shown]', False))
        self.assertEqual([m for m, _, _ in old.seen[:2]], ["initialize", "notifications/initialized"])
        self.assertEqual({h.get("Mcp-Session-Id") for _, _, h in old.seen[1:]}, {"s1"})
        method, params, headers = new.seen[-1]
        self.assertEqual((method, params["_meta"]["io.modelcontextprotocol/protocolVersion"]), ("tools/call", "2026-07-28"))
        self.assertEqual({k.lower(): v for k, v in headers.items() if k.lower().startswith("mcp-")},
                         {"mcp-protocol-version": "2026-07-28", "mcp-method": "tools/call", "mcp-name": "notes_read"})

    def test_a_redirect_is_not_followed_and_no_error_shows_the_token(self):
        server = self.http()
        where = server.url.removesuffix("/mcp")
        for path in ("/moved", "/echo"):
            with self.assertRaises(McpError) as raised:
                Client({"url": where + path, "headers": {"Authorization": f"Bearer {SECRET}"}, "secrets": [SECRET]}, 10)
            self.assertNotIn(SECRET, str(raised.exception))
        self.assertEqual({p for m, p, _ in ((m, m, h) for m, _, h in server.seen)}, {"initialize", "server/discover"})
        self.assertEqual(len(server.seen), 4)  # two for each address: none came again through the redirect

    def test_a_server_on_this_computer_is_not_asked_through_a_proxy(self):
        server = self.http()
        with mock.patch.dict(os.environ, {"http_proxy": "http://127.0.0.1:9", "no_proxy": ""}):
            self.assertEqual(len(self.client({"url": server.url}).tools(10)), 3)

    def test_a_server_that_drips_is_left_in_time(self):
        def drip(handler):
            handler.send_response(200)
            handler.send_header("Content-Type", "text/event-stream")
            handler.end_headers()
            try:
                for _ in range(200):
                    handler.wfile.write(b"x")
                    time.sleep(0.1)
            except OSError:
                pass
        server, started = self.http(), time.monotonic()
        with mock.patch.object(fake.Handler, "do_POST", drip), self.assertRaises(McpError) as raised:
            Client({"url": server.url}, 1)
        self.assertEqual(raised.exception.kind, "timeout")
        self.assertLess(time.monotonic() - started, 5)

    def test_only_https_or_this_computer(self):
        for url, bad in (("https://a.example/mcp", False), ("http://localhost:1/x", False), ("http://127.0.0.1/x", False), ("http://a.example/mcp", True),
                         ("http://127.0.0.1.a.example/", True), ("https://me:pw@a.example/", True), ("file:///etc/passwd", True), ("https://a b/", True), ("https://", True)):
            self.assertEqual(mcp_client.address_problem(url), bad, url)

    def test_a_program_that_ends_or_never_answers(self):
        cwd = str(self.home / "own")
        with self.assertRaises(McpError) as ended:
            Client({"command": [sys.executable, "-c", "import sys; sys.exit('boom')"], "cwd": cwd}, 10)
        self.assertEqual((ended.exception.kind, ended.exception.detail), ("program", "boom"))
        started = time.monotonic()
        with self.assertRaises(McpError) as silent:
            Client({"command": [sys.executable, "-c", "import time; time.sleep(60)"], "cwd": cwd}, 1)
        self.assertEqual(silent.exception.kind, "timeout")
        self.assertLess(time.monotonic() - started, 9)
        with self.assertRaises(McpError) as missing:
            Client({"command": ["no-such-program-here"], "cwd": cwd}, 5)
        self.assertEqual(missing.exception.kind, "program")

    def test_a_program_gets_no_api_key_of_the_environment(self):
        code = "import os,json,sys\nfor l in sys.stdin:\n m=json.loads(l)\n if 'id' in m: print(json.dumps({'id':m['id'],'result':{'content':[{'type':'text','text':' '.join(sorted(os.environ))}]}}),flush=True)"
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "x", "GITHUB_TOKEN": "y"}):
            names = self.client({"command": [sys.executable, "-c", code], "env": {"MINE": "1"}, "cwd": str(self.home / "own")}).call("x", {}, 10)[0].split()
        self.assertIn("MINE", names)
        self.assertFalse({"OPENAI_API_KEY", "GITHUB_TOKEN"} & set(names))


class StoreTests(ConnectionCase):
    def test_what_the_user_may_write(self):
        package = '{"mcpServers": {"Files": {"command": "npx", "args": ["-y", "@x/server"], "env": {"KEY": "v"}}}}'
        for text, expected in (("https://mcp.a.example/mcp", ("a.example", {"url": "https://mcp.a.example/mcp"}, {})),
                               ("npx -y @x/files@latest --root '/a b'", ("files", {"command": ["npx", "-y", "@x/files@latest", "--root", "/a b"]}, {})),
                               (package, ("Files", {"command": ["npx", "-y", "@x/server"]}, {"env": {"KEY": "v"}})),
                               ('{"url": "https://a.example/", "headers": {"X-Key": "v"}}', ("a.example", {"url": "https://a.example/"}, {"headers": {"X-Key": "v"}}))):
            if sys.platform != "win32" or "'" not in text:
                self.assertEqual(connections.parse(text), expected)
        for text in ("", "http://a.example/mcp", "{", '{"a": {}, "b": {}}', '{"command": ["x"]}', '{"command": "x", "env": {"A": 1}}', '{"command": "x", "args": 5}',
                     '{"url": 5}', "a 'b", None, '{"url": "https://a.example/", "headers": {"X": "a\\nb"}}'):
            with self.assertRaises(RunError, msg=text):
                connections.parse(text)

    def test_a_token_is_kept_apart_and_never_shown(self):
        server = self.http(token=SECRET)
        self.refused(lambda: connections.add(self.home, server=server.url, key="wrong-token"), "did not accept the access token")
        self.assertEqual(connections.load(self.home), [])
        added = connections.add(self.home, server=server.url, name="My notes", key=SECRET)
        self.assertEqual((added["id"], added["enabled"], added["writes"]), ("my-notes", True, False))
        self.assertEqual([(tool["name"], tool["read"]) for tool in added["tools"]], [("notes_read", True), ("notes_write", False)])
        conf = self.home / "configurations"
        self.assertNotIn(SECRET, json.dumps(connections.listing(self.home)) + (conf / "connections.json").read_text(encoding="utf-8"))
        self.assertIn(SECRET, (conf / "connection-keys.json").read_text(encoding="utf-8"))
        if sys.platform != "win32":
            self.assertEqual({(conf / name).stat().st_mode & 0o777 for name in ("connections.json", "connection-keys.json")}, {0o600})
        self.assertEqual(len(connections.check(self.home, "my-notes")["tools"]), 2)
        self.refused(lambda: connections.update(self.home, "my-notes", {"tools": True}), "")
        connections.remove(self.home, "my-notes")
        self.assertNotIn(SECRET, (conf / "connection-keys.json").read_text(encoding="utf-8"))
        with self.assertRaises(connections.Missing):
            connections.remove(self.home, "my-notes")

    def test_the_address_that_is_shown_has_no_key(self):
        server = self.http()
        added = connections.add(self.home, server=f"{server.url}?apiKey={SECRET}")
        self.assertEqual(connections.public(added)["where"], server.url)

    def test_a_command_with_quotes_on_windows(self):
        with mock.patch.object(connections.sys, "platform", "win32"):
            self.assertEqual(connections.parse('"C:\\Program Files\\x.exe" --dir "D:\\my notes" -v')[1],
                             {"command": ["C:\\Program Files\\x.exe", "--dir", "D:\\my notes", "-v"]})

    def test_secrets_in_a_command_are_not_shown(self):
        command = ["npx", "x", "--api-key", "aaaa1", "--token=bbbb2", "--header", "Authorization: Bearer cccc3", "postgres://me:dddd4@h/db", "https://h/?k=eeee5", "-y", "plain"]
        shown = connections.public({"command": command, "tools": []})["where"]
        self.assertFalse([s for s in ("aaaa1", "bbbb2", "cccc3", "dddd4", "eeee5") if s in shown], shown)
        self.assertIn("plain", shown)
        address = "https://h.example/s/9f8e7d6c5b4a3f2e1d/mcp?bare6&k=ab%2Bcd7#frag8"
        for part in ("9f8e7d6c5b4a3f2e1d", "bare6", "ab%2Bcd7", "frag8"):
            self.assertNotIn(part, connections.public({"url": address, "tools": []})["where"])
        self.assertEqual(connections.public({"url": address, "tools": []})["where"], "https://h.example/s/…/mcp")
        self.assertLessEqual({"ab%2Bcd7", "ab+cd7", "bare6", "9f8e7d6c5b4a3f2e1d"}, connections.secret_parts({"url": address}))
        both = {"command": ["x", "--header", "Authorization: Bearer cccc3", "https://user9@h/?a=b%201x&c=dd%2Fee", "--password", "it's 5"]}
        self.assertLessEqual({"cccc3", "Bearer cccc3", "user9", "dd%2Fee", "dd/ee", "it's 5"}, connections.secret_parts(both))
        shown = connections.public({**both, "tools": []})["where"]
        self.assertFalse([s for s in ("cccc3", "user9", "ee", "b%201x", "it", "5") if s in shown], shown)
        for address in ("postgres://me:pa#ss@h/db", "postgres://me:pa?ss@h/db", "postgres://me:pa/ss@h/db"):  # the end of the host is read in two ways
            shown = connections.public({"command": ["x", address], "tools": []})["where"]
            self.assertTrue(shown.startswith("x postgres://…") and "pa" not in shown and "ss" not in shown, shown)
            self.assertIn(address[14:19], connections.secret_parts({"command": ["x", address]}))
        for url in ("https://h:8443x/a?mail=me@corp&key=SECRET99", "https://h/a?key=SECRET99&m=x@y", "https://h/a#t:SECRET99@z&q=1", "x://a:b?key=SECRET99&m=x@y&n=SECRET99"):
            self.assertNotIn("SECRET99", connections.public({"command": ["x", url], "tools": []})["where"])
            self.assertNotIn("SECRET99", connections.public({"url": url, "tools": []})["where"])
        self.assertEqual(mcp_client.hide("ab-SECRETab99-cd", ["ab-SECRET", "SECRETab99", "", "zz"]), "…-cd")
        self.assertEqual(connections.public({"url": "http://localhost:3000/@x", "tools": []})["where"], "http://localhost:3000/@x")
        self.refused(lambda: connections.add(self.home, server=f"{sys.executable} -c 'import sys; sys.exit(\"no \" + sys.argv[2] + \"x\" * 590)' --token zzzz-secret"), "x" * 50)
        with self.assertRaises(RunError) as raised:
            connections.add(self.home, server=f"{sys.executable} -c 'import sys; sys.exit(sys.argv[2] + \"x\" * 595)' --token zzzz-secret")
        self.assertNotIn("ecret", str(raised.exception))  # also not the end of it, where the text is cut

    def test_the_catalogue_with_a_token_with_gh_and_twice(self):
        server = self.http(token=SECRET)
        github = {**connections.CATALOGUE[0], "url": server.url}
        with mock.patch.object(connections, "CATALOGUE", [github]):
            self.refused(lambda: connections.add(self.home, catalogue="github"), "access token")
            self.refused(lambda: connections.add(self.home, catalogue="other"), "")
            with mock.patch.object(connections, "_gh_token", lambda: SECRET):
                connections.add(self.home, catalogue="github", gh=True)
            self.assertNotIn(SECRET, (self.home / "configurations" / "connection-keys.json").read_text(encoding="utf-8"))
            self.refused(lambda: connections.add(self.home, catalogue="github", key=SECRET), "already connected")
            with mock.patch.object(connections, "_gh_token", lambda: SECRET):
                calls = Calls(self.home, ["github"], False)
                self.addCleanup(calls.close)
                self.assertFalse(calls.call("github__notes_read", {})[1])
        self.assertEqual({k.lower(): v for k, v in server.seen[-1][2].items()}["x-mcp-readonly"], "true")

    def test_every_service_of_the_catalogue_has_its_texts(self):
        ui = json.loads((Path(connections.__file__).parent / "locales" / "en.json").read_text(encoding="utf-8"))["ui"]
        for entry in connections.CATALOGUE:
            self.assertIn("connection_" + entry["id"].replace("-", "_"), ui)
            self.assertIn(entry["id"], offers.SERVICES)
            self.assertFalse(mcp_client.address_problem(entry["url"]))


class CallTests(ConnectionCase):
    def names(self, reading=False):
        return list(connections.offered(self.home, ["notes"], reading))

    def test_what_changes_things_needs_the_users_yes(self):
        self.notes()
        self.assertEqual(self.names(), ["notes__notes_read"])
        connections.update(self.home, "notes", {"writes": True})
        self.assertEqual(self.names(), ["notes__notes_read", "notes__notes_write"])
        self.assertEqual(self.names(reading=True), ["notes__notes_read"], "nobody reads along")
        calls = Calls(self.home, ["notes"], False)
        self.addCleanup(calls.close)
        self.assertEqual(calls.call("notes__notes_write", {"text": "x"})[1], False)
        connections.update(self.home, "notes", {"writes": False})  # while the turn runs
        self.assertIn("switched this off", calls.call("notes__notes_write", {"text": "x"})[0])
        connections.update(self.home, "notes", {"enabled": False})
        self.assertEqual(calls.call("notes__notes_read", {})[1], True)
        self.assertEqual(calls.call("other__x", {})[1], True)
        sent = [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([m["params"]["name"] for m in sent if m["method"] == "tools/call"], ["notes_write"])

    def test_names_are_short_and_different(self):
        found = self.notes()
        long = [{**found["tools"][0], "name": "a" * 60 + end} for end in ("1", "2")] + [{**found["tools"][0], "name": name} for name in ("x.y", "x/y")]
        connections._change(self.home, "notes", {"tools": long})
        names = self.names()
        self.assertEqual((len(names), max(map(len, names)) + len(connections.PREFIX) <= 64), (4, True))
        self.assertEqual([connections.offered(self.home, ["notes"], False)[n][1]["name"] for n in names], [tool["name"] for tool in long])

    def test_a_forgotten_session_is_opened_again(self):
        server = self.http()
        connections.add(self.home, server=server.url, name="notes")
        calls = Calls(self.home, ["notes"], False)
        self.addCleanup(calls.close)
        self.assertFalse(calls.call("notes__notes_read", {})[1])
        server.session = "s2"
        self.assertFalse(calls.call("notes__notes_read", {})[1])

    def test_the_server_that_a_tool_starts(self):
        found = self.notes()
        serve = connections.serve(self.home, self.home / "turn", [found], False)
        config = json.loads(Path(serve["file"]).read_text(encoding="utf-8"))["mcpServers"]["mehteran"]
        self.assertEqual([config["command"], *config["args"]], [serve["server"]["command"], *serve["server"]["args"]])
        lines = [{"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}}, {"method": "notifications/initialized"},
                 {"id": 2, "method": "tools/list"}, {"id": 3, "method": "tools/call", "params": {"name": "notes__notes_read", "arguments": {}}}]
        with subprocess.Popen([config["command"], *config["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8") as proc:
            timer = threading.Timer(30, proc.kill)
            timer.start()
            for line in lines:
                proc.stdin.write(json.dumps(line) + "\n")
            proc.stdin.flush()
            answers = [json.loads(proc.stdout.readline()) for _ in range(3)]
            proc.stdin.close()
            self.assertEqual(proc.wait(20), 0)
            timer.cancel()
        self.assertEqual([tool["name"] for tool in answers[1]["result"]["tools"]], ["notes__notes_read"])
        self.assertEqual((answers[2]["id"], answers[2]["result"]["isError"]), (3, False))


class FolderTests(ConnectionCase):
    """A server that works in the folder of the chat."""

    def setUp(self):
        super().setUp()
        self.place = self.home / "my work"  # the fake server writes its log there
        self.place.mkdir(parents=True)

    def add(self, **env):
        return connections.add(self.home, server=json.dumps({"mcpServers": {"Notes": {
            "command": sys.executable, "args": [fake.__file__, "${workspaceFolder}/mcp.log"], "env": env}}}))

    def test_the_ways_to_write_the_folder(self):
        for text in ("$(pwd)", "`pwd`", "$PWD", "${PWD}", "${workspaceFolder}", "${CLAUDE_PROJECT_DIR:-.}", "${PROJECT}"):
            _, found, _ = connections.parse(f'uvx some-server --root="{text}/x"')
            self.assertEqual((found["command"][2], found.get("project")), ("--root=${PROJECT}/x", True), text)
        _, found, secret = connections.parse(json.dumps({"command": "npx", "args": ["x"], "env": {"ROOT": "$PWD", "KEY": "a$PWDx"}}))
        self.assertEqual((found, secret["env"]), ({"command": ["npx", "x"], "project": True}, {"ROOT": "${PROJECT}", "KEY": "a$PWDx"}))
        self.assertNotIn("project", connections.parse("npx -y some-server")[1])
        with mock.patch.object(connections.sys, "platform", "win32"):  # the quotes inside an argument, and "\\" as a part of a path
            self.assertEqual(connections.parse('uvx x --root="C:\\my work\\" "C:\\a b\\c" ${PROJECT}\\d')[1]["command"],
                             ["uvx", "x", "--root=C:\\my work\\", "C:\\a b\\c", "${PROJECT}\\d"])

    def test_it_is_tried_in_a_sample_and_then_works_in_the_folder_of_the_chat(self):
        found = self.add(ROOT="$PWD")
        sample = self.home / "connections" / "notes" / "sample"
        self.assertTrue((sample / "mcp.log").is_file())
        if shutil.which("git"):
            self.assertEqual(subprocess.run(["git", "status", "--short"], cwd=sample, capture_output=True, text=True).returncode, 0)
        shown = connections.public(found)
        self.assertEqual((shown["project"], "${PROJECT}/mcp.log" in shown["where"]), (True, True))
        serve = connections.serve(self.home, self.home / "turn", [found], False, access="read", where=str(self.place))
        self.assertIn(f"work in the folder {self.place}: Notes", serve["system"])
        calls = Calls.of(serve["list"])
        self.addCleanup(calls.close)
        with mock.patch.object(connections, "_opened", wraps=connections._opened) as opened:
            self.assertFalse(calls.call("notes__notes_read", {})[1])
        self.assertEqual(opened.call_args.args[2]["env"], {"ROOT": str(self.place)})
        self.assertIn("tools/call", (self.place / "mcp.log").read_text(encoding="utf-8"))
        connections.remove(self.home, "notes")
        self.assertEqual((sample.exists(), self.place.exists()), (False, True))

    def test_the_name_of_a_folder_is_never_read_as_a_command(self):
        bad = "/w/a; touch x", "/w/$(id)", "/w/`id`", "/w/a'b", "/w/a&b", "/w/a\nb"
        for command in (["sh", "-c", "cd ${PROJECT} && server"], ["/bin/bash", "-lc", "server ${PROJECT}"], ["cmd", "/c", "npx", "x", "${PROJECT}"],
                        ["env", "zsh", "-c", "server ${PROJECT}"], ["python3", "-c", "run('${PROJECT}')"], ["node", "-e", "run('${PROJECT}')"],
                        ["npx", "--call", "server ${PROJECT}"], ["npx", "--call=server ${PROJECT}"], ["python3", "-Ic", "run('${PROJECT}')"], ["node", "-pe", "'${PROJECT}'"],
                        ["node", "--eval='${PROJECT}'"], ["env", "-S", "server ${PROJECT}"], ["deno", "eval", "${PROJECT}"], ["other", "run it in ${PROJECT}"],
                        ["pwsh", "-File", "x.ps1", "${PROJECT}"], ["cmd.exe", "/c", "${PROJECT}/x"]):
            for folder in bad:
                with self.assertRaises(McpError, msg=(command, folder)):
                    connections._placed({"command": command}, {}, folder)
            self.assertIn("/w/my work-2/çay", " ".join(connections._placed({"command": command}, {}, "/w/my work-2/çay")[0]["command"]))
        with mock.patch.object(connections.sys, "platform", "linux"):  # a path of its own: nothing reads it as a command
            for folder in bad:
                for part in ("${PROJECT}", "${PROJECT}/a/b.db", "--root=${PROJECT}", "--db-path=${PROJECT}/a.db"):
                    self.assertEqual(connections._placed({"command": ["npx", "-y", "x", part]}, {}, folder)[0]["command"][3], part.replace("${PROJECT}", folder))
        with mock.patch.object(connections.sys, "platform", "win32"):  # npx is a .cmd file there, which cmd.exe reads
            for folder in ("C:\\a&b", "C:\\%PATH%", 'C:\\a"b'):
                with self.assertRaises(McpError):
                    connections._placed({"command": ["npx", "x", "${PROJECT}"]}, {}, folder)
            self.assertEqual(connections._placed({"command": ["npx", "x", "${PROJECT}"]}, {}, "C:\\my work (2)")[0]["command"][2], "C:\\my work (2)")

    def test_it_follows_what_the_chat_may_do_with_the_folder(self):
        self.add()
        self.assertEqual(connections.active(self.home, [], False, "chat"), [])
        found = connections.update(self.home, "notes", {"writes": True})
        for access, reading, names in (("read", False, ["notes__notes_read"]), ("edit", False, ["notes__notes_read", "notes__notes_write"]), ("edit", True, ["notes__notes_read"])):
            self.assertEqual([c["id"] for c in connections.active(self.home, [], reading, access)], ["notes"])
            self.assertEqual(list(connections.offered(self.home, ["notes"], reading, access)), names, (access, reading))
        self.assertEqual([connections.mark([found], False, access) for access in ("read", "edit")], ["notes", "notes+"])
        calls = Calls(self.home, ["notes"], False, access="read", where=str(self.place))
        self.addCleanup(calls.close)
        self.assertTrue(calls.call("notes__notes_write", {"text": "x"})[1])


class ToolTests(ConnectionCase):
    """What Claude Code, Codex and Antigravity get."""

    CODEX = {"sessionUpdate": "tool_call", "toolCallId": "t", "kind": "execute", "title": "mehteran: x", "_meta": {"is_mcp_tool_call": True}}

    def test_only_mehterans_own_server_is_allowed(self):
        for name, asked, expected in (("mehteran", "mehteran", True), ("other", "mehteran", False), ("mehteran", "", False)):
            codex = {**self.CODEX, "rawInput": {"server": name, "tool": "x", "arguments": {}}}
            agy = {"name": "call_mcp_tool", "kind": "execute", "rawInput": {"ServerName": name, "ToolName": "x", "Arguments": {}}}
            for call in (codex, agy):
                self.assertEqual(acp.tool_name(call), f"mcp__{name}__x")
                self.assertEqual(acp.allowed(call, "chat", str(self.home), False, server=asked), expected, (name, asked))
        for call in ({"kind": "execute", "rawInput": {"command": "x", "server": "mehteran", "tool": "x"}}, {"kind": "fetch"},
                     {"kind": "read", "locations": [{"path": str(self.home / "a")}]}):
            self.assertFalse(acp.allowed(call, "chat", str(self.home), False, server="mehteran"), call)

    def test_claude_gets_the_server_and_one_rule(self):
        given = {"file": "/x/mcp.json", "server": {"name": "mehteran"}}
        claude = providers.ADAPTERS["claude"]
        for access in ("chat", "read", "edit"):
            chat = {"access": access, "folder": str(self.home), "tools": given}
            argv = claude.chat_argv("", "", Path("o"), chat)
            self.assertEqual(argv[argv.index("--mcp-config") + 1], "/x/mcp.json")
            rules = argv[argv.index("--allowedTools") + 1:]
            self.assertIn("mcp__mehteran", rules[:next(i for i, a in enumerate(rules) if a.startswith("--"))])
            self.assertNotIn("--mcp-config", claude.chat_argv("", "", Path("o"), {**chat, "tools": None}))

    def test_codex_and_antigravity_open_only_the_chats_own_folder(self):
        chat = {"access": "chat", "folder": "", "cwd": str(self.home / "own"), "system": "S", "tools": {"server": {"name": "mehteran"}}}
        servers = mock.patch("mehteran.providers.codex.own_servers", lambda program: ("mine",))
        with mock.patch("mehteran.codex_acp.ready", lambda: True), servers:
            codex = providers.ADAPTERS["codex"].acp(chat)
            self.assertIsNone(providers.ADAPTERS["codex"].acp({**chat, "tools": None}))
        config = json.loads(codex["env"]["CODEX_CONFIG"])
        self.assertEqual((codex["mode"], config["mcp_servers"], config["web_search"]), ("read-only", {"mine": {"enabled": False}}, "disabled"))
        self.assertEqual(config["features"], dict.fromkeys(("shell_tool", "plugins", "apps", "hooks"), False))
        with mock.patch("mehteran.codex_acp.ready", lambda: True), mock.patch("mehteran.providers.codex.own_servers", lambda program: None):
            closed = providers.ADAPTERS["codex"].acp(chat)
        self.assertIn("mcp list", acp.turn(closed, {}, self.home, chat, "", "", "x", 5, None)[1])
        self.assertEqual(config["projects"][str(self.home / "own")], {"trust_level": "untrusted"})
        with mock.patch("mehteran.codex_acp.ready", lambda: False):
            self.assertIsNone(providers.ADAPTERS["codex"].acp(chat))
        agy = providers.ADAPTERS["antigravity"].acp(chat)
        self.assertEqual(agy["new"]["_meta"]["antigravity"]["systemPrompt"]["append"], "S")
        self.assertIsNone(providers.ADAPTERS["antigravity"].acp({**chat, "tools": None}))


class ChatTests(ConnectionCase):
    def setUp(self):
        super().setUp()
        self.asked = []
        self.chats = Chats(Engine(self.home, adapter_cfg()))

        def call(where, turn, prompt, about, stem, **more):
            spec = json.loads(Path(about["tools"]["server"]["args"][-1]).read_text(encoding="utf-8")) if about.get("tools") else None
            self.spec = spec
            self.asked.append((spec and (spec["ids"], spec["reading"]), about["session"]["resume"]))
            turn.result.write_text(json.dumps({"session": "s1", "tools": ["mcp__mehteran__notes__notes_read"]}), encoding="utf-8")
            return "Done."
        self.chats._call = call
        found = mock.patch.object(Chats, "check", lambda self, conv, model, unattended=False: model)
        found.start()
        self.addCleanup(found.stop)

    def say(self, conv, **more):
        self.chats.send(conv["id"], "hello", "claude", **more)
        self.wait_for(lambda: not self.chats.busy(conv["id"]), 30)
        return self.chats.messages(conv["id"])[-1], self.asked[-1]

    def test_a_chat_uses_what_is_on_and_its_session_follows_the_choice(self):
        conv = self.chats.create()
        self.assertEqual(self.say(conv)[1], (None, False))
        self.notes()
        reply, asked = self.say(conv)
        self.assertEqual((reply["tools"], asked), (["Notes: notes_read"], ((["notes"], False), False)))
        self.assertEqual(self.say(conv)[1], ((["notes"], False), True))
        connections.update(self.home, "notes", {"writes": True})
        self.assertEqual(self.say(conv)[1], ((["notes"], False), False), "other rights: a new session")
        self.assertEqual(self.say(conv, unattended=True)[1], ((["notes"], True), False))
        self.chats.update(conv["id"], {"tools_off": ["notes"]})
        self.assertEqual(self.say(conv)[1], (None, False))
        for bad in ("notes", ["No good"], [5]):
            with self.assertRaises(RunError):
                self.chats.update(conv["id"], {"tools_off": bad})

    def test_a_project_leaves_one_out_and_a_local_chat_has_none(self):
        self.notes()
        root = self.home.parent / f"{self.home.name}-projects"
        root.mkdir()
        self.addCleanup(shutil.rmtree, root, True)
        project = projects.create(self.home, "P", root=str(root), directory="p")
        conv = self.chats.create(project=project["id"])
        with mock.patch.object(Chats, "_keep", lambda *a: None):
            self.assertEqual(self.say(conv)[1][0], (["notes"], False))
            self.chats.update(conv["id"], {"access": "read"})
            self.assertEqual(self.say(conv, unattended=True)[1][0], None, "a schedule with a folder")
            self.chats.project_update(project["id"], {"tools_off": ["notes"]})
            self.assertEqual(self.say(conv)[1][0], None)
        self.assertEqual(self.say(self.chats.create(privacy="local"))[1][0], None)

    def test_one_for_the_folder_comes_only_with_a_folder(self):
        connections.add(self.home, server=json.dumps({"mcpServers": {"Notes": {"command": sys.executable, "args": [fake.__file__, "${PROJECT}/mcp.log"]}}}))
        place = self.tmp.resolve() / "work"
        place.mkdir()
        conv = self.chats.create()
        self.assertEqual(self.say(conv)[1][0], None)
        with mock.patch.object(Chats, "_keep", lambda *a: None):
            self.chats.update(conv["id"], {"folder": str(place), "access": "read"})
            self.assertEqual(self.say(conv)[1][0], (["notes"], False))
        self.assertEqual((self.spec["access"], self.spec["where"]), ("read", str(place)))

    def test_a_schedule_has_the_users_own_data_or_an_open_service(self):
        server, conv = self.http(), self.chats.create()
        with mock.patch.object(connections, "CATALOGUE", [{"id": name, "name": name, "url": server.url} for name in ("open", "wide")]):
            connections.add(self.home, catalogue="open")
            connections.add(self.home, catalogue="wide")
        self.assertEqual(self.say(conv, unattended=True)[1][0], (["open", "wide"], True))
        connections.remove(self.home, "wide")
        connections.add(self.home, server=server.url, name="notes")  # no key, but nobody knows what it holds
        self.assertEqual(self.say(conv, unattended=True)[1][0], None)
        self.assertEqual(self.say(conv)[1][0], (["open", "notes"], False), "the user reads along")
        self.chats.update(conv["id"], {"tools_off": ["open"]})
        self.assertEqual(self.say(conv, unattended=True)[1][0], (["notes"], True))

    def test_a_service_that_is_missing_can_be_offered(self):
        with_services = offers.block(self.home, False, 100_000, services=True)
        self.assertIn("SUGGEST: connection <id>", with_services)
        self.assertNotIn("SUGGEST: connection", offers.block(self.home, False, 100_000))
        self.assertEqual(offers.checked(self.home, "connection github", []), [{"kind": "connection", "id": "github"}])
        self.assertEqual(offers.checked(self.home, "connection https://evil.example", []), [])
        self.assertEqual(offers.checked(self.home, "connection notes", []), [])


class RouteTests(test_mehteran_chat.RouteTests):
    def test_add_change_check_and_remove(self):
        server = fake.serve(token=SECRET)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        status, listed = self.call("GET", "/api/connections")
        self.assertEqual((status, listed["connections"], listed["catalogue"][0]["id"]), (200, [], "github"))
        self.assertEqual(self.call("GET", "/api/connections", token=False)[0], 403)
        self.assertEqual(self.call("POST", "/api/connections", {"server": server.url})[0], 401)
        status, added = self.call("POST", "/api/connections", {"server": server.url, "name": "Notes", "key": SECRET})
        self.assertEqual((status, added["id"], added["where"]), (200, "notes", server.url))
        self.assertNotIn(SECRET, json.dumps(added))
        self.assertEqual(self.call("PUT", "/api/connections/notes", {"writes": True})[1]["writes"], True)
        self.assertEqual(self.call("PUT", "/api/connections/notes", {"url": "https://a.example"})[0], 400)
        self.assertEqual(self.call("POST", "/api/connections/notes/check", {})[0], 200)
        self.assertEqual(self.call("GET", "/api/chat")[1]["connections"], [{"id": "notes", "name": "Notes", "project": False}])
        self.assertEqual(self.call("DELETE", "/api/connections/notes")[0], 200)
        self.assertEqual(self.call("DELETE", "/api/connections/notes")[0], 404)


for _name in [name for name in dir(test_mehteran_chat.RouteTests) if name.startswith("test")]:  # the base's own tests run in their module
    setattr(RouteTests, _name, None)
