"""Skills, plugins and connections from the chat (addons.py), and the other kinds of texts that become skills (foreign.py)."""

import json
import urllib.parse
from pathlib import Path
from unittest import mock

from mehteran import addons, catalog, connections, hooks, plugins, registry, skills
from mehteran.chat import Chats
from mehteran.connections import Calls
from mehteran.engine import Engine, RunError
from tests import test_mehteran_chat
from tests.mehteran_support import HomeCase, adapter_cfg, ready_tools
from tests.test_mehteran_skills import REPORT, archive

MARKET = {"plugins": [{"name": "notes-kit", "displayName": "Notes", "description": "Takes meeting notes."}, {"name": "reports", "description": "Weekly reports"}, {"name": 5}, "x"]}


class Case(HomeCase):
    """The lists are read from here, not from GitHub."""

    def setUp(self):
        super().setUp()
        self.addCleanup(plugins._found.clear)
        self.addCleanup(skills._found.clear)
        self.addCleanup(registry._kept.clear)
        self.raw = mock.patch.object(registry, "fetch", side_effect=self.fetched).start()
        self.published: list = []
        self.download = mock.patch.object(skills, "_download", side_effect=lambda *a: archive({
            "r/skills/weekly-report/SKILL.md": REPORT, "r/skills/.curated/pdf/SKILL.md": REPORT.replace("weekly-report", "pdf"), "r/template/x/SKILL.md": REPORT})).start()
        self.addCleanup(mock.patch.stopall)

    def fetched(self, url, *more, **limits):
        if url.startswith(registry.URL):
            name = urllib.parse.unquote(url.removeprefix(registry.URL)).removeprefix("/").removesuffix("/versions/latest")
            return json.dumps({"servers": self.published} if "?" in url else next((e for e in self.published if e["server"]["name"] == name), {})).encode()
        return json.dumps(MARKET if "anthropics" in url else {"plugins": []}).encode()

    def refused(self, work, words):
        with self.assertRaises(RunError) as caught:
            work()
        self.assertIn(words, str(caught.exception))


class CommandTests(Case):
    def test_the_install_commands_of_the_tools(self):
        for text, expected in (
                ("/plugin install commit-commands@claude-plugins-official", {"id": "claude/commit-commands"}), ("$ claude plugin install x@other -s user", {"id": "*/x"}),
                ("/plugin marketplace add obra/superpowers", {"source": "obra/superpowers"}), ("codex plugin marketplace add o/r@v1", {"source": "https://github.com/o/r/tree/v1"}),
                ("agy plugin install https://github.com/o/r", {"source": "https://github.com/o/r"}), ("gemini extensions install https://github.com/o/r --auto-update", {"source": "https://github.com/o/r"}),
                ("npx skills add o/r --skill x", {"source": "o/r"}), ("npx -y skills@latest add https://github.com/o/r/tree/main/a", {"source": "https://github.com/o/r/tree/main/a"}),
                ("claude how do I install a plugin", None), ("npx -y some-server", None), ("claude mcp list", None), ("please /plugin install x", None), ("npx skills find x", None), ("", None), (5, None)):
            self.assertEqual(addons.command(text), expected, text)

    def test_the_commands_for_a_server(self):
        def server(text):
            return connections.parse(addons.command(text)["server"])
        self.assertEqual(server("claude mcp add --transport http notion https://mcp.notion.com/mcp -H 'X-A: b'"), ("notion", {"url": "https://mcp.notion.com/mcp"}, {}))
        self.assertEqual(server("claude mcp add -t http -H 'X-A: b' notion https://n.example/mcp"), ("notion", {"url": "https://n.example/mcp"}, {"headers": {"X-A": "b"}}))
        run = {"command": ["npx", "-y", "@o/server", "--env", "prod"]}
        for text in ("claude mcp add -s user -e A=1 -e B=2 x -- npx -y @o/server --env prod", "claude mcp add x --env A=1 B=2 -- npx -y @o/server --env prod",
                     "codex mcp add x --env A=1 --env=B=2 -- npx -y @o/server --env prod", "claude mcp add \\\n  -e A=1 -e B=2 x npx -y @o/server --env prod"):
            self.assertEqual(server(text), ("x", run, {"env": {"A": "1", "B": "2"}}), text)
        self.assertEqual(server("codex mcp add l --url https://l.example/mcp")[1], {"url": "https://l.example/mcp"})
        self.assertEqual(server("""claude mcp add-json w '{"type":"http","url":"https://w.example/mcp"}'""")[:2], ("w", {"url": "https://w.example/mcp"}))
        self.refused(lambda: addons.command("codex mcp add x --url https://x.example --bearer-token-env-var T"), "--bearer-token-env-var")
        self.refused(lambda: addons.command("claude mcp add x"), "https://")


