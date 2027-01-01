# AI tools (providers)

Mehteran calls the AI tools through adapters of its own, one module per tool in `mehteran/providers/`: `claude` (Claude Code), `codex` (Codex CLI; the old name `chatgpt` still works), `antigravity` (Antigravity CLI), `gemini` (Gemini CLI) and `ollama` (local models). Each adapter knows the tool's command and Mehteran's own safe flags, the neutral system prompt, how the answer and a usage limit come out, where the text goes, the billing kind, the context size and the default number of calls at once. A provider given by its command (a `[providers.*]` section of the settings file, see [Where the data is](data.md)) runs through `mehteran.common.calls.call_command`.

| Tool | Billing shown | Text goes to | Flags Mehteran adds |
|---|---|---|---|
| Claude Code | subscription (API key when `claude auth status` names an `apiKeySource` that Mehteran passes) | Anthropic | `-p --safe-mode --tools "" --no-session-persistence --strict-mcp-config --output-format stream-json --verbose --system-prompt …`; never `--bare` (it would need an API key) |
| Codex CLI | subscription (API key when `codex login status` says so) | OpenAI | `exec --sandbox read-only --ephemeral --ignore-user-config --skip-git-repo-check --color never -o <file>` |
| Antigravity CLI | free account | Google | `--input-format stream-json --output-format stream-json --disable-slash-commands` |
| Gemini CLI | API key (billed): personal Google accounts lost the free CLI sign-in; the free Google path is Antigravity CLI | Google | `-p … -o json --skip-trust` |
| Ollama | local (a `…:cloud` / `…-cloud` model: Ollama Cloud, not local) | this computer | Ollama's HTTP API on 127.0.0.1 |
| Local server (`openai-local`) | local | this computer | `POST <url>/chat/completions` with `stream: true` (LM Studio, llama.cpp's llama-server, vLLM) |

## Local server

Setup → "Order and permissions" → "Local server (OpenAI-compatible)": the server's address (only `http(s)://127.0.0.1|localhost|[::1]:<port>/…`), a model (or the server's first one from `GET <url>/models`), "Save" and "Test". Mehteran calls it with the standard library (`urllib`), with no proxy and without following a redirect, so Mehteran sends the text to this computer only; the answer streams into the live log. It counts as local (`auto:local`, privacy: local). The server itself can send the text on: a gateway such as LiteLLM may ask a cloud model, and Mehteran cannot see that. For such a server select "This server sends the text on to an internet service" (`forwards = true`): it then does not count as local, a "privacy: local" run refuses it, and `auto` does not choose it. A "privacy: local" run that has already started checks this again before each model call. You can still choose it by name. A step uses it as `openai-local/<model>`; a model name with `/` cannot be written. Settings: `[providers.openai-local] url = "http://127.0.0.1:1234/v1"`, `model = "…"`.

The Claude flags were checked against `claude --help` (2.1.316). The Codex flags come from the Codex CLI reference; `codex exec` was not tried in a real call here, a chat in a folder was (Codex CLI 0.167.0). Antigravity CLI has `--sandbox` and `--mode plan`; Mehteran does not add them: checking that they leave a plain answer unchanged needs a real model call, and plan mode may answer with a plan. Every call runs in an empty temporary folder and asks for no tools.

## A chat in a folder: the Agent Client Protocol (ACP)

