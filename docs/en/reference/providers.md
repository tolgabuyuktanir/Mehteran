# AI tools (providers)

Mehteran calls each AI tool through an **adapter**. The adapter knows how the tool is started, how its answer is read and what it can do. This page describes the adapter of each tool, the sockets for agents and servers that you add, and what `auto` takes from each tool.

**In the architecture:** Adapter ([the parts](architecture.md#the-parts)). **Code:** `mehteran/providers/`, `mehteran/sockets.py`, `mehteran/agents.py`. **How to use it:** [Connect an AI](../start/connect-ai.md).

## What an adapter is

The resolver and the policy have already decided when an adapter is used: they say which model may do the work. The adapter translates the call for one tool. The worker then starts the tool, or asks its server. The tool itself stays the official program, without changes.

Each tool has one module in `mehteran/providers/`. It declares:

| What | Example |
|---|---|
| The command and the safe flags that Mehteran adds | `codex exec --sandbox read-only …` |
| How the prompt goes in, with a neutral system prompt where the tool takes one | on stdin |
| How the answer and a usage limit are read | the last `result` event of Claude Code |
| Where the text goes | Anthropic |
| The kind of billing, and the environment variables that would bill an API account | subscription; `ANTHROPIC_API_KEY` |
| What it can do in a chat | read a folder, edit it, run commands, use connections |
| The context size and the calls at once | 200,000 tokens; 2 calls |

What is special about a tool stands only in its adapter. The shared modules, such as the policy, name no product.

## The tools at a glance

A chat or a step names a tool by its name, with a model and a thinking level when you want: `claude/opus@high`.

| Tool | Name | Text goes to | Billing shown | Calls at once |
|---|---|---|---|---|
| Claude Code | `claude` | Anthropic | subscription | 2 |
| Codex CLI | `codex` (the old name `chatgpt` still works) | OpenAI | subscription | 2 |
| Antigravity CLI | `antigravity` | Google | free account | 1 |
| Gemini CLI | `gemini` | Google | API key (billed) | 2 |
| Ollama | `ollama` | this computer | local | 1 |
| Local server | `openai-local` | this computer | local | 1 |
| Your own agent | the id of its card | not known | not known | 2 |

A call of a workflow step runs in an empty temporary folder and asks for no tools. Two kinds of steps are different: a step with connections gets those tools, and a browser agent step gets the browser.

## Claude Code

| | |
|---|---|
| **How it is started** | `claude -p`, with the prompt on stdin and JSON events as output. Never with `--bare`, which would need an API key |
| **Sign-in and billing** | Your Claude subscription. Setup shows "API key (billed)" when `claude auth status` names an `apiKeySource` that Mehteran passes on |
| **Modes** | All ([Conversations](chat.md#the-modes)). In "Auto" its own safety check reviews the commands |
| **What it can do** | Commands, connections and browser agent steps. It is the only tool for browser agent steps, and the only one that takes your messages while it writes. Thinking levels: `low`, `medium`, `high`, `xhigh`, `max` |
| **Limits** | 2 calls at once; a context of 200,000 tokens is assumed. It reports its usage limits itself |

The flags of a workflow step, checked against `claude --help` (2.1.316):

```text
-p --safe-mode --tools "" --no-session-persistence --strict-mcp-config
--output-format stream-json --verbose --system-prompt …
```

In a folder, Claude Code keeps its own command line and does not use ACP. Hooks of Mehteran check its file changes and its commands (see [Security design](security.md)).

## Codex CLI

| | |
|---|---|
| **How it is started** | `codex exec` for a step and for "Chat only". Over [ACP](#a-chat-in-a-folder-the-agent-client-protocol-acp) in a folder and with connections |
| **Sign-in and billing** | Your ChatGPT plan. Setup shows "API key (billed)" when `codex login status` says so |
| **Modes** | "Chat only". After "Codex in your folders" is installed, all except "Manual": it cannot wait before each file change |
| **What it can do** | With that part also commands and connections. Commands run in Codex's own sandbox. Thinking levels: `low`, `medium`, `high`, `xhigh` |
| **Limits** | 2 calls at once; a context of 200,000 tokens is assumed. In a project that allows no commands it can only read |

The flags of a workflow step:

```text
exec --sandbox read-only --ephemeral --ignore-user-config
--skip-git-repo-check --color never -o <file>
```

These flags come from the Codex CLI reference. `codex exec` was not tried in a real call here. A chat in a folder was, with Codex CLI 0.167.0.

## Antigravity CLI

| | |
|---|---|
| **How it is started** | `agy`, with JSON events in and out. Over [ACP](#a-chat-in-a-folder-the-agent-client-protocol-acp) in a folder and with connections |
| **Sign-in and billing** | A personal Google account, free with limits |
| **Modes** | All |
| **What it can do** | Commands and connections. Thinking levels: `low`, `medium`, `high` |
| **Limits** | 1 call at once; a context of 1,000,000 tokens is assumed. It reports no remaining usage to Mehteran |

The flags of a workflow step:

```text
--input-format stream-json --output-format stream-json --disable-slash-commands
```

- **Flags that a step does not get.** `--sandbox` and `--mode plan` exist. Whether they leave a plain answer unchanged can only be checked with a real model call, and plan mode may answer with a plan.
- **"Chat only" gets both flags**, because the tool has no switch for "no tools". With connections the chat goes over ACP.
- **Stored conversations.** The tool stores each conversation. Mehteran deletes that of a workflow call after the call.

## Gemini CLI

| | |
|---|---|
| **How it is started** | `gemini -p … -o json --skip-trust` |
| **Sign-in and billing** | Always shown as "API key (billed)": personal Google accounts lost the free sign-in of this tool. The free way to Google is Antigravity CLI |
| **Modes** | "Chat only" |
| **What it can do** | Answers to text. No folder, no commands, no connections, no thinking levels |
| **Limits** | 2 calls at once; a context of 1,000,000 tokens is assumed. `auto` never chooses it. The answer appears only at the end |

## Ollama

| | |
|---|---|
| **How it is started** | Ollama's HTTP API on `127.0.0.1`. Mehteran starts the server when it is needed |
| **Sign-in and billing** | None; free |
| **Modes** | "Chat only". A model that can call tools also has "Read a folder", "Plan" and "Accept edits" |
| **What it can do** | Files of the folder and connections: [Mehteran runs the tools](local-models-with-tools.md). No commands |
| **Limits** | 1 call at once. The context is sized for each call (see [Ollama](local-tools.md#ollama)) |

A model with a name such as `…:cloud` or `…-cloud` runs on Ollama Cloud. It does not count as local: `auto:local` and "Only models on this computer" refuse it.

## Local server

This adapter is for any server on this computer with an OpenAI-compatible API, such as LM Studio, llama.cpp's `llama-server` or vLLM.

| | |
|---|---|
| **How it is started** | You start the server. Mehteran sends `POST <url>/chat/completions` with `stream: true` |
| **Sign-in and billing** | None; free |
| **Modes** | As for Ollama. Mehteran does not check before the call whether the model can call tools |
| **What it can do** | Files of the folder and connections, run by Mehteran. No commands |
| **Limits** | 1 call at once; a context of 8,192 tokens is assumed. A model name with `/` cannot be used |

To set it up, open Setup → **Order and permissions** → **Local server (OpenAI-compatible)**. Enter the address and, if you want, a model; without one, the first model of `GET <url>/models` is used. Then choose **Save** and **Test**. A step names it as `openai-local/<model>`.

### What stays on this computer

Mehteran accepts only an address of this computer with a port: `127.0.0.1`, `localhost` or `[::1]`. It uses no proxy and follows no redirect. So Mehteran itself sends the text to this computer only.

The server can still send the text on. A gateway such as LiteLLM may ask a cloud model, and Mehteran cannot see that. For such a server, select **This server sends the text on to an internet service** (`forwards = true`). Then:

- the server does not count as local, and a run with `privacy: local` refuses it, also before each call of a run that has already started;
- `auto` does not choose it; you can still choose it by name.

## A chat in a folder: the Agent Client Protocol (ACP)

Mehteran talks to Codex and Antigravity CLI over [ACP](https://agentclientprotocol.com) in a chat that works in a folder, and in a project. The messages are JSON-RPC on the stdin and stdout of the tool (`mehteran/providers/acp.py`). The reply arrives while it is written, and the next message continues the tool's own session.

When the tool asks for a permission, Mehteran answers:

| The tool asks for | Answer |
|---|---|
| Reading inside the folder | yes |
| A file change inside the folder | yes, in a mode that changes files. In "Manual" you are asked |
| The web | yes, but not in a scheduled message |
| A tool of your connections | yes; Mehteran checks the call itself |
| A command, in a chat that may run commands | The command rules decide: it runs, or it waits on a card for you (see [Chat](chat.md)) |
| Everything else, and every command in other chats | no; the tool goes on without it |

"Chat only" takes this way too when the chat has connections. The tool then works in the chat's own empty folder, with those tools and without file changes. Codex has no shell there, and its own plugins and MCP servers are off.

### Commands and the sandbox

- **Codex** runs commands in its own sandbox. They write only in the folder and in your temporary folder (`$TMPDIR`), and have no network. Codex asks only for what should run outside.
- **Antigravity CLI** may run a command that it takes for harmless, such as `ls`, in its sandbox without asking. When a command failed there, it asks again with `BypassSandbox`, to run it outside.
- **The switch of the chat decides** about a command outside the sandbox. While "Run commands in a sandbox" is on, Mehteran refuses it without a card. While it is off, you get a card.

### The extra part for Codex

Codex needs Codex ACP 2.18.0 to work in a folder. Install it under Setup → **Local tools** → **Codex in your folders**, or with **Install** under the message box of a project.

`npm ci --ignore-scripts` installs it from the lock file `mehteran/codex_acp_lock/package-lock.json`, with exact versions and sha512 sums, into `.runtime/codex-acp` (about 18 MB). It needs Node.js, and it uses the Codex that you signed in to.

### Settings that a folder brings

A downloaded project can hold settings that start programs: `.codex/config.toml`, `.agents/hooks.json`, `.agents/mcp_config.json` and `.agents/plugins/`. Mehteran does not let the tools load them:

- Codex gets the folder as "untrusted", also when you trusted it in Codex.
- Antigravity CLI opens an empty folder of the chat, and asks Mehteran for each file of your folder.

## Sockets for other agents and servers

A new AI needs no new code when it fits a **socket**. You add a card that says how the part is reached, and Mehteran tries the part before it is used. What a card holds is in [Choosing a model](choosing-a-model.md).

| Socket | What fits | Where it works |
|---|---|---|
| `acp` | An agent that speaks the Agent Client Protocol, version 1 | A chat or a step that names it |
| `comfyui` | A ComfyUI server on this computer, for pictures and video | Steps for pictures and video; a free, local and tried model also in a chat |
| `builtin` | Mehteran's own sources of pictures: the image tool on this computer, OpenAI and Gemini | Steps for pictures; no card of yours can use this socket |

An agent works as a model does. For pictures and video, `sockets.py` is the one entry: it asks the policy right before the work and then calls the module of the socket. Work that is not known to run elsewhere needs the memory of this computer, so only one such job runs at a time.

### An agent that you added

You add it under Setup → **AI accounts** → **Your own agents** (see [Your own agents](../use/own-agents.md)).

| | |
|---|---|
| **How it is started** | With your command, over ACP for every call, also for a workflow step |
| **Sign-in and billing** | You sign in with the tool itself. Mehteran does not know what a call costs |
| **Modes** | What the trial found: only "Chat only", or also a folder, or also commands |
| **What it can do** | It uses the model that it is set to. It gets no connections, and no environment variable that looks like a key or a password |
| **Limits** | 2 calls at once; a context of 128,000 tokens is assumed. Never with `auto`, for a task of a team or for local-only work. Its commands are refused while the sandbox of the chat is on |

The trial starts the command in an empty temporary folder and refuses each question. What it did not see does not count:

1. **The folder levels** need a question of the kind `edit` with the path, with the options "allow once" and "reject", and no file made without it.
2. **Commands** need such a question before the command too.
3. Mehteran keeps the version (`agentInfo.version`), the mode of a new session, and whether a session can be resumed.

After the trial:

- **Before each session** Mehteran compares the version with the one that was tried. With another version it refuses the call, sends no text, and the agent counts as not tried.
- **Right before each call** it reads the card again. An agent that was switched off, removed or changed since the run started is refused.
- **An agent without modes** gets none set. An agent that cannot resume a session gets the conversation again with each message.

### A provider given by its command

A section `[providers.*]` with a `command` in the settings file `config.toml` adds a program without an adapter (see [Where the data is](data.md)). It runs through `mehteran.common.calls.call_command`, gets the prompt and gives its answer at the end. It only chats, and only you know its account and its costs.

## Billing guard

The environment of the worker has none of these variables, so that a tool cannot bill an API account by accident:

```text
ANTHROPIC_API_KEY  ANTHROPIC_AUTH_TOKEN  CODEX_API_KEY  OPENAI_API_KEY  GEMINI_API_KEY  GOOGLE_API_KEY
```

- **To allow a key**, select **Allow an API key (billed)** for the tool under Setup → **Order and permissions** → **Settings per tool**. The tool then gets its own variables back, and no others. The choice is frozen with each run.
- **A key that a tool stores itself** is not an environment variable, for example a Codex login with an API key or `~/.gemini/.env`. Setup then shows "API key (billed)".

## `auto`

With `auto`, Mehteran chooses the model by **your order**. It is the default of the templates. You set the order under Setup → **Order and permissions** → **Model order**, with ↑, ↓ and ✕.

| Choice | What it takes from a tool of the order |
|---|---|
| `auto` | The tool as it stands in the order |
| `auto:fast` | Its fast model (Claude: `haiku`), or a low thinking level |
| `auto:strong` | Its strong model (Claude: `opus`), or a high thinking level |
| `auto:local` | Only a model on this computer |

An entry of the order that names a model keeps that model, also with `auto:fast` and `auto:strong`.

1. Without an order of yours, Mehteran takes the usable tools in this sequence: Claude Code, Codex, Antigravity, Ollama, local server.
2. Tools that are not installed or not signed in are left out. So is every tool that an API key would bill: such a tool works only where you name it.
3. A tool whose usage limit has not reset goes to the end.
4. The first one does the work. The choice and the other candidates are frozen into the run (`provider_cfg.auto`).

The run form shows "Automatic: <model>" with its remaining usage, and you can choose a tool instead. A template whose default tool cannot run here starts on `auto`. How the resolver and the policy decide is in [Choosing a model](choosing-a-model.md).

## Usage limits across runs

Mehteran knows a usage limit only from its own record of calls: the table `calls`, with the calls of all runs and chats of the last two days. A tool whose last limit has not reset is not called at all.

- **An `auto` step** moves to the next candidate. When every one is at its limit, it waits until the earliest reset.
- **A step with a fixed model** takes its fallback model, or waits.
- **A step's own limit** does not count here: the step waits for it itself, and "Resume" tries again.

What happens in a step is in [Usage, model switching and logs](usage-and-logs.md), and in a chat in [Handover at a usage limit](handover.md).

## Calls at once

Each tool has a limit for calls at the same time, over all runs of one Mehteran program. The table [above](#the-tools-at-a-glance) has the defaults. You can choose 1 to 8 under Setup → **Order and permissions** → **Settings per tool** → **At once**. This limit comes on top of the 4 calls of each run.

## Privacy: local

A workflow with the top-level key `privacy: local`, or a run started with **Only models on this computer**, accepts only local models. `auto` becomes `auto:local`, and any other model is refused before the run starts.

The estimate in the run form shows for each step where its text goes: "Sent to: Anthropic" or "Stays on this computer (Ollama)". It marks the steps that this choice would refuse.

## Model for every step

**Model for every step** in the run form runs all model steps of a workflow with one tool, or with "Automatic". It is for a person who has only one of the AI tools: a workflow written for Claude then runs with Codex alone.

- It replaces the models of the workflow and the fallback models of its steps. The workflow's own model fields are hidden, and the estimate shows the chosen model.
- A browser agent step keeps its own model, unless you choose Claude Code or "Automatic".
- `privacy: local` still applies.
- A run that names a tool that is not there says so and points to this choice.

In the API it is `every_step`, in `POST /api/runs` and in the estimate (`POST /api/templates/<source>/<id>/estimate`). On the command line: `mehter run <workflow> --every-step codex`.

## The settings file

The Setup tab writes `<data>/configurations/providers.toml`. It holds no secrets.

```toml
order = ["claude", "codex/gpt-5.5@high", "ollama/qwen3:8b"]
primary = "claude"
[providers.claude]
api_key = false
concurrency = 2
[providers.ollama]
model = "gemma3:4b"
options = {num_ctx = 8192}
[providers.openai-local]
url = "http://127.0.0.1:1234/v1"
```

| Key | Meaning |
|---|---|
| `order` | The model order of `auto` |
| `primary` | The account of Setup's first question: `claude`, `codex`, `antigravity` or `ollama`. Missing: not chosen |
| `unattended_subscriptions` | Scheduled and batch runs may use subscriptions (see [Rules for unattended runs](provider-terms.md)) |
| `handover` | A chat is handed over also when you chose the model by name (see [Handover](handover.md)) |
| `benchmarks` | The lead of a team sees how well each model did in published tests (`mehteran/benchmarks.py`, `mehteran/benchmarks.json`). Off and without a switch in Setup: in a comparison the answers did not get clearly better |
| `api_key`, `concurrency` | For each tool: an API key is allowed; the calls at once |
| `model`, `options` | The default model of Ollama or the local server; Ollama's `num_ctx`, `temperature`, `top_p`, `seed` |
| `url`, `forwards` | The address of the local server; whether it sends the text on |

## API

| Route | What it does |
|---|---|
| `GET /api/providers` | `{providers, order, order_is_default, auto, unattended_subscriptions, handover}` |
| `PUT /api/providers` | Saves any of `order` (at most 20 entries), `unattended_subscriptions`, `handover` and `providers: {name: {api_key?, concurrency?, url?, forwards?, model?}}`. The answer is that of `GET` |
| `POST /api/runs`, and the estimate | Take `privacy: "local"` and `every_step` |

- Each entry of `providers` has `name`, `label`, `vendor`, `local`, `forwards`, `adapter`, `context`, `installed`, `signed_in`, `billing`, `default_billing`, `api_key_allowed`, `key_dropped`, `problem`, `concurrency`, `in_use`, `blocked_until`, `models`, `url` and `model`.
- `key_dropped` says that an API key is in the environment and that Mehteran does not pass it on. `problem` says why `auto` leaves the tool out.
- `auto` has for each of the four choices `{name, vendor, local}`, or `null` when no model can be used.

## See also

- [Choosing a model](choosing-a-model.md): cards, resolver and order
- [Local models and local tools](local-tools.md): installing Ollama and the other programs
- [Usage, model switching and logs](usage-and-logs.md): what is left, and what happens at a limit
- [Security design](security.md): the guards of files and commands
