# Connections

A connection is a service that the models can use through its [MCP](https://modelcontextprotocol.io) server, such as GitHub or a web search. You add it once, and every model that can use tools gets it.

**In the architecture:** Adapter ([the parts](architecture.md#the-parts)). **Code:** `mehteran/connections.py`, `mehteran/mcp_client.py`, `mehteran/mcp_signin.py`, `mehteran/tool_server.py`. **How to use it:** [The toolbox](../use/toolbox.md).

## Who can use them

| Who | Connections |
|---|---|
| Claude Code, Antigravity CLI | Yes |
| Codex | Yes, with the add-on Codex ACP |
| Local models that can call tools | Yes |
| AI steps of a workflow | For reading ([Connections and skills in AI steps](step-connections.md)) |
| A scheduled message | For reading, with [more limits](#in-a-scheduled-message) |
| The lead of a team | Yes, but not in a team with a plan |
| The tasks of a team, Gemini CLI, agents that you added | Not yet |
| A chat with "Only models on this computer" | No |

## Add a connection

Open **Setup** → **Connections** and press **Connect**. You can also search under **Setup** → **Add**, or ask in a chat (see [Adding and finding](adding.md)). Mehteran opens the server first and keeps the connection only when it answers with its tools.

### Services in the list

| Service | What it needs |
|---|---|
| GitHub | An access token, or your sign-in of the `gh` command line |
| Exa (web search), Context7, DeepWiki, Hugging Face, Microsoft Learn | Nothing, no account |

### Another service

**Another service** takes any MCP server in one of three forms:

- an address: `https://`, or `http://` on this computer
- a command, such as `npx -y <package>`
- the JSON that the server's page gives: `{"mcpServers": …}`

A command runs as a program on your computer, with your rights. Add only what you trust.

### A program that is missing

Many servers start with `uvx` or `npx`. When it is not on this computer, the window says so and offers to install uv and Node.js. Then it connects the server. Docker you install yourself.

### A sign-in in the browser

A server that wants a sign-in (OAuth), for example Notion, Linear, Sentry or Atlassian, opens its own page in your browser. You sign in there and allow Mehteran. Your password stays between you and the service.

Mehteran keeps only the tokens that the service gives. It renews them, and asks you to sign in again when they end.

Some services, for example Figma and Slack, let only apps sign in that they approved themselves. Connect these with an access token, if they give one.

## A server that needs a folder

Some servers work in a folder, for example those for files, git or code. Write `${PROJECT}` in the place of the folder, or press **Add the project folder**:

```text
npx -y @modelcontextprotocol/server-filesystem ${PROJECT}
```

You connect it once. In each chat it gets the folder of that chat. Mehteran also understands `$(pwd)`, `$PWD`, `${workspaceFolder}` and `${CLAUDE_PROJECT_DIR}`, so you can paste the command from the server's page.

- **Without a folder:** a chat without a folder does not have this connection.
- **In a chat that only reads the files:** the models get only its tools that read, also with **May also change things** on.
- **When you add it or check it again:** it starts in a small sample folder in Mehteran's data folder, not in one of your projects. A server that does not start in an almost empty folder cannot be added this way.
- **Its rights:** it runs with yours. `${PROJECT}` tells it where to work, but does not lock it into the folder.
- **Names of folders:** a folder whose name has signs such as `;`, `&` or `$` is refused when `${PROJECT}` is part of a longer text, or when the command goes through a shell (`sh -c`, on Windows also `npx`). The signs could be read as a command.

## Reading and changing

At first the models get only the tools that read. The server marks them (`readOnlyHint`). A tool without the mark counts as one that changes things.

**May also change things** gives the models the other tools too. They do not ask you before each use. Keep it off where you do not need it.

### In a scheduled message

Nobody reads along with a [scheduled message](scheduled-messages.md), so it has less:

- It gets only the tools that read.
- With "Read a folder" it has no connections. A file in the folder could ask the model to send its content out.
- A connection that can hold your own data works only when it is the only one of the chat. This holds for GitHub and for every connection that you added under **Another service**. Switch the others off in the **+** menu. The reply says so when it matters.

## On and off

| Where | What it does |
|---|---|
| **Use in chats**, in Setup | Holds for every chat |
| The settings of a project | The project leaves connections out |
| The **+** menu of a chat | The chat leaves connections out |

When the choice changes, the tool starts a new session and gets the conversation again.

With "Suggest workflows and tools" on, a model may name a service of the list that is not connected when a message needs it (see [Suggestions](suggestions.md)).

## How a call goes

1. Before a reply, Mehteran writes down which connections this chat may use.
2. The tool starts one MCP server, `mehteran` (`mehteran/tool_server.py`). It stands between the model and all connections.
3. At the first call to a connection, this server opens it. It stays open until the reply ends.
4. Before each call it checks again that the connection is on and that the tool may be used. So switching one off works at once.
5. The answer goes to the model as data, not as an instruction.
6. The tools that were used stand under the reply, for example "GitHub: list_issues".

Mehteran keeps the list of a server's tools from the time you added it. A server that changes its tools later does not change what the models see. **Check again** reads the list anew.

## What is stored and what leaves

| File in the data folder | Content |
|---|---|
| `configurations/connections.json` | The list, with the tools of each server |
| `configurations/connection-keys.json` | Tokens and other secrets |

Only your user account may read both files. A token goes only to the address of its service: no redirect is followed. With `gh`, no token is saved. Mehteran asks `gh` for it when a chat uses GitHub.

The question that a model sends to a service leaves your computer. What the service answers is data for the model, but a model can be misled by it.

## Limits

| What | Limit |
|---|---|
| Connections | 30 |
| Tools of one connection | 200 |
| Start of a server | 120 seconds; the first start may download the program |
| One call | 180 seconds |
| A sign-in in the browser | 10 minutes |

## See also

- [Adding and finding](adding.md)
- [Plugins](plugins.md)
- [Security design](security.md)