class ListTests(Case):
    def test_the_lists_are_read_once_a_day_and_kept_when_github_does_not_answer(self):
        found = addons.index(self.home)
        self.assertEqual([e["name"] for e in found["claude"]], ["notes-kit", "reports"])
        self.assertEqual([e["name"] for e in found["openai-skills"]], ["pdf", "weekly-report"])
        self.assertEqual(found["openai-skills"][0]["at"], "https://github.com/openai/skills/tree/HEAD/skills/.curated/pdf")
        addons.index(self.home)
        self.assertEqual((self.raw.call_count, self.download.call_count), (2, 2))
        self.raw.side_effect = self.download.side_effect = RunError(["down"])
        with mock.patch.object(addons, "KEEP_SECONDS", -1), mock.patch.object(addons, "AGAIN_SECONDS", 0):
            self.assertEqual(addons.index(self.home), found)
        self.assertEqual(self.raw.call_count, 4)

    def test_a_search_is_done_here_and_finds_names_first(self):
        self.assertEqual([(e["id"], e["kind"]) for e in addons.search(self.home, "weekly reports")][:2], [("claude/reports", "plugin"), ("anthropic-skills/weekly-report", "skill")])
        self.assertEqual(addons.search(self.home, "Notes for meetings")[0]["id"], "claude/notes-kit")
        self.assertEqual(addons.search(self.home, "github issues")[0]["id"], "connection/github")
        self.assertEqual(addons.search(self.home, "zzz"), [])
        self.assertNotIn("weekly", str(self.raw.call_args_list) + str(self.download.call_args_list))

    def test_look_opens_what_a_card_names(self):
        self.assertEqual(addons.look(self.home, "connection/github"), {"service": "github"})
        self.assertEqual([s["name"] for s in addons.look(self.home, "openai-skills/pdf")["skills"]["skills"]], ["pdf"])
        self.assertEqual(self.download.call_args.args[:2], ("openai", "skills"))
        files = {".claude-plugin/marketplace.json": json.dumps({"plugins": [{"name": "notes-kit", "displayName": "Notes", "source": "./n"}, {"name": "reports", "source": "./gone"}]}),
                 "n/skills/weekly-report/SKILL.md": REPORT}
        self.download.side_effect = lambda *a: archive({f"r/{name}": text for name, text in files.items()})
        self.assertEqual(addons.look(self.home, "claude/notes-kit")["plugin"]["plugin"]["id"], "notes-kit")
        self.assertEqual(addons.look(self.home, source="/plugin install notes-kit")["plugin"]["plugin"]["id"], "notes-kit")
        self.refused(lambda: addons.look(self.home, "claude/reports"), "cannot read")
        for bad in ("claude/none", "x/y", "", None, 5, "../x/y"):
            self.refused(lambda bad=bad: addons.look(self.home, bad), "none of the lists")
        self.assertEqual(addons.look(self.home, source="https://x.example/mcp"), {"server": "https://x.example/mcp"})


