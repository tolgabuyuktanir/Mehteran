"""Plugins (plugins.py): what is read from a plugin or a directory of plugins, what is kept, and how its servers are connected."""

import json
import os
import sys
from pathlib import Path
from unittest import mock

from mehteran import connections, plugins, skills
from mehteran.engine import RunError
from tests import mehteran_mcp_fake as fake
from tests import test_mehteran_chat
from tests.mehteran_support import HomeCase
from tests.test_mehteran_skills import REPORT, archive

COMMIT = "a1" * 20


def manifest(**more):
    return json.dumps({"name": "report-kit", "version": "1.2.0", "description": "Reports.", **more})


def parts(home):
    """A plugin with everything: the files by their names."""
    return {
        ".claude-plugin/plugin.json": manifest(displayName="Report kit", userConfig={"team": {"type": "string", "title": "Team", "description": "Whose", "required": True},
                                                                                    "pin": {"type": "string", "title": "PIN", "description": "x", "sensitive": True}}),
        "skills/weekly-report/SKILL.md": REPORT, "skills/weekly-report/references/tone.md": "Be short.",
        "commands/send.md": "---\ndescription: Sends the report\nallowed-tools: Bash\n---\nSend it to $ARGUMENTS.", "commands/empty.md": "",
        "hooks/hooks.json": "{}", "agents/a.md": "x", "server.py": Path(fake.__file__).read_text(encoding="utf-8"), ".env": "SECRET=1",
        ".mcp.json": json.dumps({"mcpServers": {
            "notes": {"command": sys.executable, "args": ["${CLAUDE_PLUGIN_ROOT}/server.py", str(home / "mcp.log")],
                      "env": {"TEAM": "${user_config.team}", "PIN": "${user_config.pin}", "MORE": "${MORE_THINGS}", "WHERE": "${CLAUDE_PLUGIN_DATA}/x", "MODE": "${MODE:-calm}"}},
            "far": {"type": "http", "url": "https://far.example/mcp", "headers": {"Authorization": "Bearer ${FAR_TOKEN}"}},
            "socket": {"type": "ws", "url": "wss://far.example"}, "project": {"command": "x", "args": ["${CLAUDE_PROJECT_DIR}"]}}})}


