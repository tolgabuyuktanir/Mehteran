# Undo of file changes

Before each message that may change files, Mehteran keeps the state of the folder. Under the reply you see the files that changed, and **Undo** puts them back. This holds for every model and every tool, because Mehteran looks at the folder itself and not at what a model says.

**In the architecture:** Result ([the parts](architecture.md#the-parts)). **Code:** `mehteran/checkpoints.py`, `mehteran/chat.py`. **How to use it:** [Chat](../use/chat.md).

## How it works

1. You send a message in a mode that changes files: **Manual**, **Accept edits** or **Auto**, in a project or in a folder of your own choice.
2. Mehteran keeps the state of the folder. If that is not possible, the message does not go to the tool.
3. The model works. Its changes go into the folder.
4. Mehteran compares the folder with the state before, and lists the changed files under the reply. A click on a file shows the changed lines.
5. **Undo** puts the files back as they were before that message. **Do it again** brings the changes back.

Everything that changes in the folder while the reply is written counts as a change of that reply. That includes what you save in an editor meanwhile. Each chat and each task of a [team](team.md) has its own list of changed files, also when they work in the same folder at the same time.

## What goes back

![An undo of message A1 takes back the later message of the same chat and a message of another chat that changed the same file](../../assets/figures/undo-rule-en.svg)
*What goes back when you choose “Undo” under message A1.*

| Change | With **Undo** |
|---|---|
| Of this message, including all tasks of its team | Goes back |
| Of later messages of the same chat | Goes back too |
| Of a later message of another chat that changed one of the same files | Goes back too, with all files of that message |
| Of other messages of other chats | Stays |
| Your own change of one of these files after the reply | Goes back too; the file is named first |
| Files that no message changed | Are left alone |

Mehteran first names the files that go back, and says how many later messages are undone with them. If the folder changed after you saw this list, it does nothing and asks you to look again.

After an undo, the tools start a new session, and the model is told that the changes of that reply were undone. Otherwise it would go on with files that are no longer there.

## When you cannot undo or redo

- **Undo** is refused while a chat works in the folder, in a folder inside it, or in one that contains it.
- **Do it again** works only while no other message and no other undo has changed the folder since. It also brings back your own changes that the undo took away.
- Only the last 50 replies and tasks that changed a folder can be undone.

## What is not kept

These files and folders are not kept, so they cannot be undone:

| What | When it changes |
|---|---|
| A file over 50 MB, or one that Mehteran cannot read | The file is named under the reply |
| `.git` | A change of `.git/config` or of a git hook is named |
| Installed packages: `node_modules`, `.venv`, `venv`, `.tox` | The folder is named |
| A new cache folder (with a `CACHEDIR.TAG`) | The folder is named |
| `__pycache__`, `.remember` and similar folders of tools | Nothing is shown |

Claude Code and Antigravity CLI may not write into these folders with their file tools. A command can still change them.

## When the message is not sent

Without a kept state there would be no undo. So the message does not go to the tool, and the reply says why, when:

- the folder has more than 50,000 files;
- its files are more than 2 GB together;
- less than 500 MB of disk space is free.

Choose a smaller folder, or free some space, and send the message again.

## What is stored

The states are in `checkpoints/` in the [data folder](data.md), one folder for each of your folders. They never leave this computer, and your own `.git` is not used for them.

- The contents are compressed copies that only your user account may read. They include files with secrets, such as `.env`.
- They are deleted when no project and no chat uses the folder any more, and the chats that changed it are deleted too.

The lines of a change are not shown when a file is no text, is larger than 400,000 bytes, or has more than 5,000 lines. The undo works for such a file too.

## See also

- [Parallel work from the inside](parallel-work.md): the log behind the undo, locks, and what happens after a crash
- [Team](team.md): one undo for the work of several models
- [Projects](projects.md): a folder with its chats
