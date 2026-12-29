# The data folder

Mehteran keeps its data outside the code folder:

| System | Folder |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, else `~/.local/share/mehteran` |

The environment variable `MEHTERAN_HOME` replaces this folder. Subfolders:

- `templates/`: your templates (one `<id>.yaml` each).
- `executions/<run>/`: one folder per run: `workflow.yaml` (the frozen copy), `inputs/` (the uploaded files; `inputs/<id>/<n>/` for each file of an input with several), `nodes/<node>/` (the outputs of each node, the prompt of each model call; a loop keeps each part's prompt and answer in `nodes/<node>/parts/`), `edited/` (the edited versions of results and their exports; only when the user edits a result).
- `configurations/connections.json` and `connection-keys.json`: the connections of the chat, and their secrets.
- `configurations/hooks.json`: your hooks, and what you allowed.
- `configurations/projects.json`: the list of the projects; their files are in their own folders. `checkpoints/<folder>/`: the kept states of a folder that a chat may change (see [Undo of file changes](undo.md)).
- `conversations/<id>/`: one folder per conversation of the Chat tab: `conversation.json`, `messages.jsonl`, `files/<message>/` (attachments, and the files that the code of a reply made), `turns/<message>/` (the prompt, the answer and the live log of each reply) and `work/<tool>/` (the tool's empty working folder).
- `databases/mehteran.sqlite3`: the state of every run and node (SQLite, WAL mode).
- `databases/documents/<project>.sqlite3`: the index of a project's documents. It holds a copy of their texts.
- `databases/code/<project>/`: the map of a project's code.
- `configurations/`: what the Setup tab keeps: `providers.toml` (the account of Setup's first question, the model order, calls at once, "API key (billed)", the Ollama model and options; no secrets), `models.json` (the model lists read from the tools), `quota.json` (the last usage limit that a model test met), `memory.json` (the facts of the Chat tab's memory), `schedules.json` and `usage.json` (what Claude Code last reported about its limits).
- `jobs/`: the logs of the installs started from the Setup tab.
- `evals/`: the reports of `mehter eval`.
- `workflows/`: reserved for later versions; empty now.

The workflows use Mehteran's own adapters (`mehteran/providers/`, see [AI tools](providers.md)). Providers given by their command (`[providers.<name>]` with `command = [...]`) and the `[general]` time limits (`timeout`, `retries`, `quota_wait_minutes`, `quota_max_hours`) come from one TOML settings file (`mehteran/settings.py`):

1. `MEHTERAN_CONFIG`, when it is set;
2. else `<data>/configurations/config.toml`;
3. else the `config.toml` in the code folder, which an older Mehteran with the book translation read (read only, for older installations; when `<data>/configurations/config.toml` exists, that one wins).

Mehteran never writes these files. A section named like an adapter (`claude`, `chatgpt`, `antigravity`, `gemini`) is skipped, except in `MEHTERAN_CONFIG`, where a provider wins over the adapter of the same name (the tests use it for a fake tool). A missing or broken file gives only the adapters and the defaults (`timeout` 1200, `retries` 1, `quota_wait_minutes` 30, `quota_max_hours` 24). Sign-ins are kept by the tools themselves, in their own folders.
