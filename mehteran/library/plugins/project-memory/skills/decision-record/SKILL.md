---
name: decision-record
description: Writes a decision of a project as one short file in docs/decisions/ (context, decision, consequences). Use when the user chose between options, or asks to record why something is done in a certain way.
---

# Record a decision

1. Look at `docs/decisions/`. The files are numbered: `0001-short-title.md`, `0002-…`. Take the next free number. Name the file in English, in lower case, with hyphens.
2. Before you write, make sure that you know:
   - the question that was decided;
   - the options that were considered;
   - what was chosen, and who chose it.
   When one of these is not clear from the chat, ask the user.
3. Write the file with these parts, in the language of the project's other documents:
   - `# <number>. <title>` and the date (YYYY-MM-DD);
   - **Status:** proposed, accepted, or replaced by another decision (with its link);
   - **Context:** the problem and the facts that mattered, in a few sentences;
   - **Decision:** what is done, in active sentences;
   - **Options not chosen:** each one with the reason in one sentence;
   - **Consequences:** what becomes easier, what becomes harder, and what must be checked later.
4. A decision that replaces an older one does not change the old file, except for its status line.
5. Show the user the file before you save it, and add a link to it in `docs/status.md` when that file exists.
