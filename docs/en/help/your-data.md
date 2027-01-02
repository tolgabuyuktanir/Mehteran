# Where your data is

Mehteran has no account and no server. Everything that it keeps is in one folder on your computer, outside the code folder. So an update of Mehteran does not touch it.

| System | Folder |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, else `~/.local/share/mehteran` |

To use another folder, set `MEHTERAN_HOME`. To see the folder in the app, click the version number at the bottom of the side panel: it stands under **Your data**.

## What is in the folder

| Place | What it holds |
|---|---|
| `conversations/<id>/` | One folder for each chat: its messages and their files |
| `templates/` | Your own workflows, one YAML file each |
| `executions/<run>/` | One folder for each run: the frozen workflow, the uploaded files, the prompts and outputs of each step, and edited results |
| `databases/` | The state of every run and step (`mehteran.sqlite3`), and the index of each project's documents (`documents/`) |
| `configurations/` | The settings of Setup, the schedules, the connections, and the memory that all models share |
| `checkpoints/` | The kept states of your folders, for **Undo** |
| `browser/` | The Chrome profile of the browser agent |

The [full list](../reference/data.md) is in the reference.

## What is not in it

- **The files of your projects.** They stay in their own folders. Mehteran knows only where they are.
- **Your sign-ins to the AI tools.** The tools keep them in their own folders.
- **The installed tools.** They are in the code folder or in your user folder (see [Where the tools go](../start/install.md#where-the-tools-go)).

## Files that hold secrets

Do not share these, and do not attach them to a bug report:

- `configurations/connection-keys.json`: the keys and sign-ins of your connections.
- `configurations/video-media.json`: the keys of the image and video services that you saved in Setup.
- `browser/profile/`: the sites where you signed in with the browser for agent steps.

The [problem report](troubleshooting.md#report-a-problem) does not take anything from these files. It leaves the computer only when you share it, also when you open the draft on GitHub.

## Moving to another computer

1. Close Mehteran.
2. Copy the whole data folder to the new computer.
3. Copy the folders of your projects separately.
4. Sign in to the AI tools again on the new computer.