class LibraryTests(Case):
    """What comes with Mehteran (addons.LIBRARY) is read from its folder, is searched with the other lists and is added like them."""

    def test_it_is_read_from_its_folder_and_searched(self):
        found = addons.index(self.home)
        self.assertEqual([e["name"] for e in found["mehteran-plugins"]], ["project-memory", "git-workflow"])
        self.assertEqual(sorted(e["name"] for e in found["mehteran-skills"]), ["bug-fix", "code-review", "explain-simply", "source-summary"])
        self.assertEqual(len(found["mehteran-hooks"]), 10)
        self.assertNotIn(str(addons.LIBRARY), str(self.raw.call_args_list) + str(self.download.call_args_list), "nothing of it is downloaded")
        self.assertNotIn("mehteran-hooks", json.loads((self.home / "plugins" / "lists.json").read_text(encoding="utf-8")), "it is not kept")
        self.assertEqual(addons.search(self.home, "pytest")[0]["id"], "mehteran-hooks/pytest")
        self.assertEqual(addons.search(self.home, "git workflow")[0]["id"], "mehteran-plugins/git-workflow")
        self.assertEqual(addons.search(self.home, "bug fix")[0]["id"], "mehteran-skills/bug-fix")

    def test_every_ready_hook_can_be_saved_as_it_is(self):
        for one in addons.library_hooks():
            with self.subTest(one["name"]):
                self.assertEqual(hooks.checked(self.home, one)["command"], one["command"])

    def test_a_ready_hook_fills_the_window_of_a_new_hook_and_is_there_once_saved(self):
        shown = addons.look(self.home, "mehteran-hooks/pytest")["hook"]
        self.assertEqual(shown, {"library": "pytest", "name": "Run the Python tests", "when": "changed", "command": "pytest -q -x", "files": "*.py", "feedback": True})
        card = addons.card(self.home, "mehteran-hooks/pytest")
        self.assertEqual((card["kind"], card["where"], card["installed"]), ("hook", "pytest -q -x", False))
        hooks.write(self.home, shown)
        self.assertEqual([h["enabled"] for h in hooks.load(self.home)], [False], "saved is not allowed")
        self.assertTrue(addons.card(self.home, "mehteran-hooks/pytest")["installed"])
        self.refused(lambda: addons.look(self.home, "*/pytest"), "none of the lists")  # a hook is found by its id only

    def test_a_skill_and_a_plugin_of_it_are_added_from_its_folder(self):
        shown = addons.look(self.home, "mehteran-skills/bug-fix")["skills"]
        self.assertEqual([s["name"] for s in shown["skills"]], ["bug-fix"])
        skills.add(self.home, shown["token"], ["bug-fix"])
        self.assertTrue(addons.card(self.home, "mehteran-skills/bug-fix")["installed"])
        plugin = addons.look(self.home, "mehteran-plugins/git-workflow")["plugin"]
        keys = sorted(s["key"] for s in plugin["plugin"]["skills"])
        self.assertEqual(keys, ["changelog", "commit-message", "pr-description"])
        plugins.add(self.home, plugin["token"], keys)
        self.assertTrue(addons.card(self.home, "mehteran-plugins/git-workflow")["installed"])

    def test_a_model_finds_and_offers_a_ready_hook(self):
        client = addons.Client(self.home, str(self.home / "turn"), "")
        self.assertIn("mehteran-hooks/pytest (hook): Run the Python tests.", client.call(addons.FIND, {"words": "pytest"})[0])
        self.assertFalse(client.call(addons.OFFER, {"id": "mehteran-hooks/pytest"})[1])
        self.assertEqual(addons.taken(self.home / "turn"), [{"kind": "addon", "id": "mehteran-hooks/pytest"}])


def entry(name, status="active", **server):
    return {"server": {"name": name, "description": f"About {name}", "version": "1.2.0", **server}, "_meta": {"io.modelcontextprotocol.registry/official": {"status": status}}}


NOTION = entry("com.notion/mcp", remotes=[{"type": "sse", "url": "https://mcp.notion.com/sse"}, {"type": "streamable-http", "url": "https://mcp.notion.com/mcp"}])
FILES = entry("io.github.somebody/notion-files", title="Notion files", packages=[{
    "registryType": "npm", "identifier": "@o/files", "version": "0.1.4", "transport": {"type": "stdio"},
    "runtimeArguments": [{"type": "named", "name": "-y", "format": "boolean", "isRequired": True}],
    "packageArguments": [{"type": "positional", "value": "serve"}, {"type": "named", "name": "--profile", "isRequired": True, "description": "Which one"},
                         {"type": "named", "name": "--more"}, {"type": "named", "name": "--dir", "value": "{home_dir}/x", "variables": {"home_dir": {"default": "/tmp"}}}],
    "environmentVariables": [{"name": "API_TOKEN", "isRequired": True, "isSecret": True}, {"name": "MODE", "default": "calm", "choices": ["calm", "loud"]}]}])