In a chat with "Read a folder" or "Edit a folder", and in a project, Mehteran talks to Codex and Antigravity CLI over [ACP](https://agentclientprotocol.com) (`mehteran/providers/acp.py`): JSON-RPC messages on the tool's stdin and stdout. The reply arrives while it is written, and the next message continues the tool's own session. When the tool asks for a permission, Mehteran answers. It allows a file change inside the folder (only with "Edit a folder"), reading inside the folder, and the web (not in a scheduled turn). It allows the tools of your connections, which Mehteran checks itself. In a chat that may run commands, a command goes to the command rules: it runs, or it waits on a card for the user (see [Conversations](chat.md)). Mehteran refuses everything else, and the tool goes on without it; in a chat that runs no commands this includes every command. A chat with "Chat only" goes this way too when it has connections: in its own empty folder, with those tools, and without file changes. Codex has no shell there, and its own plugins and MCP servers are off. Antigravity CLI may run a command that it takes for harmless (such as `ls`) in its sandbox without asking. When a command failed there, it asks again with `BypassSandbox`, to run it outside: with the chat's sandbox on, Mehteran refuses that without a card; with it off, the user gets a card. Claude Code keeps its own command line.
- Codex needs one more part, Codex ACP 2.18.0: Setup → "Codex in your folders" → Install, or "Install" under the message box of a project. `npm ci --ignore-scripts` installs it from the lock file `mehteran/codex_acp_lock/package-lock.json` (exact versions and sha512 sums) into `.runtime/codex-acp`, about 18 MB. It needs Node.js, and it uses the Codex that you signed in to. Codex runs commands in its own sandbox: they write only in the folder and in your temporary folder (`$TMPDIR`), and have no network.
- A folder can bring settings that start programs (`.codex/config.toml`, `.agents/hooks.json`, `.agents/mcp_config.json`, `.agents/plugins/`). Mehteran does not let the tools load them: Codex gets the folder as "untrusted", also when you trusted it in Codex. Antigravity CLI opens an empty folder of the conversation, and asks Mehteran for each file of your folder.

### An agent that the user added

Setup → "AI accounts" → "Your own agents" adds any program that speaks ACP version 1 (`mehteran/agents.py`, `mehteran/providers/agent_card.py`; see [Your own agents](../use/own-agents.md)). All its calls go over ACP, also those of a workflow step.
- The trial (`acp.probe`) starts the command in an empty temporary folder, refuses each question, and keeps the version (`agentInfo.version`), the mode of a new session, whether a session can be resumed, and the levels. The folder levels need a question of kind `edit` with the path, with an "allow once" and a "reject" option, and no file made without it. Commands need such a question for the command too. What the trial did not see does not count.
- Before each session Mehteran compares the version with the one that was tried. With another version it refuses the call and sends no text, and the agent counts as not tried.
- An agent without modes gets none set. For an agent that cannot resume a session, Mehteran sends the conversation again with each message.
- The settings of a run hold the agent as it was at the start. Mehteran reads its card again right before each call: an agent that was switched off, removed or changed since then is refused.

## Billing guard

The worker's environment has none of `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CODEX_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`, so a tool cannot bill an API account by accident. "Allow an API key (billed)" for a tool (Setup → "Order and permissions" → "Settings per tool") gives that tool back its own variables. The choice is frozen with each run. A key that a tool stores itself (a Codex API key login, `~/.gemini/.env`) is not an environment variable: the Setup tab then shows "API key (billed)".

## `auto`

A model may be `auto`, `auto:fast`, `auto:strong` or `auto:local` (the templates' default is `auto`). When a run starts, Mehteran takes the user's model order (Setup: "Model order", with ↑ ↓ and ✕; without one, the installed and signed-in tools in the order Claude Code, Codex, Antigravity, Ollama) and keeps only the tools that are installed, signed in and not billed by an API key. `auto` takes the first one; `auto:fast` its fast model (Claude: `haiku`) or a low thinking level; `auto:strong` its strong model (Claude: `opus`) or a high level; `auto:local` only a model on this computer. A provider with a usage limit that has not reset goes to the end. The choice and the other candidates are frozen into the run (`provider_cfg.auto`). The run form shows "Automatic: <model> · <usage>" and lets you choose a tool instead; a template whose default tool cannot run here starts on `auto`.

## Usage limits across runs

Before each call, a provider whose last usage limit has not reset (known only from Mehteran's own call records: the `calls` table of all runs) is treated as blocked without a call. An `auto` step then moves to the next model of its candidates; when every one is blocked, it waits until the earliest reset. A step with a fixed model waits as before. A step does not count its own limit this way (it waits for it itself; a resume tries again).

## Calls at once

Each tool has a limit of calls at once over all runs of one Mehteran program (defaults: Claude Code and Codex 2, Antigravity 1, Ollama 1; Setup → "Order and permissions" → "Settings per tool" → "At once"). It comes on top of the 4 calls per run.

## Privacy: local

A workflow with `privacy: local` (a top-level key), or a run started with "Only models on this computer", accepts only local models: `auto` becomes `auto:local`, and any other model is refused before the run starts. The run form's estimate lists each step with where its text goes ("Sent to: Anthropic", "Stays on this computer (Ollama)") and marks the steps that privacy: local would refuse.

## Model for every step

The Run section's "Model for every step" runs every model step of the workflow with one tool (or with "Automatic": the model order), whatever the workflow and its model fields set; the step fallbacks use it too, and the workflow's own model fields are hidden. It is for a person who has only one of the AI tools: a workflow written for Claude runs with Codex alone. The estimate shows the chosen model. Privacy: local still applies. A run that names a tool that is not there says so and points to this choice. API: `every_step` in `POST /api/runs` and in the estimate (`POST /api/templates/<source>/<id>/estimate`); command line: `mehter run <workflow> --every-step codex`.

**Settings file** `<data>/configurations/providers.toml` (written by the Setup tab; no secrets):

```toml
order = ["claude", "codex/gpt-5.5@high", "ollama/qwen3:8b"]
primary = "claude"
[providers.claude]
api_key = false
concurrency = 2
[providers.ollama]
model = "gemma3:4b"
options = {num_ctx = 8192}
```

`primary` is the account of Setup's first question (`claude`, `codex`, `antigravity`, `ollama`; missing: not chosen). `benchmarks = true` shows the lead of a team how well each model did in published tests (`mehteran/benchmarks.py`, `mehteran/benchmarks.json`). It is off, and the Setup tab has no switch for it: in a comparison the answers did not get clearly better. API: `GET /api/providers` → `{providers: [{name, label, vendor, local, adapter, installed, signed_in, billing, default_billing, api_key_allowed, key_dropped, problem, concurrency, in_use, blocked_until, models}], order, order_is_default, auto: {auto|auto:fast|auto:strong|auto:local: {name, vendor, local}|null}}`; `PUT /api/providers {order?: [model], providers?: {name: {api_key?, concurrency?}}}`. `POST /api/runs` and the estimate take `privacy: "local"`. Claude Code's live output: its stream-json events are shown as text in the step's live log, and each call's `rate_limit_event` updates `usage.json`.
