# The toolbox: connections, skills, plugins and hooks

Add a tool once, and every model uses it: Claude Code, Codex, Antigravity CLI and the local models that can call tools. You do not set up the same thing again for each one. Everything is in the **Setup** tab.

- **Connections**: connect GitHub, web search, library documentation or any other MCP server once, in **Setup** → **Connections**. At first the models only read; **May also change things** lets them change things without asking you each time. A server that needs a folder gets the one of the chat's project when you write `${PROJECT}` in its command. A project and a chat can leave a connection out.
- **Skills**: instructions for a kind of work, for example how your weekly report looks. Write one, or add some from a public repository on GitHub or a folder, in **Setup** → **Skills**; you read them before they are kept. The models that can use tools read the one that fits; the **+** menu gives one to any model. Mehteran never runs the scripts of a skill.
- **Plugins**: skills and connections that belong together, installed once for every model in **Setup** → **Plugins**. Search the public directories of plugins for Claude Code and Codex, or give a repository on GitHub or a folder; plugins of Antigravity work too. You see what a plugin has before it is installed; one that runs a program on this computer can do what you can do, so install only what you trust.
- **Hooks**: commands that run by themselves, the same for every model: before each message, after the model changed files (a formatter, the tests) or after each reply. When a check fails, the model can correct its work, at most three times in one reply. Each hook in **Setup** → **Hooks** stays off until you have seen its whole command and allowed it, also one that a plugin brings. It can do what you can do on this computer. A change asks you again.

## Find and add

**Setup** → **Add** is one list of connections (MCP servers), plugins, skills and local tools. Choose a kind or a group such as “Databases”, search, and go through the pages. Connections also come from the public registry of MCP servers.

### What comes with Mehteran

These are first in the list under the name **Mehteran**. They are already on your computer, so nothing is downloaded. You choose what you add.

| Kind | What you get |
|---|---|
| **Skills** | Review a change, fix a bug with a test first, explain something simply, summarize sources with the place of each statement |
| **Plugin “Git workflow”** | Three skills: commit messages, pull request descriptions, release notes |
| **Plugin “Project memory”** | Three skills: the status file, a file for each decision, a handoff note for the next session |
| **Ready hooks** | Ten commands: format code (Prettier, Ruff, gofmt, rustfmt), check it (Ruff, TypeScript), run the tests (npm, pytest), and give the model the state or the latest commits of Git |

A ready hook is a command for a tool such as Node.js, uv or Git; its card says which one. It stays off until you have seen the command and allowed it.

You can also ask in a chat: “Find me a plugin for Notion” or “Save this as a skill”. The model puts a card under its reply; you look inside and confirm. An install command such as `/plugin install …`, `claude mcp add …` or `npx skills add …` works in the message field too. Nothing is installed before you confirm.

The details are in the reference: [Connections](../reference/connections.md) · [Skills](../reference/skills.md) · [Plugins](../reference/plugins.md) · [Hooks](../reference/hooks.md) · [Adding and searching](../reference/adding.md).
