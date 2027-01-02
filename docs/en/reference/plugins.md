# Plugins

A plugin is a folder with skills and connections that belong together, for example the skills of a service and its MCP server. You install it once, and every model can use it.

**In the architecture:** one of the ways in, and the Adapter ([the parts](architecture.md#the-parts)). **Code:** `mehteran/plugins.py`, `mehteran/foreign.py`. **How to use it:** [The toolbox](../use/toolbox.md).

Mehteran reads the plugins of Claude Code, Codex and Antigravity, and the extensions of Gemini CLI.

## Find a plugin

Open **Setup** → **Plugins**.

| Card | What it opens |
|---|---|
| **Plugins from Mehteran** | The plugins that come with Mehteran. Nothing is downloaded |
| **Plugin directory** | The public list of plugins for Claude Code, kept by Anthropic, with a search |
| **Plugin directory for Codex** | The public list of OpenAI |
| **GitHub** | A public repository with a plugin or a list of plugins |
| **A folder** | A plugin on this computer |

Antigravity has no public list that can be read. Give the address of the plugin.

## From the first look to the first use

1. **You read it.** Before anything is kept, Mehteran shows its skills with all their files, the address or the command of each server, its hooks, and the files that its own program uses.
2. **You choose** which skills and servers you want.
3. **Mehteran installs it.** The skills are copied.
4. **Each server is connected.** When it needs a value, such as a token, the page asks for it. The value is kept like the token of a connection.
5. **You allow its hooks**, each one by itself, under **Setup** → **Hooks**.

When a server does not answer, the plugin stays installed. Its card gives the reason and has **Connect**.

## What becomes of its parts

A plugin has no part of its own in a chat. Its parts become what you know already, and the same rules hold for them:

| In the plugin | In Mehteran |
|---|---|
| Skills, commands, agents, output styles, rules | [Skills](skills.md) |
| MCP servers | [Connections](connections.md): a tool that changes something needs your permission |
| Hooks | [Hooks](hooks.md): off until you allow each one |
| Language servers, apps, themes and other parts | Left out, because they work only in their own tool. The page names them |

A skill of a plugin never takes the place of one that you have. It gets the plugin's name in front.

## What a plugin may do

Some servers run a program on this computer. It can do what you can do, also with your files. Install only what you trust.

When `npx` or `uvx` is missing, Mehteran offers to install Node.js and uv. It does not install others, such as Bun or Docker.

## Remove and install again

**Remove** also removes its skills, its connections, its hooks and the values you gave.

**Install again** brings the new version. A server stays connected when the plugin comes from the same place and its program did not change. Otherwise you connect it again. Its hooks ask again when the files of the plugin changed.

## What is stored

| Place in the data folder | Content |
|---|---|
| `configurations/plugins.json` | The list of the plugins and their parts, without your values |
| `plugins/<id>/files` | The files of the plugin, only when a server or a hook needs them |
| `plugins/<id>/data` | The folder where its own programs keep their data |

## Limits

| What | Limit |
|---|---|
| Plugins | 50 |
| Files, when a program of the plugin needs them | 2,000 files, 50 MB |
| Servers of one plugin | 20 |
| Hooks of one plugin | 20 |

A plugin that its list takes from npm cannot be read.

## See also

- [Adding and finding](adding.md)
- [Connections](connections.md)
- [Skills](skills.md)
- [Hooks](hooks.md)
