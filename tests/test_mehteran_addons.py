"""Skills, plugins and connections from the chat (addons.py), and the other kinds of texts that become skills (foreign.py)."""

import json
from unittest import mock

from mehteran import addons, connections, plugins, skills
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
        self.raw = mock.patch.object(addons, "_raw", side_effect=lambda url: json.dumps(MARKET if "anthropics" in url else {"plugins": []}).encode()).start()
        self.download = mock.patch.object(skills, "_download", side_effect=lambda *a: archive({
            "r/skills/weekly-report/SKILL.md": REPORT, "r/skills/.curated/pdf/SKILL.md": REPORT.replace("weekly-report", "pdf"), "r/template/x/SKILL.md": REPORT})).start()
        self.addCleanup(mock.patch.stopall)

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
        with mock.patch.object(addons, "_raw", return_value=json.dumps(MARKET).encode()), mock.patch.object(skills, "_download", side_effect=RunError(["down"])):
            self.assertEqual(self.call("POST", "/api/addon-card", {"id": "claude/reports"})[1]["title"], "reports")
            self.assertEqual(self.call("POST", "/api/addon-card", {"id": "claude/none"})[0], 400)
            self.assertEqual(self.call("POST", "/api/addon-look", {"command": "claude, how are you?"}), (200, {}))
            self.assertIn("mcp.x.example", self.call("POST", "/api/addon-look", {"command": "claude mcp add -t http x https://mcp.x.example/mcp"})[1]["server"])
        self.assertEqual([one["title"] for one in self.call("GET", "/api/skills")[1]["lists"]], ["Anthropic", "OpenAI"])



if __name__ == "__main__":
    import unittest
    unittest.main()