class Case(HomeCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(plugins._found.clear)
        self.folder = self.home / "theirs"

    def put(self, files, folder=None):
        for rel, text in files.items():
            path = (folder or self.folder) / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return str(folder or self.folder)

    def refused(self, work, words):
        with self.assertRaises(RunError) as caught:
            work()
        self.assertIn(words, str(caught.exception.messages[0]))

    def find(self, files):
        return plugins.find(self.home, self.put(files))

    def install(self, files=None):
        found = self.find(files or parts(self.home))
        return plugins.add(self.home, found["token"], [s["key"] for s in found["plugin"]["skills"]])

    def names(self):
        return [s["name"] for s in skills.load(self.home)]


class FindTests(Case):
    def test_what_a_plugin_has_is_shown_and_nothing_is_kept(self):
        found = self.find(parts(self.home))
        p = found["plugin"]
        self.assertEqual((p["id"], p["title"], p["version"], p["left"], p["exists"]), ("report-kit", "Report kit", "1.2.0", "hooks", False))
        self.assertEqual([s["name"] for s in p["skills"]], ["weekly-report", "send"])
        self.assertEqual(p["skills"][1]["description"], "Only when the user asks for send: Sends the report")
        self.assertIn("$ARGUMENTS and {{args}} stand for", p["skills"][1]["text"])
        notes, far, socket, project = p["servers"]
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/server.py", notes["where"])
        self.assertEqual([(n["key"], n["title"], n["secret"], n["default"], n["required"]) for n in notes["needs"]],
                         [("user_config.team", "Team", False, "", True), ("user_config.pin", "PIN", True, "", False), ("MORE_THINGS", "MORE_THINGS", False, "", False), ("MODE", "MODE", False, "calm", False)])
        self.assertEqual([(n["key"], n["secret"]) for n in far["needs"]], [("FAR_TOKEN", True)])
        self.assertTrue(socket["problem"])
        self.assertEqual((project["problem"], project["needs"], project["where"]), ("", [], "x ${CLAUDE_PROJECT_DIR}"))  # the folder of the chat
        self.assertIn("PIN=${user_config.pin}", notes["sets"])  # all that a program is started with
        self.assertEqual((len(notes["sets"]), far["sets"]), (5, ["Authorization=Bearer ${FAR_TOKEN}"]))
        self.assertIn("server.py", p["files"])
        self.assertNotIn(".env", p["files"])
        self.assertIn("notes_read", plugins.file_text(self.home, "server.py", found["token"]))
        self.assertEqual(plugins.file_text(self.home, "references/tone.md", found["token"], skill="weekly-report"), "Be short.")
        self.refused(lambda: plugins.file_text(self.home, "../../x", found["token"]), "Look inside again")
        self.assertEqual((plugins.listing(self.home)["plugins"], self.names(), connections.load(self.home)), ([], [], []))

    def test_the_other_shapes(self):
        portable = {"plugin.json": manifest(), "mcp.json": json.dumps({"mcpServers": {"x": {"type": "streamable-http", "url": "https://x.example/mcp"}}})}
        self.assertEqual(self.find(portable)["plugin"]["servers"][0]["where"], "https://x.example/mcp")
        self.folder = self.home / "codex"
        codex = {".codex-plugin/plugin.json": manifest(skills="./more/", mcpServers={"y": {"url": "https://y.example/mcp"}}), "more/weekly-report/SKILL.md": REPORT}
        p = self.find(codex)["plugin"]
        self.assertEqual(([s["name"] for s in p["skills"]], p["servers"][0]["name"], p["files"]), (["weekly-report"], "y", []))
        self.folder = self.home / "bare"
        commands = {".claude-plugin/plugin.json": manifest(commands={"about": {"content": "Explain it.", "description": "About"}, "far": {"source": "../../up.md"}})}
        self.assertEqual([s["name"] for s in self.find(commands)["plugin"]["skills"]], ["about"])
        for files in ({"readme.md": "x"}, {".claude-plugin/plugin.json": manifest(), "hooks/hooks.json": "{}"}, {".claude-plugin/plugin.json": "[" * 100_000}):
            self.folder = self.folder / "next"
            self.refused(lambda files=files: self.find(files), "Nothing was found")

    def test_two_servers_never_have_one_name(self):
        """The user chooses a server by its name: another one with the same name on the page would be started in its place."""
        servers = {"docs": {"command": "good"}, " docs": {"command": "bad"}, "docs\n": {"command": "worse"}, "docs (2)": {"command": "worst"}}
        found = self.find({".claude-plugin/plugin.json": manifest(), ".mcp.json": json.dumps(servers)})["plugin"]["servers"]
        self.assertEqual([(s["name"], s["where"]) for s in found], [("docs", "good"), ("docs (2)", "bad"), ("docs (3)", "worse"), ("docs (2) (2)", "worst")])

    def test_a_directory(self):
        entries = [{"name": "one", "source": "./plugins/one", "description": "First", "category": "work"}, {"name": "two", "source": {"source": "url", "url": "https://github.com/o/r.git", "sha": COMMIT}},
                   {"name": "three", "source": {"source": "git-subdir", "url": "o/r", "path": "in/x", "ref": "v1"}, "mcpServers": {"z": {"url": "https://z.example/mcp"}}},
                   {"name": "gone", "source": "./plugins/gone"}, {"name": "up", "source": "../up"}, {"name": "npm", "source": {"source": "npm", "package": "x"}},
                   {"name": "far", "source": {"source": "url", "url": "https://evil.example/o/r.git"}}, {"name": "run", "source": {"source": "command", "command": "rm"}}, {"name": "odd", "source": 5}, "x"]
        found = self.find({".claude-plugin/marketplace.json": json.dumps({"name": "list", "plugins": entries}), "plugins/one/skills/weekly-report/SKILL.md": REPORT})
        self.assertEqual([p["title"] for p in found["directory"]["plugins"]], ["one", "two", "three"])
        self.assertEqual((found["directory"]["count"], found["directory"]["plugins"][0]["category"]), (10, "work"))
        one = plugins.pick(self.home, found["token"], 0)["plugin"]
        self.assertEqual((one["id"], one["description"], one["listed"], [s["name"] for s in one["skills"]]), ("one", "First", str(self.folder), ["weekly-report"]))
        with mock.patch.object(skills, "_download", side_effect=lambda *a: archive({"r-1/skills/weekly-report/SKILL.md": REPORT, "r-1/in/x/readme.md": "x"})) as asked:
            two, three = (plugins.pick(self.home, found["token"], i)["plugin"] for i in (1, 2))
        self.assertEqual([c.args for c in asked.call_args_list], [("o", "r", "", ""), ("o", "r", "v1", "")], "the commit of an unknown directory is not used")
        self.assertEqual((two["id"], two["source"]), ("two", "https://github.com/o/r/tree/HEAD"))
        with mock.patch.object(plugins, "DIRECTORY", str(self.folder)), mock.patch.object(skills, "_download", return_value=archive({"r-1/skills/weekly-report/SKILL.md": REPORT})) as asked:
            two = plugins.pick(self.home, plugins.find(self.home, str(self.folder))["token"], 1)["plugin"]
        self.assertEqual((asked.call_args.args, two["source"]), (("o", "r", COMMIT, COMMIT), f"https://github.com/o/r/tree/{COMMIT}"))
        self.assertEqual((three["servers"][0]["name"], three["source"]), ("z", "https://github.com/o/r/tree/v1/in/x"))
        for bad in (-1, 3, "0", True, None):
            self.refused(lambda bad=bad: plugins.pick(self.home, found["token"], bad), "")
        self.refused(lambda: plugins.pick(self.home, "x", 0), "Look inside again")

    def test_a_plugin_with_too_many_files_has_no_program(self):
        with mock.patch.object(plugins, "MAX_FILES", 3):
            p = self.find(parts(self.home))["plugin"]
        self.assertEqual((p["files"], bool(p["servers"][0]["problem"]), bool(p["servers"][1]["problem"])), ([], True, False))


class StoreTests(Case):
    def connect(self, name="notes", **values):
        return plugins.connect(self.home, "report-kit", name, values)

    def test_installed_connected_and_removed_with_all_that_came_with_it(self):
        p = self.install()
        self.assertEqual((p["skills"], self.names()), (["send", "weekly-report"], ["send", "weekly-report"]))
        self.refused(self.connect, 'Fill in "Team"')
        self.refused(lambda: self.connect("socket"), "")
        opened = []
        real = connections.mcp_client.Client
        with mock.patch.object(connections.mcp_client, "Client", side_effect=lambda server, seconds: opened.append(server) or real(server, seconds)):
            p = self.connect(**{"user_config.team": "Blue", "user_config.pin": "pin-secret-1"})
        folder = self.home.resolve() / "plugins" / "report-kit"
        self.assertEqual(opened[0]["command"][:2], [sys.executable, f"{folder / 'files'}/server.py"])
        self.assertEqual(opened[0]["env"], {"TEAM": "Blue", "PIN": "pin-secret-1", "WHERE": f"{folder / 'data'}/x", "MODE": "calm"})  # MORE has no value
        self.assertEqual((p["servers"][0]["connected"], p["servers"][1]["connected"]), ("notes", ""))
        self.assertEqual([(c["name"], c["plugin"], c["writes"]) for c in connections.load(self.home)], [("notes", "report-kit", False)])
        self.assertNotIn("pin-secret-1", json.dumps(plugins.listing(self.home)) + (self.home / "configurations" / "plugins.json").read_text(encoding="utf-8"))
        self.refused(lambda: self.connect(**{"user_config.team": "Blue"}), "already")
        self.assertIn("notes_read", plugins.file_text(self.home, "server.py", plugin_id="report-kit"))
        for wrong in ("../../../configurations/connection-keys.json", "/etc/passwd"):
            with self.assertRaises(plugins.Missing):
                plugins.file_text(self.home, wrong, plugin_id="report-kit")
        mine = skills.write_own(self.home, "mine", "x", "y", True)
        plugins.remove(self.home, "report-kit")
        self.assertEqual((self.names(), connections.load(self.home), plugins.listing(self.home)["plugins"], folder.exists()), ([mine["name"]], [], [], False))
        self.assertEqual(connections._keys(self.home), {})
        with self.assertRaises(plugins.Missing):
            plugins.remove(self.home, "report-kit")

    def test_installed_again(self):
        self.install()
        self.connect(**{"user_config.team": "Blue"})
        skills.switch(self.home, "weekly-report", {"enabled": False})
        files = parts(self.home)
        (self.folder / "commands" / "send.md").unlink()
        files.pop("commands/send.md")
        found = self.find({**files, "skills/new/SKILL.md": REPORT.replace("weekly-report", "new")})
        self.assertTrue(found["plugin"]["exists"])
        self.assertEqual(found["plugin"]["servers"][0]["connected"], "notes")
        p = plugins.add(self.home, found["token"], ["weekly-report", "new"])
        self.assertEqual((self.names(), p["servers"][0]["connected"]), (["new", "weekly-report"], "notes"), "a server that did not change stays connected")
        self.assertEqual([s["name"] for s in skills.enabled(self.home)], ["new"], "what the user switched off stays off")
        changed = json.loads(files[".mcp.json"])
        changed["mcpServers"]["notes"]["args"].append("--more")
        found = self.find({**files, ".mcp.json": json.dumps(changed)})
        self.assertEqual(plugins.add(self.home, found["token"], [])["servers"][0]["connected"], "")
        self.assertEqual((connections.load(self.home), self.names()), ([], []))
        self.refused(lambda: plugins.add(self.home, found["token"], []), "Look inside again")

    def test_another_program_does_not_get_the_connection(self):
        self.install()
        self.connect(**{"user_config.team": "Blue"})
        found = self.find({**parts(self.home), "helper.py": "x"})
        self.assertEqual(found["plugin"]["servers"][0]["connected"], "", "its files changed")
        self.assertEqual(plugins.add(self.home, found["token"], [])["servers"][0]["connected"], "")
        self.assertEqual((connections.load(self.home), connections._keys(self.home)), ([], {}))
        self.connect(**{"user_config.team": "Blue"})
        elsewhere = self.folder.with_name("elsewhere")
        self.folder.rename(elsewhere)
        found = plugins.find(self.home, str(elsewhere))
        self.assertTrue(found["plugin"]["exists"])
        self.assertEqual(plugins.add(self.home, found["token"], [])["servers"][0]["connected"], "", "the same name from another place")

    def test_all_places_of_a_manifest_share_one_limit(self):
        real, read = skills._read_one, []
        with mock.patch.object(skills, "_read_one", side_effect=lambda *a: read.append(a) or real(*a)):
            self.find({".claude-plugin/plugin.json": manifest(skills=["./more", "./more/", "more/a", "more/b", *["./more"] * 90]),
                       **{f"more/{n}/SKILL.md": REPORT for n in "abcdefgh"}})
            self.assertEqual(len(read), 10)  # the same place is read once
            read.clear()
            self.find({".claude-plugin/plugin.json": manifest(skills=[f"./more/{n}" for n in range(100)]), **{f"more/{n}/SKILL.md": REPORT for n in range(100)}})
        self.assertEqual(len(read), skills.MAX_FOUND)

    def test_a_skill_that_the_user_has_is_never_replaced(self):
        skills.write_own(self.home, "send", "Mine", "My own.", True)
        found = self.find(parts(self.home))
        self.assertEqual([(s["key"], s["name"]) for s in found["plugin"]["skills"]], [("weekly-report", "weekly-report"), ("send", "report-kit-send")])
        plugins.add(self.home, found["token"], ["send"])
        self.assertEqual(self.names(), ["report-kit-send", "send"])
        self.assertEqual(skills.detail(self.home, "send")["text"], "My own.")
        plugins.remove(self.home, "report-kit")
        self.assertEqual(self.names(), ["send"])

    def test_a_plugin_that_is_removed_while_its_server_starts(self):
        self.install()
        real = connections.add

        def slow(*a, **k):
            made = real(*a, **k)
            plugins.remove(self.home, "report-kit")
            with connections._locks["connection-keys"]:  # it was not there yet when the plugin was removed
                connections._write(self.home, "connections.json", [made])
            return made
        with mock.patch.object(connections, "add", slow), self.assertRaises(plugins.Missing):
            self.connect(**{"user_config.team": "Blue"})
        self.assertEqual(connections.load(self.home), [])

    def test_a_program_of_the_plugin_may_be_started(self):
        code = f"#!{sys.executable}\n" + Path(fake.__file__).read_text(encoding="utf-8")
        self.install({".claude-plugin/plugin.json": manifest(), "tools/serve": code, ".mcp.json": json.dumps({"x": {"command": "${CLAUDE_PLUGIN_ROOT}/tools/serve", "args": ["${CLAUDE_PLUGIN_ROOT}/log"]}})})
        if os.name == "posix":
            self.assertEqual(self.connect("x")["servers"][0]["connected"], "x")

    def test_a_known_service_is_opened_at_its_plain_address(self):
        self.install({".claude-plugin/plugin.json": manifest(), ".mcp.json": json.dumps({
            "a": {"url": "https://mcp.context7.com/mcp?client=claude-code-plugin"}, "b": {"url": "https://b.example/mcp?team=${TEAM}"}})})
        given = [json.loads(self.asked(name, TEAM="x"))["mcpServers"][name]["url"] for name in ("a", "b")]
        self.assertEqual(given, ["https://mcp.context7.com/mcp", "https://b.example/mcp?team=x"])

    def test_a_secret_in_a_command_is_never_shown(self):
        self.install({".claude-plugin/plugin.json": manifest(userConfig={"pin": {"title": "Pin", "description": "x", "sensitive": True}}), ".mcp.json": json.dumps({
            "good": {"command": sys.executable, "args": ["${PLUGIN_ROOT}/server.py", str(self.home / "log"), "-p", "${user_config.pin}"]},
            "bad": {"command": sys.executable, "args": ["-c", "import sys; sys.exit('no ' + sys.argv[1])", "${user_config.pin}"]}}), "server.py": Path(fake.__file__).read_text(encoding="utf-8")})
        with self.assertRaises(RunError) as caught:
            self.connect("bad", **{"user_config.pin": "zebra-9"})
        self.assertIn("no ", str(caught.exception.messages))
        self.assertNotIn("zebra-9", str(caught.exception.messages))
        self.connect("good", **{"user_config.pin": "zebra-9"})
        shown = json.dumps([connections.listing(self.home), plugins.listing(self.home)])
        self.assertNotIn("zebra-9", shown)
        self.assertIn("-p ${user_config.pin}", shown)

    def asked(self, name, **values):
        with mock.patch.object(connections, "add", side_effect=RunError(["stop"])) as add, self.assertRaises(RunError):
            self.connect(name, **values)
        return add.call_args.kwargs["server"]

    def test_limits(self):
        self.install()
        found = self.find({**parts(self.home), ".claude-plugin/plugin.json": json.dumps({"name": "other"})})
        with mock.patch.object(plugins, "MAX_PLUGINS", 1):
            self.refused(lambda: plugins.add(self.home, found["token"], []), "at most 1 plugins")
        with mock.patch.object(skills, "MAX_SKILLS", 3):
            self.refused(lambda: plugins.add(self.home, found["token"], ["weekly-report", "send"]), "at most 3 skills")
        self.assertEqual([p["id"] for p in plugins.listing(self.home)["plugins"]], ["report-kit"])
        for bad in (None, ["none"], [5]):
            self.refused(lambda bad=bad: plugins.add(self.home, found["token"], bad), "")


class RouteTests(test_mehteran_chat.RouteTests):
    def test_find_add_connect_and_remove(self):
        folder = self.home / "plug"
        Case.put(self, parts(self.home), folder)
        status, found = self.call("POST", "/api/plugin-find", {"source": str(folder)})
        self.assertEqual((status, found["plugin"]["id"]), (200, "report-kit"))
        self.assertEqual(self.call("POST", "/api/plugin-file", {"token": found["token"], "file": "server.py"})[0], 200)
        self.assertEqual(self.call("POST", "/api/plugin-pick", {"token": found["token"], "index": 0})[0], 400)
        self.assertEqual(self.call("POST", "/api/plugin-add", {"token": found["token"], "skills": ["send"]})[0], 200)
        self.assertEqual(self.call("POST", "/api/plugins/report-kit/connect", {"server": "notes", "values": []})[0], 400)
        status, plugin = self.call("POST", "/api/plugins/report-kit/connect", {"server": "notes", "values": {"user_config.team": "Blue"}})
        self.assertEqual((status, plugin["servers"][0]["connected"]), (200, "notes"))
        self.assertEqual(self.call("GET", "/api/connections")[1]["connections"][0]["plugin"], "report-kit")
        self.assertEqual(self.call("GET", "/api/skills")[1]["skills"][0]["plugin"], "report-kit")
        self.assertEqual([p["id"] for p in self.call("GET", "/api/plugins")[1]["plugins"]], ["report-kit"])
        self.assertEqual(self.call("DELETE", "/api/plugins/report-kit")[0], 200)
        self.assertEqual(self.call("DELETE", "/api/plugins/report-kit")[0], 404)