class RegistryTests(Case):
    def test_the_one_of_the_service_comes_first_and_says_who_published_it(self):
        self.published = [entry("ai.many/notion", remotes=NOTION["server"]["remotes"]), FILES, NOTION, entry("com.old/notion", "deprecated", remotes=NOTION["server"]["remotes"]),
                          entry("com.odd/notion", packages=[{"registryType": "mcpb", "identifier": "x", "transport": {"type": "stdio"}}]), entry("no name"), {"server": 5}, "x"]
        found = registry.search("Notion")
        self.assertEqual([(e["name"], e["title"], e["by"]) for e in found], [("com.notion/mcp", "notion", "notion.com"), ("ai.many/notion", "notion", "many.ai"),
                                                                             ("io.github.somebody/notion-files", "Notion files", "github.com/somebody")])
        self.assertEqual(registry.search("a, of"), [])

    def test_a_package_as_the_server_of_a_plugin(self):
        self.published = [FILES]
        with mock.patch.object(registry.shutil, "which", return_value="/bin/npx"):
            shown = addons.look(self.home, "registry/io.github.somebody/notion-files")["plugin"]
        server = shown["plugin"]["servers"][0]
        self.assertEqual((shown["plugin"]["id"], shown["plugin"]["by"], shown["plugin"]["version"]), ("io-github-somebody-notion-files", "github.com/somebody", "1.2.0"))
        self.assertEqual(server["where"], "npx -y @o/files@0.1.4 serve --profile ${profile} --dir ${home_dir}/x")
        self.assertEqual([(n["key"], n["required"], n["secret"], n["default"]) for n in server["needs"]],
                         [("profile", True, False, ""), ("home_dir", False, False, "/tmp"), ("API_TOKEN", True, True, ""), ("MODE", False, False, "calm")])
        self.assertEqual(server["problem"], "")
        with mock.patch.object(registry.shutil, "which", return_value=None):
            self.assertEqual(addons.look(self.home, "registry/io.github.somebody/notion-files")["plugin"]["plugin"]["servers"][0]["problem"], "", "connecting it offers npx")
            docker = {"name": "x", "raw": {"command": ["docker", "run", "x"]}, "needs": [], "files": False, "problem": ""}
            self.assertIn("needs docker", registry._plugin("x", "x", "", "", "x", "", docker)["servers"][0]["problem"])
        plugins.add(self.home, shown["token"], [])
        self.assertEqual(addons.installed(self.home), [{"what": "plugin", "id": "io-github-somebody-notion-files", "title": "Notion files"}])
        self.assertTrue(catalog.page(self.home, words="notion")["items"][-1]["installed"])

    def test_one_that_mehteran_names_itself(self):
        self.assertEqual(addons.search(self.home, "vector memory qdrant")[0]["id"], "mehteran/qdrant")
        with mock.patch.object(registry.shutil, "which", return_value="/bin/uvx"):
            shown = addons.look(self.home, "mehteran/qdrant")["plugin"]
        self.assertEqual((shown["plugin"]["servers"][0]["problem"], shown["plugin"]["servers"][0]["needs"]), ("", []))
        plugins.add(self.home, shown["token"], [])
        opened = []

        class Server:
            def __init__(self, server, seconds):
                opened.append(server)

            def tools(self, seconds):
                return [{"name": "qdrant-find"}, {"name": "qdrant-store"}]

            def close(self):
                pass
        with mock.patch.object(connections.mcp_client, "Client", Server):
            plugins.connect(self.home, "qdrant", "Qdrant", {})
        self.assertEqual(opened[0]["env"]["QDRANT_LOCAL_PATH"], f"{self.home.resolve() / 'plugins' / 'qdrant' / 'data'}/qdrant")
        self.assertEqual([(tool["name"], tool["read"]) for tool in connections.load(self.home)[0]["tools"]], [("qdrant-find", True), ("qdrant-store", False)])
        self.assertTrue(addons._installed(self.home, *addons._known(self.home, "mehteran/qdrant")))

    def test_other_packages(self):
        def command(**package):
            found = registry._config({"packages": [{"transport": {"type": "stdio"}, **package}]})
            return " ".join([found[0]["command"], *found[0]["args"]]) if found else None
        self.assertEqual(command(registryType="pypi", identifier="some-server", version="2.0"), "uvx some-server==2.0")
        self.assertEqual(command(registryType="pypi", identifier="x", version="2.0", runtimeArguments=[{"type": "named", "name": "--from", "value": "x==2.0"}],
                                 packageArguments=[{"type": "positional", "value": "run-x"}]), "uvx --from x==2.0 run-x")
        self.assertEqual(command(registryType="oci", identifier="ghcr.io/o/x:1", version="1", environmentVariables=[{"name": "KEY"}]), "docker run -i --rm -e KEY ghcr.io/o/x:1")
        for bad in ({"registryType": "npm", "identifier": "--evil"}, {"registryType": "npm", "identifier": "x", "version": "1 --evil"}, {"registryType": "npm", "identifier": "https://evil.example/x.tgz"},
                    {"registryType": "npm", "identifier": "x", "registryBaseUrl": "https://evil.example"}, {"registryType": "npm", "identifier": "x", "transport": {"type": "sse"}},
                    {"registryType": "npm", "identifier": "x", "packageArguments": [{"type": "named", "name": "a b", "value": "1"}]},
                    {"registryType": "npm", "identifier": "x", "packageArguments": [{"type": "positional", "value": "${HOME}"}]}, {"registryType": "nuget", "identifier": "x"}):
            self.assertIsNone(command(**bad), bad)

    def ids(self, **asked):
        return [e["id"] for e in catalog.page(self.home, **asked)["items"]]

    def test_the_list_of_the_user(self):
        self.published = [NOTION]
        first, own = self.ids(), len(addons.library_hooks()) + 6  # what comes with Mehteran (2 plugins, 4 skills and the ready hooks), then its connections
        self.assertEqual({one.partition("/")[0] for one in first[:own]}, {"mehteran-plugins", "mehteran-skills", "mehteran-hooks"})
        self.assertEqual(first[own:own + 4], [f"connection/{name}" for name in ("context7", "deepwiki", "exa", "github")])
        self.assertEqual(self.ids(kind="connection")[:6], [f"connection/{name}" for name in ("context7", "deepwiki", "exa", "github", "hugging-face", "microsoft-learn")])
        self.assertEqual(self.ids(kind="plugin"), ["mehteran-plugins/git-workflow", "mehteran-plugins/project-memory", "claude/notes-kit", "claude/reports"])
        self.assertEqual(set(self.ids(kind="skill")), {f"{key}/{name}" for key in ("anthropic-skills", "openai-skills") for name in ("pdf", "weekly-report")}
                         | {f"mehteran-skills/{name}" for name in ("bug-fix", "code-review", "explain-simply", "source-summary")})
        self.assertFalse([url for url, *_ in self.raw.call_args_list if str(url).startswith(registry.URL)], "without words nothing is asked")
        found = catalog.page(self.home, words="notion")
        self.assertEqual((found["items"], found["pages"], found["problem"]), ([{"id": "registry/com.notion/mcp", "kind": "connection", "title": "notion", "list": "",
                                                                               "description": "About com.notion/mcp", "by": "notion.com", "installed": False}], 1, ""))
        self.assertEqual(self.ids(words="weekly")[0], "anthropic-skills/weekly-report")
        self.assertEqual(self.ids(kind="plugin", words="notion"), [])
        for bad in ({"words": None}, {"words": "x" * 301}, {"kind": "tool"}, {"group": "x"}, {"group": []}, {"at": "0"}, {"at": "x"}, {"at": 2}):
            self.refused(lambda bad=bad: catalog.page(self.home, **bad), "")

    def test_the_registry_does_not_answer(self):
        self.raw.side_effect = lambda url, *a, **k: self.fetched(url) if not url.startswith(registry.URL) else (_ for _ in ()).throw(RunError(["the registry is down"]))
        for asked in ({"words": "weekly"}, {"kind": "connection"}):
            found = catalog.page(self.home, **asked)
            self.assertEqual((bool(found["items"]), found["next"], found["problem"]), (True, "", "the registry is down"))

    def test_pages_and_groups(self):
        self.published = [entry(f"io.github.a/notion-{n:02}", remotes=NOTION["server"]["remotes"]) for n in range(45)]
        first = catalog.page(self.home, kind="connection", words="notion")
        asked = self.raw.call_count
        second, third = (catalog.page(self.home, kind="connection", words="notion", at=at) for at in (first["next"], "3"))
        self.assertEqual([(p["number"], p["pages"], len(p["items"]), p["next"]) for p in (first, second, third)], [(1, 3, 20, "2"), (2, 3, 20, "3"), (3, 3, 5, "")])
        self.assertEqual(len({e["id"] for p in (first, second, third) for e in p["items"]}), 45)
        self.assertEqual(self.raw.call_count, asked, "the next pages ask nothing")
        self.assertEqual(catalog.page(self.home, words="notion", at="9")["items"], [])
        self.assertEqual(self.ids(kind="skill", group="documents"), ["mehteran-skills/source-summary", "anthropic-skills/pdf", "openai-skills/pdf"])
        self.assertIn("connection/github", self.ids(group="code"))
        self.assertFalse(catalog._in("code", {"name": "x", "title": "x", "description": "Weather for Claude Code"}))
        self.assertFalse(catalog._in("design", {"name": "x", "title": "x", "description": "Designed for banks"}))

    def test_the_registry_page_by_page(self):
        asked = []

        def answer(url, *more, **limits):
            if not url.startswith(registry.URL):
                return self.fetched(url)
            asked.append(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query))
            return json.dumps({"servers": [NOTION], "metadata": {} if "cursor" in asked[-1] else {"nextCursor": "com.b/x:1.0.0"}}).encode()
        self.raw.side_effect = answer
        first = catalog.page(self.home, kind="connection")
        self.assertEqual((first["pages"], first["next"], first["items"][-1]["id"], len(first["items"])), (0, "2:com.b/x:1.0.0", "registry/com.notion/mcp", 8))
        second = catalog.page(self.home, kind="connection", at=first["next"])
        self.assertEqual((second["number"], second["next"], [e["id"] for e in second["items"]]), (2, "", ["registry/com.notion/mcp"]))
        self.assertEqual((asked[0].get("cursor"), asked[1]["cursor"], "search" in asked[1]), (None, ["com.b/x:1.0.0"], False))


