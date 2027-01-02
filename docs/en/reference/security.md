# Security design

Mehteran runs programs with your rights on your computer. This page describes what stands between a model, a website or a file and those rights. What it means for your texts and accounts is in [Privacy and security](../help/security.md).

**In the architecture:** Guards, and the server around all parts ([the parts](architecture.md#the-parts)). **Code:** `mehteran/web.py`, `mehteran/providers/folder_guard.py`, `mehteran/providers/command_guard.py`. Which model may be used at all is decided before, in [Requests and policy](requests-and-policy.md).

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

### Two different guards

Two things are between the model and your files: these questions, and the sandbox around the command that runs.

- **The questions** see only the text. `python build.py` looks harmless, whatever `build.py` does.
- **The sandbox** does not understand the command, but it holds also for what the command starts. On macOS it is the sandbox of the tool.

So turning the sandbox off leaves only your own look at the card. While it is on, a request to run a command outside it is refused without a card: that of Codex, that of Antigravity CLI (`BypassSandbox`), and each command of an agent that you added (`mehteran/providers/acp.py`).

When the check itself fails with an error, the command is refused.

## The server on your computer

| Danger | What prevents it |
|---|---|
| Another computer connects | The server listens only on `127.0.0.1`. A request must be addressed to `127.0.0.1:<port>` or `localhost:<port>` |
| Another website sends requests | Each start makes a new session key. Every API request must carry it; it is compared in constant time |
| A page frames Mehteran, or a script gets in | A strict Content-Security-Policy: no inline scripts or styles, no frames. Also `X-Content-Type-Options: nosniff` and `Cache-Control: no-store` |
| A request fills the memory | 2 MB for a JSON request, 300 MB for an upload, 20 files and 500 MB together for an input with several files |

## Files

- **Paths.** Every file access is resolved inside the data folder. A path that leaves it is refused. The name of an uploaded file is reduced to a safe base name.
- **Results.** Word and HTML results are only downloaded, never shown inside the page. A Markdown result is built from DOM elements and text nodes: raw HTML stays text, and links open only `http` and `https` addresses in a new tab without the opener.
- **Excel files** are read with a guarded XML reader (`mehteran/common/documents.py`): no entity declarations, and no part that unpacks to more than 100 MB.
- **Saving to a folder** writes only into a folder that you typed and confirmed. It never writes into a system folder or a folder of Mehteran, and never over an existing file.
- **Deleting a run** removes only its folder inside the data folder, and never while a process drives the run.

## Code and tools of others

| Part | Its limit |
|---|---|
| [Hooks](hooks.md) | Run only after you saw the whole command and allowed it; a change needs a new yes. They have your rights and no sandbox |
| [Python code steps](python-steps.md) | Run in a sandbox without the internet, other programs and your files |
| [Connections in AI steps](step-connections.md) | The step only reads from them, and a run starts only after you allowed them for this workflow |
| A `url` input ([Workflow file](workflow-file.md)) | Reads only public addresses. Every resolved address and every redirect is checked, no proxy is used, and time and size are limited |
| [Agents that you add](choosing-a-model.md#adding-a-new-ai) | Work only after a trial, and only where you chose them by name |

## See also

- [Requests and policy](requests-and-policy.md)
- [Conversations](chat.md): the modes of a chat and the sandbox
- [Memory](memory.md): which model receives which fact
