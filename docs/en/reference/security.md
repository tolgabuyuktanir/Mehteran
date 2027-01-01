# Security design

- The interface listens only on `127.0.0.1`. Requests must be addressed to `127.0.0.1:<port>` or `localhost:<port>`.
- Each start creates a new session key; every API request must carry it (compared in constant time).
- Size limits: 2 MB for a JSON request, 300 MB for an upload, 20 files and 500 MB together for an input with several files. An uploaded file name is reduced to a safe base name.
- An .xlsx file is read with a guarded XML reader (`mehteran/common/documents.py`): no entity declarations, no part that unpacks to more than 100 MB.
- Every file access is resolved inside the data folder; a path that leaves it is refused. Word and HTML results are only downloaded, never shown inside the interface. A Markdown result is shown formatted from DOM elements and text nodes; its raw HTML stays text and its links open only `http`/`https` addresses in a new tab without the opener.
- Answers carry `X-Content-Type-Options: nosniff`, `Cache-Control: no-store` and a strict Content-Security-Policy (no inline scripts or styles, no frames). No other page may frame Mehteran.
- An AI step with connections only reads from them, and a run starts only after you allowed them for this workflow (see [Connections and skills in AI steps](step-connections.md)).
- A command of a chat is decided by `mehteran/providers/command_guard.py`: a card for the user, the patterns that the user always allows, or the rules of "Auto". A command that names Mehteran's data folder is refused. These rules read the text of a command, so they cannot see what a script does inside. On macOS the sandbox of the tool limits the command itself (see [Conversations](chat.md)).
- While the sandbox of a chat is on, a request to run a command outside it is refused without a card: that of Codex, of Antigravity CLI (`BypassSandbox`), and each command of an agent that the user added (`mehteran/providers/acp.py`).
- A hook runs only after you saw its whole command and allowed it, and a change needs a new yes. It has your rights and no sandbox (see [Hooks](hooks.md)).
- Python code of a `code.python` step runs in a sandbox without the internet, other programs and your files (see [Python code steps](python-steps.md)).
- A `url` input reads only public addresses (see [Workflow file reference](workflow-file.md)): the guard checks every resolved address and every redirect, uses no proxy, and limits time and size.
- Saving results to a folder writes only into a folder that the user typed and confirmed, never into a system folder or Mehteran's folders, and never over an existing file. Deleting a run removes only its folder inside the data folder, and never while a process drives the run.

## How a command is decided

![The questions that decide on a command, in their order, and the sandbox around a command that runs](../../assets/figures/command-en.svg)
*The first question with the answer “yes” decides. The last box is the sandbox of the tool.*

A model in a folder can ask to run a command, for example the tests. `command_guard.py` answers in this order (`decide()` gives 1 to 5, the code that calls it 6 and 7):

1. **Refused** when the command cannot be read, when the project allows no commands, or when it is longer than 4,000 characters: you could not read it whole on the card.
2. **Refused** when it names Mehteran's data folder, because your keys are there. This comes before everything that could allow it, so a pattern that you allowed cannot open the folder.
3. **Runs** when it matches a pattern that you always allow.
4. **Refused** when nobody is there, as with a scheduled message.
5. **Runs** in "Auto" when the command is on the short list of harmless ones, such as listing files.
6. In "Auto" of Claude Code, the tool's own safety check decides about the rest. It runs the command, refuses it, or has you asked with a card.
7. **A card** in all other cases. Without an answer in 10 minutes the command is refused.

Which commands come to these questions depends on the tool: Codex runs what its own sandbox allows without a question, in every mode, and asks only for the rest (see [Conversations](chat.md)).

Two things are between the model and your files: these questions, and the sandbox around the command that runs. They do different work. The questions see only the text. `python build.py` looks harmless, whatever `build.py` does. The sandbox does not understand the command, but it holds also for what the command starts. So turning the sandbox off leaves only your own look at the card. When the check itself fails with an error, the command is refused.