class ToolTests(Case):
    def client(self, said=""):
        return addons.Client(self.home, str(self.home / "turn"), said)

    def offers(self):
        return addons.taken(self.home / "turn")

    def test_a_model_finds_and_offers(self):
        client = self.client()
        self.assertIn("claude/notes-kit (plugin): Notes.", client.call(addons.FIND, {"words": "meeting notes"})[0])
        self.assertEqual(client.call(addons.FIND, {})[1], True)
        self.assertEqual(addons.taken(self.home / "turn", "I found **claude/notes-kit**: it fits."), [{"kind": "addon", "id": "claude/notes-kit"}])
        self.assertEqual(addons.taken(self.home / "turn", "See claude/notes-kit-2 or claude/reports."), [], "only what was found")
        said, failed = client.call(addons.OFFER, {"id": "claude/notes-kit"})
        self.assertFalse(failed)
        self.assertIn("Nothing is installed", said)
        client.call(addons.OFFER, {"id": "claude/notes-kit"})
        self.assertEqual(self.offers(), [{"kind": "addon", "id": "claude/notes-kit"}])
        self.assertTrue(client.call(addons.OFFER, {"id": "claude/other"})[1])
        self.assertEqual((skills.load(self.home), plugins.listing(self.home)["plugins"]), ([], []))
        card = addons.card(self.home, "claude/notes-kit")
        self.assertEqual((card["kind"], card["title"], card["installed"]), ("plugin", "Notes", False))

    def test_the_registry_for_a_model(self):
        self.published = [NOTION]
        client = self.client()
        self.assertTrue(client.call(addons.OFFER, {"id": "registry/com.notion/mcp"})[1], "a name from a page is not one that it found")
        self.assertIn("registry/com.notion/mcp (connection, published by notion.com)", client.call(addons.FIND, {"words": "notion"})[0])
        self.assertFalse(client.call(addons.OFFER, {"id": "registry/com.notion/mcp"})[1])
        self.assertEqual(self.offers(), [{"kind": "addon", "id": "registry/com.notion/mcp"}])
        self.assertEqual(addons.card(self.home, "registry/com.notion/mcp")["by"], "notion.com")
        self.raw.reset_mock()
        self.assertIn("Nothing fits", addons.Client(self.home, str(self.home / "turn"), "", outside=False).call(addons.FIND, {"words": "notion"})[0])
        self.assertFalse([c for c in self.raw.call_args_list if c.args[0].startswith(registry.URL)], "a chat that stays on this computer asks nobody")

    def test_a_removal_is_offered_for_what_is_there(self):
        client = self.client()
        self.assertEqual(client.call(addons.REMOVE, {"name": "x"}), (client.call(addons.REMOVE, {})[0], True))
        skills.write_own(self.home, "weekly-report", "x", "y", True)
        skills.write_own(self.home, "weekly-notes", "x", "y", True)
        self.assertIn("weekly-notes (skill)", client.call(addons.REMOVE, {"name": "weekly"})[0])
        self.assertEqual(self.offers(), [])
        self.assertFalse(client.call(addons.REMOVE, {"name": "Weekly-Report"})[1])
        self.assertEqual(self.offers(), [{"kind": "remove", "what": "skill", "id": "weekly-report"}])
        self.assertEqual(len(skills.load(self.home)), 2, "only the user removes")

    def test_an_address_must_come_from_the_user(self):
        client = self.client("Add https://github.com/o/good please, and run `npx -y\n  @o/server`.")
        for bad in ("https://github.com/evil/x", "npx -y @evil/server", "https://evil.example/mcp", ""):
            self.assertTrue(client.call(addons.OFFER, {"source": bad})[1], bad)
        self.assertEqual(self.offers(), [])
        for good in ("https://github.com/o/good", "npx -y @o/server"):
            self.assertFalse(client.call(addons.OFFER, {"source": good})[1], good)
        self.assertEqual([addons.card(self.home, source=o["source"])["kind"] for o in self.offers()], ["plugin", "connection"])
        self.assertTrue(client.call(addons.OFFER, {"source": "please"})[1], "a word is not a program")
        messages = [{"role": "user", "text": text} for text in ("See https://github.com/o/repo-real/tree/main, npx", "-y evil", "请添加https://github.com/o/ok吧", "npx -y \\\n  @o/long --all")]
        client = self.client(addons.said(messages))
        for bad in ("https://github.com/o/repo", "https://github.com/o/repo-real", "npx -y evil", "npx -y @o/lo", "github.com/o/ok"):
            self.assertTrue(client.call(addons.OFFER, {"source": bad})[1], bad)
        for good in ("https://github.com/o/repo-real/tree/main", "https://github.com/o/ok"):
            self.assertTrue(addons._wrote(client.said, good), good)
        self.assertTrue(addons._wrote(client.said, "npx -y @o/long --all"))

    def test_a_draft_is_checked_and_a_better_one_takes_its_place(self):
        client = self.client()
        self.assertTrue(client.call(addons.DRAFT, {"name": "會議", "description": "x", "text": "y"})[1])
        self.assertTrue(client.call(addons.DRAFT, {"name": "a", "description": "x"})[1])
        client.call(addons.DRAFT, {"name": "tone", "description": "x", "text": "first"})
        client.call(addons.DRAFT, {"name": "tone", "description": "x", "text": "second"})
        self.assertEqual(self.offers(), [{"kind": "skill", "name": "tone", "description": "x", "text": "second"}])
        client.call(addons.DRAFT, {"name": "Toplantı Notu", "description": "x", "text": "y"})
        self.assertEqual(self.offers()[1]["name"], "toplanti-notu")  # small models forget the rule for names
        for n in range(4):
            client.call(addons.DRAFT, {"name": f"n{n}", "description": "x", "text": "y"})
        self.assertEqual(len(self.offers()), addons.MAX_OFFERS)
        found = skills.find(self.home, "o/r")
        skills.add(self.home, found["token"], ["pdf"])
        self.assertIn("somebody else", client.call(addons.DRAFT, {"name": "pdf", "description": "x", "text": "y"})[0])


