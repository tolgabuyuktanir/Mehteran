# The toolbox: connections, skills, plugins and hooks

You add a tool to Mehteran once, and every model that can use it does: Claude Code, Codex, Antigravity CLI and the local models that can call tools. You do not set up the same thing again for each one. Everything is in the **Setup** tab.

| What | What it is | Example |
|---|---|---|
| **Connection** | A service that the models can ask, through its MCP server | GitHub, web search |
| **Skill** | Instructions for a kind of work | How your weekly report looks |
| **Plugin** | Skills and connections that belong together | The skills of a service with its server |
| **Hook** | A command that runs by itself | The tests, after a model changed files |

## Find and add

1. Open **Setup** → **Add**. It is one list of connections (MCP servers), plugins, skills and local tools.
2. Choose a kind, or a group such as **Databases**, or search. Your search words also go to the public registry of MCP servers.
3. Open an entry, read what it brings, and add it.

You can also do this in a chat:

- **Ask for it**: “Find me a plugin for Notion” or “Save this as a skill”. The model puts a card under its reply. You look inside and confirm.
- **Paste an install command** into the message field, such as `/plugin install …`, `claude mcp add …` or `npx skills add …`.

Nothing is installed before you confirm.

### What comes with Mehteran

These are first in the list under the name **Mehteran**. They are already on your computer, so nothing is downloaded. You choose what you add.

| Kind | What you get |
|---|---|
| **Skills** | Review a change, fix a bug with a test first, explain something simply, summarize sources with the place of each statement |
| **Plugin “Git workflow”** | Three skills: commit messages, pull request descriptions, release notes |
| **Plugin “Project memory”** | Three skills: the status file, a file for each decision, a handoff note for the next session |
| **Ready hooks** | Ten commands: format code (Prettier, Ruff, gofmt, rustfmt), check it (Ruff, TypeScript), run the tests (npm, pytest), and give the model the state or the latest commits of Git |

A ready hook needs a tool such as Node.js, uv or Git. Its card says which one.

## Connections

Connect GitHub, web search, library documentation or any other MCP server in **Setup** → **Connections**.

- **Reading first.** At first the models only read. **May also change things** lets them change things in the service without asking you each time.
- **A server that needs a folder.** Write `${PROJECT}` in its command. It then gets the folder of the chat's project.
- **Not everywhere.** A project or a chat can leave a connection out. A chat with **Only models on this computer** uses none.
- **What leaves your computer.** The question that a model sends to the service goes to that service.

More in [Connections](../reference/connections.md).

## Skills

Write a skill yourself in **Setup** → **Skills**, or add some from a public repository on GitHub or from a folder. You read them before they are kept.

- **Who uses it.** A model that can use tools reads the skill that fits. The **+** menu of the chat gives a skill to any model.
- **No extra rights.** A skill is only text for the model. Mehteran never runs the scripts of a skill.

More in [Skills](../reference/skills.md).

## Plugins

Install a plugin in **Setup** → **Plugins**. Search the public directories of plugins for Claude Code and Codex, or give a repository on GitHub or a folder. Plugins of Antigravity work too.

- **Look first.** You see what a plugin has before it is installed.
- **Install only what you trust.** A plugin that runs a program on this computer can do everything that you can do.

More in [Plugins](../reference/plugins.md).

## Hooks

A hook is a command that runs by itself, the same for every model. You find the hooks in **Setup** → **Hooks**.

| When it runs | What it is good for |
|---|---|
| Before each message | Give the model the state of Git |
| After the model changed files | Format the code, run the tests |
| After each reply | A last check |

- **When a check fails**, the model can correct its work, at most three times in one reply.
- **Off until you allow it.** You first see the whole command. This also holds for a hook that a plugin brings. After a change, Mehteran asks you again.
- **Your rights.** A hook can do everything that you can do on this computer.

More in [Hooks](../reference/hooks.md).

## See also

- [Adding and finding](../reference/adding.md)
- [Chat](chat.md)
- [Local models and tools](local-models.md)
