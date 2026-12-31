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
- `configurations/`: the Setup tab's settings (model order, calls at once, API-key permission), the schedules, the connections and the memory of the Chat tab.

Mehteran prepares the problem report on this computer. It leaves only when you choose to share it, including when you open the draft on GitHub.

## Files that hold secrets

Two files in `configurations/` hold secrets. Do not share them and do not attach them to a bug report:

- `connection-keys.json`: the keys and sign-ins of your connections.
- `video-media.json`: the media API keys that you saved in the Setup tab.

## Moving to another computer

1. Close Mehteran.
2. Copy the whole data folder to the new computer.
3. Copy the folders of your projects separately. The data folder knows only where they are, not their files.
4. Sign in to the AI tools again on the new computer.

Set `MEHTERAN_HOME` to use another folder. Sign-ins are kept by the AI tools themselves, in their own folders.