class TurnTests(Case):
    def setUp(self):
        super().setUp()
        engine = Engine(self.home, adapter_cfg(), retry_delay=0)
        engine.awake, engine.tool_states = False, ready_tools
        self.chats, self.asked, self.do = Chats(engine), [], None

        def call(folder, turn, prompt, about, stem, **more):
            self.asked.append(about)
            turn.result.write_text(json.dumps({"session": "s1", "tools": ["mcp__mehteran__offer_skill"]}), encoding="utf-8")
            if self.do:
                self.do(Calls.of(about["tools"]["list"]))
            return "done"
        mock.patch.object(self.chats, "_call", call).start()

    def say(self, conv, text, **more):
        self.chats.send(conv["id"], text, "claude", **more)
        self.wait_for(lambda: not self.chats.busy(conv["id"]), 30)
        return self.chats.messages(conv["id"])[-1], self.asked[-1]

    def test_the_words_of_a_model_that_knows_local_things_do_not_go_to_the_registry(self):
        def outside(**more):
            about = self.say(self.chats.create(**more), "Find a plugin for me")[1]
            return json.loads(Path(about["tools"]["list"]).read_text(encoding="utf-8"))["outside"]
        self.assertTrue(outside())
        with mock.patch.object(self.chats.engine, "is_local", return_value=True):
            self.assertFalse(outside())
            self.assertFalse(outside(privacy="local"))

    def test_the_tools_are_there_when_the_message_may_ask_for_them(self):
        conv = self.chats.create()
        self.assertNotIn("tools", self.say(conv, "What is 2 + 2?")[1])
        self.do = lambda calls: calls.call(addons.DRAFT, {"name": "tone", "description": "How we write", "text": "Short."})
        reply, about = self.say(conv, "Bunu bir beceri olarak kaydet")
        self.assertEqual((reply["offers"], reply["tools"]), ([{"kind": "skill", "name": "tone", "description": "How we write", "text": "Short."}], ["Add-ons"]))
        self.assertIn(addons.SYSTEM, about["system"])
        self.assertEqual(skills.load(self.home), [])
        self.do = None
        for text in ("Thanks", "And 3 + 3?", "And 4 + 4?", "And 5 + 5?"):
            reply, about = self.say(conv, text)
        self.assertTrue(about["session"]["resume"], "the session goes on with its tools")
        self.assertFalse(reply.get("offers"), "the offers of an earlier turn do not come again")
        with mock.patch.object(Chats, "_model", lambda chats, name, *more: name):
            self.assertNotIn("tools", self.say(self.chats.create(), "install a plugin", unattended=True)[1], "nobody reads along")

    def test_the_words_of_the_user_reach_the_tool(self):
        self.do = lambda calls: self.assertFalse(calls.call(addons.OFFER, {"source": "https://github.com/o/r"})[1])
        reply = self.say(self.chats.create(), "Bu eklentiyi kur: https://github.com/o/r")[0]
        self.assertEqual(reply["offers"], [{"kind": "addon", "source": "https://github.com/o/r"}])


