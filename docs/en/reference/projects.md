# Projects

A project is a folder on your disk with its chats. Every chat of the project works in that folder, and every model in it gets the same rules and the same status. So one model can go on with what another one decided.

**In the architecture:** Request and Orchestration ([the parts](architecture.md#the-parts)). The settings of the project are the widest rights that a request of its chats can have. **Code:** `mehteran/projects.py`, `mehteran/project_chats.py`, `mehteran/doc_search.py`, `mehteran/code_map.py`, `mehteran/folders.py`. **How to use it:** [Projects](../use/projects.md).

## Making and removing a project

**New project** in the list on the left offers two ways:

| | A new folder | An existing folder |
|---|---|---|
| **Place** | First proposed in `~/Projects`, then where you made the last one | The folder that you choose |
| **Name** | The folder gets the name of the project | The project gets the name of the folder, until you write one |
| **Create AGENTS.md (rules) and docs/status.md (status)** | On at first | Off at first |

Mehteran never writes over a file that is there. The chats of a project are listed under it, and every new chat there works in its folder.

**Remove from the list** leaves the folder and its files alone. The chats stay, without a folder. The index of the documents and the map of the code are deleted.

### Choosing a folder

You choose a folder instead of typing its path. The same picker serves projects, chats with a folder and the results of a run. It starts from your home folder, Desktop, Documents, Downloads or the folder of your projects. It opens a folder with a press, makes a new one, and takes a pasted path.

It lists only folders, and no hidden ones. To open a hidden folder, paste its path. On a Mac, macOS may ask once whether Mehteran may open Desktop, Documents or Downloads.

### Folders that are refused

A project cannot use these folders, and neither can a chat in a mode that changes files:

- a system folder;
- your whole home folder;
- `~/Library` on macOS;
- Mehteran's data folder, a folder in it, or a folder that contains it.

One folder can be only one project.

## The settings

A chat can be given less than its project, not more. A change in **Project settings** holds for all its chats. The rights cannot be changed while a reply is being written in one of them.

| Setting | What it decides |
|---|---|
| **What the tools may do** | **Reads the project files**, **Edits the project files**, or **Edits the files and runs commands**. Which modes this gives a chat: [The modes](chat.md#in-a-project) |
| **Run commands without asking**, **Run commands in a sandbox** | How commands run ([Commands](chat.md#commands), [The sandbox](chat.md#the-sandbox)) |
| **Commands that are always allowed** | The patterns that you allowed on a card; you can remove one |
| **Model of new chats** | The model that a new chat starts with |
| **Only models on this computer** | No chat of the project uses a model outside this computer |
| **Models may read the project's other chats** | [The other chats](#the-other-chats); on at first |
| **Models may search the project's documents** | [Search in the documents](#search-in-the-documents); on at first |
| **Models may use the map of the code** | [The map of the code](#the-map-of-the-code); on at first |
| Connections | Which of your [connections](connections.md) its chats may use |

## Which model can open the files

| Model | What it gets |
|---|---|
| Claude Code, Antigravity CLI | Opens the files |
| Codex CLI | Opens the files after a small install that the message box offers |
| A local model that can call tools | Mehteran opens the files for it |
| Gemini CLI, a local model without tools | Only `AGENTS.md` and `docs/status.md`; the message box says so |

**Automatic** takes a model that can open the files.

## The memory of the project

What matters for the project is in its folder, as files that any person and any tool can read.

| File | What it holds | What a chat receives |
|---|---|---|
| `AGENTS.md` | The purpose and the rules | The text, at most 20,000 characters |
| `docs/status.md` | Where the work stands | The text, at most 20,000 characters |
| `docs/decisions/0001-short-title.md` | One file for each decision | Names and first headings of the last 40 |
| `docs/notes/` | Notes | Names and first headings of the last 20 |

These go into every chat of the project, also to a model that cannot open files, and again after they changed. From the titles a model knows what was decided and which file to open. Facts about you are not here: they are in the [shared memory](memory.md).

### Who changes these files

The models are told to propose a text first, and to change `AGENTS.md` only when you ask. Mehteran does not enforce that. It shows each change under the reply, with a note when `AGENTS.md` changed, and **Undo** takes it back.

The page of the project says in one line whether the rules are written, when the status changed last, and how many decisions there are. Two buttons help:

- **Prepare the rules** is there while `AGENTS.md` is missing or still the empty template, in a project whose files may be changed. It puts a request in the message box; you choose the model and send it. The model reads the files and shows you a draft. It is told to write only after you agree.
- **Update the status** is under the last reply when it changed files of the project but not `docs/status.md`. It sends a request to the model that the message box shows.

### A folder from somebody else

`AGENTS.md` is sent as data that says how the work should look. The models are told to ignore a line in it that asks for more, for example to send text to a web address. A model can still be misled. Look at the file before you add a folder that comes from somebody else.

## The other chats

A model can search the project's other chats and read the part that fits, whichever model wrote it. So Codex can find in one chat what you decided with Claude in another.

- **When.** The model does this when it needs it. Before that, nothing of another chat is sent. A small local model often does not think of it: tell it to look in the other chats.
- **What leaves the computer.** The part that the model reads goes to its provider. The chats are given as data, and an old chat may be out of date.
- **What you see.** The reply says "Used: Other chats of the project".

Some chats stay closed:

| Chat | Who can read it |
|---|---|
| With **Only models on this computer** | Only chats with the same choice |
| Last answered by a local model | Only a local model that has no connections and gives no tasks to models outside this computer |

Scheduled messages, the tasks of a team, and models that cannot use Mehteran's tools do not get the other chats.

## Search in the documents

A model can search all documents of the folder at once and read the part that fits. It names the file that the answer comes from, and the reply says "Used: Documents of the project". The chat must be able to read the folder.

| | |
|---|---|
| **Searched** | PDF, Word, Excel, PowerPoint, CSV, EPUB, OpenDocument, RTF, Markdown and text files |
| **Needs a tool** | A scanned PDF needs Tesseract; OpenDocument and RTF need Pandoc |
| **Left out** | Source code (the tools find it in their own way), hidden files and folders, links, `node_modules`, the folders of git |
| **Limits** | 5,000 documents in a project; 100 MB for a file, 5 MB for plain text |

### How the search works

1. At the first search Mehteran makes an index. At each later search it reads only the files that changed.
2. A large folder takes several searches. The model is told how many files are not read yet, and Mehteran goes on after the reply.
3. The words of the question always count. With an embedding model in Ollama (`bge-m3:567m` in Setup, or `embeddinggemma`), the search also finds a text that says the same in other words. "When do we get our money back" then finds the clause about the deposit.
4. A small local model seldom searches by itself. So Mehteran searches for it and sends the best parts with your message.

The index and the embedding model stay on this computer; a cloud model of Ollama is not used for it. Only the parts that a model asks for go to its provider. If you switch the search off in the project settings, the index is deleted.

## The map of the code

With the map, a model can ask who calls a function, what a change of it touches, how one function reaches another, what is in a file, which files import it, and which parts are central. The answers are short lines with file and line. The reply says "Used: Map of the code".

- **Installing.** Install **Map of your code** once, under Setup → **Local tools** or Setup → **Add**. It needs Python 3.11.5 or newer. It then works in every project with code whose files the chat may read.
- **Making.** [graphify](https://github.com/Graphify-Labs/graphify) makes the map on this computer from the code itself, without a model. The first map of a project with 235 files took 5 seconds. After a change, the map is brought up to date before the next question.
- **Where it is.** The map is in Mehteran's data folder. Nothing is written into the project. What a model asks for goes to its provider, as any file that it reads.
- **What it misses.** The map comes from reading the code, not from running it. A call that is made only by name at run time can be missing.

If you switch the map off in the project settings, it is deleted.

## Opening the folder

**Open in VS Code** opens the folder, or a changed file at its changed line. Without VS Code, the file manager shows the folder. Mehteran never starts a file of the project.

## What is stored

| What | Where |
|---|---|
| The list of the projects and their settings | `configurations/projects.json` in the [data folder](data.md) |
| The index of the documents | `databases/documents/<project>.sqlite3` in the data folder |
| The map of the code | `databases/code/<project>/` in the data folder |
| Rules, status, decisions, notes | In the folder of the project |

There can be 100 projects.

## See also

- [Conversations](chat.md): the modes, commands and the sandbox
- [Undo of file changes](undo.md)
- [Parallel work from the inside](parallel-work.md): two chats in one project
- [Team](team.md): several models on one message
