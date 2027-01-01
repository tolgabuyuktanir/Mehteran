---
name: commit-message
description: Writes a commit message from the staged changes, in the style of the repository's earlier commits. Use when the user asks for a commit message or asks to commit.
---

# Write a commit message

1. Read what goes into the commit: `git diff --staged`. When nothing is staged, read `git diff` and `git status --short`, and ask the user which files belong to the commit.
2. Read `git log --oneline -15` and follow its style: the language, a prefix such as `fix:` or `Area:` when the earlier commits use one, and the length.
3. Write the first line:
   - at most 72 characters;
   - it says what the change does for the user or the code, not which files changed;
   - no full stop at the end.
4. When the reason is not clear from the first line, add an empty line and a short body: why the change was needed, and what a reader could not guess from the diff.
5. Name an issue or a ticket only when the user or the branch name gives it.
6. Show the message. Run `git commit` only when the user asked for the commit, and never with `--no-verify`, `--amend` or a push unless the user asked for that too.
