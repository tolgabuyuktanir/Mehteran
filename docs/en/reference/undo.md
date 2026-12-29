# Undo of file changes

Before each message that may change files, in a project or with "Edit a folder", Mehteran keeps the state of the folder. Under the reply it lists the files that changed; a click shows the changed lines.
- "Undo" puts the files back as they were before that message. It names them first, and does nothing when the folder changed after you saw the list. Changes of later messages in that folder are undone too, also those of other chats. Files that no message changed are left alone. A file that you changed after the reply is named: that change goes too.
- "Do it again" brings the changes back, also your own, as long as nothing else was changed in the folder by a message or an undo.
- After an undo the tools start a new session, and the model is told that the changes of that reply were undone.
- If the state cannot be kept, the message is not sent to the tool: the folder has more than 50,000 files or 2 GB, or less than 500 MB of disk space is free.
- Not kept, so not undone: files over 50 MB (a change is named), and what is in `.git`, `node_modules`, `.venv`, `__pycache__`, `.remember`, similar tool folders and cache folders (a `CACHEDIR.TAG`). Claude Code and Antigravity CLI may not write there with their file tools. A change of `.git/config`, of a git hook or of installed packages (`node_modules`, `.venv`), and a new cache folder, are named.
- Everything that changes in the folder while the reply is written counts as a change of that reply, also what you save in an editor meanwhile.
- One chat at a time changes a folder. The last 50 changes of a folder are kept in `checkpoints/` in the data folder, as compressed copies that only your user account may read. This includes files with secrets such as `.env`. They are deleted when no project and no chat uses the folder any more.
