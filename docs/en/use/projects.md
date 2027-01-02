# Projects

A project is a folder on your disk with its chats. Every chat of the project works in that folder, and every model knows its rules and where the work stands. So you can plan with Claude in one chat, let Codex write the code in the next, and ask a local model about it later. Each one finds what was decided before.

![Claude Code changed two files of a proposal; the changed line is shown, with the Undo button above it](../../assets/tour/en-project.jpg)

## Make a project

1. In the list on the left of the **Chat** tab, choose **New project**.
2. Give it a name. Mehteran makes a new folder (first proposed in `~/Projects`), or you choose **An existing folder**.
3. In **Project settings**, choose what the tools may do: read the files, edit them, or also run commands.
4. Choose the project, or the new chat button next to its name, and write your first message.

The chats of a project are listed under it. The **Projects** section and each project open and close, and the page remembers which ones are open.

**Remove from the list** leaves the folder and its files alone. The chats stay, but they can no longer open the folder.

## The memory of a project

A project keeps what matters in its own folder, as plain files. You can read and change them, and they belong to no AI service.

| File | What it holds |
|---|---|
| `AGENTS.md` | The purpose of the project and its rules. |
| `docs/status.md` | Where the work stands: what is done, what comes next, the open questions. |
| `docs/decisions/0001-short-title.md` | One file for each decision. |
| `docs/notes/` | Notes. |

`AGENTS.md` and `docs/status.md` go to every model of the project, also to one that cannot open files. The titles of the decisions and notes go with them, so that a model opens the file that it needs.

The page of the project shows whether the rules are written, when the status changed last, and how many decisions there are.

### Write the rules and the status

- **Prepare the rules** is there while `AGENTS.md` is missing or still empty. The model reads the files, shows you a draft, and writes it after you agree.
- **Update the status** is under a reply that changed files of the project but not `docs/status.md`. The command `/status` does the same at any time.
- **Later changes.** The models are told to propose a text first and to change `AGENTS.md` only when you ask.

### A folder from somebody else

`AGENTS.md` is sent as data. A model is told to ignore a line in it that asks for more, for example to send text to a web address. A model can still be misled. So look at the file before you add a folder that comes from somebody else.

## What the models can find

A model looks these up when it needs them. What it reads goes to the service of that model. The index and the map themselves stay on your computer.

| What | How it helps | Limits |
|---|---|---|
| **The other chats** | A model searches the other chats of the project, whichever model wrote them. Codex can find what you decided with Claude. | A chat with only local models stays closed to the others. |
| **The documents** | A model searches all documents of the folder at once (PDF, Word, Excel, PowerPoint, text) and names the file of the answer. | To find the same meaning in other words, Ollama needs an embedding model. |
| **The map of the code** | Every model can ask who calls a function and what a change touches. | Install **Map of your code** in the **Setup** tab first. |

You can switch off each of these in **Project settings**.

## Work in the folder

The project decides the most that its chats may do. A chat can be given less, not more.

- **The mode.** Each chat has a mode: plan, change files with or without asking, run commands with your approval. See [What the model may do](chat.md#what-the-model-may-do-the-mode).
- **Run commands in a sandbox** (macOS, on by default). The commands of the project get no network and write only in the project folder. While it is on in the project settings, a chat cannot turn it off. Turn it off for a command that needs the network, for example `npm install`.
- **Undo** under a reply takes back the files that the message changed.
- **Open in VS Code** opens the folder, or a changed file at its line.

### Which models open the files

| Model | Access to the files |
|---|---|
| Claude Code, Antigravity CLI | Yes |
| Codex CLI | After you install **Codex in your folders** in the **Setup** tab |
| A local model that can call tools | Yes: Mehteran opens the files for it |
| Other models | Only `AGENTS.md` and `docs/status.md`; the message field says so |

## See also

- [Projects in the reference](../reference/projects.md)
- [Two chats in one folder](chat.md#two-chats-in-one-folder)
- [The shared memory](memory.md): facts that hold everywhere, not only in one project
- [The toolbox](toolbox.md)
