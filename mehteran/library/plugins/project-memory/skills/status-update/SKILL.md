---
name: status-update
description: Updates docs/status.md, the short file that says where the work of a project stands. Use at the end of a piece of work, or when the user asks to record the state of the project.
---

# Update the status file

The file `docs/status.md` says where the work stands. A person or a model that starts a new session reads it first.

1. Read the file as it is now. When it does not exist, start it with the parts below.
2. Find out what changed in this session: read the chat, `git log --oneline -20` and `git status --short` when the folder is a Git repository.
3. Write these parts, in this order, in the language that the file uses already:
   - the date of the last update (YYYY-MM-DD) and the branch;
   - **Done:** what is finished, with the version or the commit when there is one;
   - **Next:** what comes next, the most important first;
   - **Open questions:** decisions that wait for somebody, with the name of who decides when it is known.
4. Keep it short: one line for each item. Move an item from "Next" to "Done" instead of writing it twice. Remove what is no longer true.
5. Link a decision to its file in `docs/decisions/` instead of repeating it.
6. Show the user the changed lines before you save, and save only after the user agrees.