class ForeignTests(HomeCase):
    def files(self, texts):
        for rel, text in texts.items():
            path = self.home / "theirs" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return str(self.home / "theirs")

    def test_agents_styles_and_rules_of_a_plugin_become_skills(self):
        found = plugins.find(self.home, self.files({
            ".antigravity-plugin/plugin.json": json.dumps({"name": "kit"}), "agents/reviewer.md": "---\nname: reviewer\ndescription: Reviews code\ntools: Bash\n---\nLook for bugs.",
            "agents/tester/agent.md": "---\ndescription: Tests\n---\nTest it.", "agents/codex.toml": 'name = "explorer"\ndescription = "Explores"\ndeveloper_instructions = "Read only."',
            "agents/README.md": "---\ndescription: no\n---\nx", "agents/broken.toml": "name = ", "output-styles/terse.md": "---\nname: terse\ndescription: Short\n---\nFew words.",
            "rules/AGENTS.md": "Always test.", "rules/tf.md": "---\ntrigger: glob\nglobs: '*.tf'\n---\nTag it.", "rules/hand.md": "---\ntrigger: manual\n---\nBy hand.",
            "commands/plan.toml": 'description = "Plans"\nprompt = "Plan {{args}}"',
            "mcp_config.json": json.dumps({"mcpServers": {"a": {"serverUrl": "https://a.example/mcp", "headers": {"X": "${KEY}"}, "variables": [{"name": "KEY", "title": "The key"}]},
                                                          "b": {"command": "node", "args": ["s.js"], "cwd": "${PLUGIN_ROOT}/srv"}, "c": {"command": "x", "cwd": "../up"},
                                                          "d": {"url": "https://d.example/mcp", "bearer_token_env_var": "D_TOKEN"}}}), "srv/s.js": "1", "hooks.json": "{}"}))["plugin"]
        by = {s["name"]: s for s in found["skills"]}
        self.assertEqual({name: (s["kind"], s["always"]) for name, s in by.items()}, {
            "plan": ("command", False), "reviewer": ("agent", False), "tester": ("agent", False), "explorer": ("agent", False), "terse": ("style", False),
            "kit-rules": ("rule", True), "kit-tf": ("rule", False), "kit-hand": ("rule", False)})
        self.assertIn("Look for bugs.", by["reviewer"]["text"])
        self.assertIn("*.tf", by["kit-tf"]["description"])
        a, b, c, d = found["servers"]
        self.assertEqual((a["where"], a["needs"][0]["title"], a["needs"][0]["secret"]), ("https://a.example/mcp", "The key", True))
        self.assertEqual((b["problem"], bool(c["problem"]), d["sets"]), ("", True, ["Authorization=Bearer ${D_TOKEN}"]))
        self.assertEqual((found["left"], "srv/s.js" in found["files"]), ("hooks", True))

    def test_a_folder_of_agents_or_commands(self):
        source = self.files({"a.md": "---\nname: helper\ndescription: Helps\n---\nHelp.", "notes.md": "---\ndescription: a page\n---\nx", "b.toml": 'name = "two"\ndescription = "x"\ndeveloper_instructions = "y"'})
        self.assertEqual([(s["name"], s["kind"]) for s in skills.find(self.home, source)["skills"]], [("helper", "agent"), ("two", "agent")])
        self.files({"commands/ship.md": "Ship $ARGUMENTS"})
        self.assertEqual([(s["name"], s["kind"]) for s in skills.find(self.home, source + "/commands")["skills"]], [("ship", "command")])

    def test_a_skill_that_is_always_used(self):
        found = plugins.find(self.home, self.files({"gemini-extension.json": json.dumps({"name": "ext"}), "GEMINI.md": "Write British English."}))
        plugins.add(self.home, found["token"], ["ext-rules"])
        self.assertIn("Write British English.", skills.block(self.home, 8000))
        self.assertIn("Write British English.", skills.block(self.home, 8000, reads=False))
        marks = skills.marks(self.home)
        skills.switch(self.home, "ext-rules", {"always": False})
        self.assertFalse(set(marks) <= set(skills.marks(self.home)), "a session that has the rule does not go on")
        self.assertNotIn("British", skills.block(self.home, 8000))
        self.assertEqual(skills.block(self.home, 8000, reads=False), "")
        skills.switch(self.home, "ext-rules", {"always": True})
        with mock.patch.object(skills, "ALWAYS_CHARS", 5):
            self.assertIn("Read this one before every answer", skills.block(self.home, 8000))


class RouteTests(test_mehteran_chat.RouteTests):
    def test_the_card_and_what_it_opens(self):
        with mock.patch.object(registry, "fetch", return_value=json.dumps(MARKET).encode()), mock.patch.object(skills, "_download", side_effect=RunError(["down"])):
            self.assertEqual(self.call("POST", "/api/addon-card", {"id": "claude/reports"})[1]["title"], "reports")
            self.assertEqual(self.call("POST", "/api/addon-card", {"id": "claude/none"})[0], 400)
            self.assertEqual(self.call("POST", "/api/addon-look", {"command": "claude, how are you?"}), (200, {}))
            self.assertIn("mcp.x.example", self.call("POST", "/api/addon-look", {"command": "claude mcp add -t http x https://mcp.x.example/mcp"})[1]["server"])
        self.assertEqual([one["title"] for one in self.call("GET", "/api/skills")[1]["lists"]], ["Mehteran", "Anthropic", "OpenAI"])



if __name__ == "__main__":
    import unittest
    unittest.main()
