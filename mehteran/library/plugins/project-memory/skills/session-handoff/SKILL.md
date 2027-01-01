---
name: session-handoff
description: Writes a short handoff note so that another person or model can continue the work without this chat. Use when the user stops for now, changes the model, or asks for a summary to continue later.
---

# Write a handoff note

Write the note so that somebody who has not seen this chat can continue the work.

1. **Goal:** what the user wants in the end, in one or two sentences.
2. **Done:** what is finished and verified. Name the files, commits or documents.
3. **In progress:** what is started but not finished, and where it stops. Name the file and the function, or the step.
4. **Next steps:** numbered, the first one small enough to start at once.
5. **Decisions and reasons:** what was chosen in this chat and why, in one line each. Link a file in `docs/decisions/` when there is one.
6. **Do not:** what was tried and failed, or what the user refused, with the reason.
7. **How to check:** the commands that run the tests or show the result.

Rules:
- Write facts, not a story of the chat. Keep paths, commands and names exact.
- Say what was not verified.
- Put no secrets in the note: no tokens, passwords or keys.
- Give the note in the reply. Save it as a file only when the user asks, for example in `docs/notes/`.
