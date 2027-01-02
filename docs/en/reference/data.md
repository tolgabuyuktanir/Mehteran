# The data folder

Mehteran keeps all its state in one folder on this computer, outside the code folder. This page names each folder and file in it, what it holds and who writes it.

**In the architecture:** not a part, but the place where all parts keep their state ([where the state is](architecture.md#where-the-state-is)). **Code:** `mehteran/paths.py`, `mehteran/settings.py`. **How to use it:** [Where your data is](../help/your-data.md).

## Where it is

| System | Folder |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, else `~/.local/share/mehteran` |

The environment variable `MEHTERAN_HOME` replaces this folder. Mehteran makes the folder at the first start. In the documentation it is called `<data>`.

There is no Mehteran account and no server, so nothing is copied from here to one. A model gets only what a request gives it.

## Workflows and runs

| Path | What it holds | Who writes it |
|---|---|---|
| `templates/<id>.yaml` | Your own workflows | The editor, an import, **Describe it, I will build it** |
| `workflows/used-builtins/<id>.yaml` | A copy of each built-in workflow that you ran, so that it stays when a later version no longer has it | The start of a run, and the start of Mehteran |
| `executions/<run>/` | One folder for each run ([below](#the-folder-of-a-run)) | The engine and the workers |
| `executions/.uploads/` | Files that you chose in the page, until a run or a message takes them | The server |
| `databases/mehteran.sqlite3` | The state of each run and step, and the count of the model calls (SQLite, WAL mode) | The server |
| `databases/.purge.lock` | The lock for deleting runs | The server |
| `evals/report-<time>.json` | The reports of the evaluation set | `mehter eval` |

### The folder of a run

| Path | What it holds | Who writes it |
|---|---|---|
| `workflow.yaml` | The workflow as it was at the start. Later changes do not touch it | The engine |
| `inputs/<id>/` | The files that you gave. An input with several files has `inputs/<id>/<n>/` for each | The engine |
| `nodes/<step>/` | The outputs of a step, the prompt of each model call and the live log `log.txt` | The engine and the worker |
| `nodes/<step>/parts/` | In a loop: the prompt and the answer of each part | The engine and the worker |
| `edited/` | Your edited versions of results, and their exports. Only when you edit a result | The server |
| `.lock` | Who drives the run now | The process that drives it |

## Chats and projects

| Path | What it holds | Who writes it |
|---|---|---|
| `conversations/<id>/` | One folder for each chat ([below](#the-folder-of-a-chat)) | The server and the workers |
| `checkpoints/<folder>/` | The kept states of a folder that a chat may change ([Undo of file changes](undo.md)) | The server |
| `copies/` | Copies of a folder in which the tasks of a team change files. Removed after the task and at the start | The server and the tools |
| `databases/documents/<project>.sqlite3` | The index of the documents of a project, with a copy of their texts | The document search |
| `databases/code/<project>/` | The map of the code of a project | The code map |

The files of a project are in the project's own folder, not here. A second chat in the same folder works in `chat-copies-…`, which stands beside the data folder.

### The folder of a chat

| Path | What it holds | Who writes it |
|---|---|---|
| `conversation.json` | The title, the model, the rights and the sessions of the tools | The server |
| `messages.jsonl` | The messages, one on each line | The server |
| `files/<message>/` | Attachments, and the files that the code of a reply made | The server |
| `turns/<message>/` | The prompt, the answer and the live log of each reply | The server and the worker |
| `work/<tool>/` | The empty working folder of a tool | The server |

## Settings: `configurations/`

| File | What it holds | Who writes it |
|---|---|---|
| `providers.toml` | The account of Setup's first question, the model order, calls at once, **API key (billed)**, the permission for unattended runs, the Ollama settings. No secrets | Setup |
| `models.json` | The model lists that were read from the tools | Setup |
| `quota.json` | The last usage limit that a test of a model met | Setup |
| `usage.json` | What Claude Code last reported about its limits | The usage display |
| `library.json` | Your favorite workflows, and whether you closed the welcome | The library |
| `output_folders.json` | The folders for results that you confirmed | The run form |
| `schedules.json` | The schedules and scheduled messages | The run form, the chat, the scheduler |
| `memory.json` | The facts of the memory | The chat and the memory window |
| `projects.json` | The list of the projects | The chat |
| `connections.json` | The connections, without their secrets | Setup |
| `connection-keys.json` | **Secret:** the keys and sign-ins of the connections | Setup; a tool server when it renews a sign-in |
| `workflow-connections.json` | Which connections each workflow may use | The start of a run |
| `skills.json`, `plugins.json` | The list of your skills and plugins | Setup and the chat |
| `hooks.json` | Your hooks, and what you allowed | Setup |
| `cards/<id>.json`, `cards/<id>.workflow.json` | The models and agents that you added, and the ComfyUI workflow of a model | Setup |
| `card-states.json` | Which of them are on, and the results of their trials | Setup |
| `video-media.json` | **Secret:** the API keys for pictures, voice and video | Setup |
| `engine.toml` | Settings of the engine, such as `resume_interrupted` ([How a run works](how-a-run-works.md)) | You |
| `config.toml` | Tools given by their command ([below](#tools-given-by-their-command)) | You |

Mehteran writes a file here under a temporary name first and then moves it into place. So a reader never sees half a file.

## What you added

| Path | What it holds | Who writes it |
|---|---|---|
| `skills/<name>/` | The files of a skill, with `SKILL.md` | Setup and the chat |
| `plugins/<id>/files/` | The files of a plugin | Setup and the chat |
| `plugins/<id>/data/` | What a program of the plugin keeps | That program |
| `plugins/lists.json` | The lists in which the search looks for plugins and skills | The search |
| `connections/<id>/` | The working folder of a connection that is a program | That program |
| `browser/profile/` | The Chrome profile of the agent steps, with its sign-ins ([Browser agent steps](browser-agent.md)) | Chrome |

## Logs

| Path | What it holds | Who writes it |
|---|---|---|
| `jobs/install-<tool>.log` | The log of an installation | The installation from Setup |
| `jobs/ollama-serve.log` | The output of an Ollama that Mehteran started | Ollama |
| `jobs/editor/` | The files of drafts and step tests. Emptied at the start | The editor |
| `logs/background.log` | The output of the background server | The background server |
| `background.pid` | The process id of the background server | The background server |

## Not in this folder

- **Sign-ins of the AI tools.** Each tool keeps them in its own folder.
- **Installed programs.** They are in `<code folder>/.runtime`.
- **The files of your projects.** They stay where they are.

## Tools given by their command

The AI tools come from Mehteran's own [adapters](providers.md). A TOML file can add a tool by its command, and set the time limits of all tools. Mehteran reads one file, the first of these that applies:

1. the file that `MEHTERAN_CONFIG` names;
2. `<data>/configurations/config.toml`;
3. the `config.toml` in the code folder, for older installations.

| Section | What it sets |
|---|---|
| `[providers.<name>]` with `command = [...]` | A tool, by the command that starts it |
| `[general]` `timeout` | Seconds for one call. Default 1200 |
| `[general]` `retries` | Default 1 |
| `[general]` `quota_wait_minutes` | The wait at a usage limit. Default 30 |
| `[general]` `quota_max_hours` | The longest wait in all. Default 24 |

- Mehteran never writes these files.
- A section with the name of an adapter (`claude`, `chatgpt`, `antigravity`, `gemini` and so on) is skipped. Only in the file of `MEHTERAN_CONFIG` it wins over the adapter; the tests use this for a fake tool.
- When the file is missing or broken, the adapters and the defaults remain.

## See also

- [Architecture](architecture.md)
- [Run history, batches and sharing](run-history.md)
- [Security design](security.md)
