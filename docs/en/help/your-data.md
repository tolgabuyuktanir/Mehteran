# Where your data is

| System | Folder |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, else `~/.local/share/mehteran` |

- `templates/`: your own workflows, one YAML file each.
- `executions/<run>/`: one folder per run: the frozen workflow, the uploaded files, each step's outputs and prompts, and edited results.
- `databases/mehteran.sqlite3`: the state of every run and step. `databases/documents/`: the index of each project's documents.
- `conversations/<id>/`: one folder per conversation of the Chat tab: its messages and their files.
- `configurations/`: the Setup tab's settings (model order, calls at once, API-key permission), the schedules and the memory of the Chat tab. No secrets.

Set `MEHTERAN_HOME` to use another folder. Sign-ins are kept by the AI tools themselves, in their own folders.
