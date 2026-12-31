# Projects

A project is a folder on your disk with its chats. Every chat of the project works in that folder, and every model of the project knows its rules and where the work stands. So you can plan with Claude in one chat, let Codex write the code in the next, and ask a local model about it later: each one finds what the others decided.

![Claude Code changed two files of a proposal; the changed line is shown, with the Undo button above it](../../assets/tour/en-project.jpg)

## Make a project

1. In the list on the left, choose **New project**.
2. Give it a name. Mehteran makes a new folder (first proposed in `~/Projects`), or you choose a folder that is already there.
3. Choose what the tools may do in **Project settings**: read the files, or also change them. A chat of the project can be given less, not more.

The chats of a project are listed under it. The **Projects** section and each project open and close, as in ChatGPT; the page remembers which ones are open. To start a new chat in a project, choose the project, or the new chat button next to its name.

**Remove from the list** leaves the folder and its files alone. The chats stay, without a folder.

## The memory of a project

A project keeps what matters in its folder, as plain files that you can read and change:

| File | What it holds |
|---|---|
| `AGENTS.md` | The purpose of the project and its rules. |
| `docs/status.md` | Where the work stands: what is done, what comes next, the open questions. |
| `docs/decisions/0001-short-title.md` | One file for each decision. |
| `docs/notes/` | Notes. |

`AGENTS.md` and `docs/status.md` go to every model of the project, also to a model that cannot open files. The titles of the decisions and notes go with them, so that a model opens the file that it needs. The models are told to propose a text first and to change `AGENTS.md` only when you ask.

- **The page of the project says what its memory has**: whether the rules are written, when the status changed last, and how many decisions there are.
- **Prepare the rules** is there while `AGENTS.md` is missing or still empty. The model reads the files, shows you a draft, and writes it after you agree.
- **Update the status** is under a reply that changed files of the project but not `docs/status.md`. The `/status` command does the same at any time.

`AGENTS.md` is sent as data. A model is told to ignore a line in it that asks for more, for example to send text to a web address. A model can still be misled, so look at the file before you add a folder that comes from somebody else.

## What the models can find

- **The other chats.** A model can search the project's other chats and read the part that fits, whichever model wrote it. A decision that you made with Claude in one chat can be found by Codex in the next. A chat with only local models stays closed to the others.
- **The documents.** A model can search all documents of the folder at once (PDF, Word, Excel, PowerPoint, text) and names the file that the answer comes from. The index stays on your computer; with an embedding model in Ollama the search also finds the same meaning in other words.
- **The map of the code.** With **Map of your code** installed, every model can ask who calls a function and what a change touches.

**Project settings** switches each of these off.

## Work in the folder

- **The mode** of each chat says what the tool may do: plan, change files with or without asking, and run commands with your approval. See [What the model may do](chat.md#what-the-model-may-do-the-mode).
- **Run commands in a sandbox** (macOS; on by default, in the project settings next to the commands): the commands of the project's chats get no network and write only in the project folder. While it is on, a chat of the project cannot turn it off. Turn it off for a command that needs the network, for example `npm install`.
- **Undo** under each reply takes back the files that the message changed.
- **Open in VS Code** opens the folder, or a changed file at its line.
- Claude Code and Antigravity CLI can open the files, and Codex CLI after one small install. Other models get only `AGENTS.md` and `docs/status.md`; the message field says so.

The details are in the [full reference](../reference/projects.md).
