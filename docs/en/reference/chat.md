# Conversations

The **Chat** tab holds your conversations with the models: the list on the left, the messages, and the message box. Mehteran keeps each conversation itself, so any model can go on with what another one began. This page explains what a chat does with a message, what a tool may do, and what is stored.

**In the architecture:** Orchestration, as a chat turn ([the parts](architecture.md#the-parts)); the command rules are Guards. **Code:** `mehteran/chat.py`, `mehteran/chat_routes.py`, `mehteran/providers/command_guard.py`. **How to use it:** [Chat](../use/chat.md).

## From message to reply

1. The page sends the message. It becomes a request with the privacy, the folder and the access of the chat.
2. Mehteran checks the model against the request. A model chosen by name is used or refused, with the reason. **Automatic** takes the first model of your order that may do the work.
3. In a mode that changes files, Mehteran keeps the state of the folder for the [undo](undo.md). If another chat changes the same folder, this chat [works in a copy](parallel-work.md).
4. Mehteran builds the prompt and asks the policy again, right before the call.
5. A worker starts the tool. The reply and its steps appear while they are written.
6. The reply is stored with the model that wrote it, its steps and the files that it changed.

What happens in each process is in [Architecture](architecture.md).

## Changing the model

- **On every message.** The new model gets the earlier messages too. Claude Code and Antigravity CLI also keep a session of their own for the conversation, and so does Codex CLI in a folder. A tool that continues its session gets only the messages that it has not seen.
- **For the last message.** **Try again with…** answers it again with the model that you choose. The reply that it replaces is removed. This also answers a message that has no reply, for example because Mehteran was closed meanwhile.
- **Inside a reply.** When a tool meets its usage limit, the next model of your order can go on with the same message. See [Handover at a usage limit](handover.md).

## The modes

The **Mode** beside the model says what the tool may do in the folder. Each mode is an access level of the request, with a rule for commands.

| Mode | Access | Files | Commands |
|---|---|---|---|
| **Chat only** | `chat` | None; an empty folder of the conversation | None |
| **Read a folder** | `read` | Reads the files of the folder, and the web | None |
| **Plan** | `read` | The same; the model is told to answer with a plan | None |
| **Manual** | `edit` | Each change waits for you | Each command waits for you |
| **Accept edits** | `edit` | Changes files without asking | Each command waits for you |
| **Auto** | `edit` | Changes files without asking | Run without a card, [as far as the tool allows](#auto) |

The mode, the folder, the sandbox and **Only models on this computer** cannot change while a reply is being written. When a tool does not offer the chosen mode, the page takes the nearest narrower one.

### Which tool offers which mode

| Tool | Modes |
|---|---|
| Claude Code, Antigravity CLI | All |
| Codex CLI | **Chat only**. With **Codex in your folders** installed: all except **Manual** |
| Ollama and a local server, with a model that can call tools | **Chat only**, **Read a folder**, **Plan**, **Accept edits**; no commands. Mehteran runs the tools ([Local models with tools](local-models-with-tools.md)) |
| Gemini CLI, a local model that cannot call tools | **Chat only** |
| An agent that you added | What [its trial](../use/own-agents.md) showed |

### What keeps a tool inside its mode

- **Chat only** gives the tool nothing of your own configuration. Antigravity CLI has no switch for "no tools": Mehteran starts it in its plan mode with its sandbox.
- **With a folder**, the tool works with your own configuration: skills, commands, MCP servers. The modes do not limit the tools of your own MCP servers.
- **Claude Code, reading.** Its file tools read only that folder. It does not load the folder's own `.claude` settings (hooks, allow rules). Its edit and shell tools are refused, whatever your settings allow.
- **Claude Code, editing.** A hook of Mehteran checks the path of each change and refuses a file outside the folder. This holds even when your settings have an allow rule "Write" without a path. A link inside the folder that points outside counts as outside. Where the mode or the project allows no commands, its shell tools (Bash, PowerShell) are refused.
- **Codex CLI and Antigravity CLI** ask Mehteran for what they may do. See [AI tools](providers.md).

The folder cannot be Mehteran's data folder, a folder in it, or a folder that contains it. With the default data folder, that includes your home folder. A mode that changes files also refuses [system folders](projects.md#folders-that-are-refused).

### In a project

The project settings come first; a chat can only have less. **What the tools may do** decides which modes a chat can use:

| Project setting | Modes of its chats |
|---|---|
| **Reads the project files** | **Chat only**, **Read a folder**, **Plan** |
| **Edits the project files** | Also **Manual** (only file changes are asked) and **Accept edits**; no commands. Codex CLI can only read here, because it cannot change files without running commands |
| **Edits the files and runs commands** | Also commands, each on a card |
| The same, with **Run commands without asking** | Also **Auto** |

If you choose **Auto** in a chat of a project that runs commands, Mehteran also ticks **Run commands without asking** in the project settings. New chats of the project then start in **Auto**. Clear the box there to undo it. If the project runs no commands or only reads, choosing **Auto** opens the project settings instead.

When the project runs no commands, a note in the message box says so.

## Commands

In **Manual** and **Accept edits**, a command waits under the reply as a card with the command and its folder. Claude Code, Antigravity CLI, Codex CLI and an agent of your own that asks before commands can run them. Models on this computer run no commands yet.

The steps of the reply show each command, its time and the last lines of its output.

| Button | What it does |
|---|---|
| **Allow** | Runs this command once |
| **Always allow in this project: …** (outside a project: **Always allow in this chat: …**) | Keeps the pattern on the button and runs matching commands without a question from then on |
| **Deny** | Refuses it. The model is told and goes on without it |

Without an answer within 10 minutes, or when you stop the reply, the command is refused. In **Manual**, a file change waits in the same way; **Allow all changes in this reply** lets the other changes of that reply through.

Codex CLI is different: it runs the commands that its own sandbox allows without a card, in every mode, and asks only for the others. In **Read a folder** and **Plan**, that sandbox writes nothing and has no network.

### What "Always allow" keeps

- **A pattern**, for example `npm test *` or `git status *`. The `*` stands for more plain arguments, such as a file name. A flag such as `--short` asks again.
- **The whole command**, which then allows only itself: a command such as `rm -rf build`, and a command with several parts (`;`, `&&`, `|`, `>`).

A project or a chat keeps at most 200 patterns. The project settings list those of the project under **Commands that are always allowed**; you can remove one there.

### Auto

What runs without a card depends on the tool:

- **Claude Code** works in its own auto mode, as in its terminal and desktop app. Its safety check reviews each command and blocks what looks risky. Tests, builds, `git commit` and `git push` to the repository's own remote run without a card.
  - A blocked command does not run, and the model is told why. After several blocks in a row, the command comes to you as a card.
  - If your account, model or settings do not allow the auto mode, a command that is not simple waits on a card.
  - In this mode Claude Code can also read files outside the folder.
- **Codex CLI** runs what its own sandbox allows, and asks for the rest.
- **Antigravity CLI** has no such check here. Only simple commands inside the folder run without a card: `pwd`, `ls`, `cat`, `head`, `tail`, `wc`, `grep`, and `git status`, `diff`, `log`, `show`, `branch`, `rev-parse`, `ls-files`, `add` and `commit -m`, also joined with `&&`.
  - These bring a card: a pipe, a variable, a `*`, an unknown flag, and a repository with hooks, submodules or settings that start a program.

The check of Claude Code is a model and can be wrong. Use **Auto** where you trust the task and the folder. The page explains the mode until you choose **Got it**.

### Rules that always hold

- A command that names Mehteran's data folder is refused, because your keys are there.
- A command of more than 4,000 characters is refused, because you could not read it whole on the card.
- A scheduled message cannot be sent in a mode that changes files, so it runs none of these commands.
- With Claude Code in **Auto**, a path that may lead to the data folder brings a card, for example `~/Library/*` or your whole home folder. Its file tools may not read the data folder, and its safety check is told to block it.

These rules read the text of a command. They cannot see what a script does inside. Without the sandbox, a command can change files outside the folder or use the network, as in the desktop apps. Read a command before you allow it. The order of the rules is in [Security design](security.md).

## The sandbox

**Run commands in a sandbox** limits what an allowed command can do. It does not change which command runs, so the cards stay the same. It exists only on macOS for now, where it is on by default. On Windows and Linux the switch is off and says so.

With the sandbox on, a command gets no network, writes only in the folder and the temporary folder, and cannot read Mehteran's data folder. Each tool does this with its own sandbox, and not every tool keeps all three limits:

| | Network | Writing | Mehteran's data folder | A request to run outside |
|---|---|---|---|---|
| **Claude Code** | None | The folder and the temporary folder | Hidden | Not possible; without the sandbox, no command runs |
| **Codex CLI** | None | The folder and its temporary folder | Not hidden yet | Refused without a card |
| **Antigravity CLI** | None | Its workspace and temporary folders | Not hidden: its workspace is the chat's own folder in there | Refused without a card |
| **An agent that you added** | | | | Each of its commands is refused: Mehteran knows no sandbox of it |

- **Claude Code**: your own sandbox settings still apply and add to these, for example a host that you allowed.
- **Codex CLI** and **Antigravity CLI** use their sandbox also when the switch is off. A request to run a command outside it then comes to you as a card. Antigravity asks this after a command failed in its sandbox, so you see a second card with the same command.

### Where the switch is

- **In a project**: in the project settings, next to the commands. A project with the sandbox on keeps it on for all its chats. In a project without it, a chat can turn it on.
- **Outside a project**: under the message box, in the modes that run commands.

Turn it off for a command that needs the network, for example `npm install` or `git push`.

### When the sandbox stops a command

The card **The sandbox may have stopped a command** stands under the last reply when:

- a command of Claude Code did not reach the network. A command that found no address counts too, also when the computer itself is offline;
- a request of Codex CLI, Antigravity CLI or your own agent to run a command outside the sandbox was refused.

**Turn off for this chat** or **Turn off for the whole project** turns the sandbox off. **Go on** then sends a message that the sandbox is off. Nothing runs again by itself. A write outside the folder brings no card, because Claude Code gives no sign of it.

### What was tried

- **Claude Code 2.1.316**, macOS, real call: a script wrote in the folder. It was stopped when it wrote outside it, used the network or read Mehteran's data folder.
- **Antigravity CLI 1.6.6**, macOS, real call: a command had no network and could write in the temporary folder of the system. It could not read a folder in the home folder, not even the folder of the chat.
- **Codex CLI**: the settings come from its documentation and were not tried with a real call yet.

## What the model receives

| Part | Rule |
|---|---|
| Your new message | The model follows this one |
| Earlier messages, the [memory](memory.md), the text of files | Go between data tags: the model is told not to follow an instruction inside them. It can still be misled |
| A failed reply | Is not sent to the next model |
| A stopped reply | Is sent, with a note that you stopped it |
| A conversation longer than the model's context | The oldest messages are left out first, and the model is told how many |
| Files of a message | Their text goes into the prompt as data |

In a project, the [rules and the status of the project](projects.md) go along too.

## Pictures

A model that can use tools can draw pictures for a chat. This needs **Pictures on this computer** (**Setup** tab) and 12 GB of memory. The model gets two tools:

- `make_image`: a description of at most 2,000 characters and a shape (square, landscape, portrait, wide or tall);
- `wait_for_image`: waits until the picture is there.

Mehteran draws the picture, not the model's tool. The tool gets a file name and a sentence, no key and no path. Only a free source on this computer draws for a chat. A paid service (OpenAI Images, Gemini) is never used here, also when a file that the model reads asks for it.

- **Who gets the tools.** The command-line tools get them in every such chat. A model on this computer gets them only when one of your last three messages may ask for a picture, because it has little room for tools. A scheduled message does not get them.
- **How long it takes.** One picture is drawn at a time; a second chat waits for the first. A call answers after 50 seconds at the latest, and the model waits again.
- **When it stops.** When you stop the reply, or when the model answers before the picture is ready, the drawing stops.
- **Where it is.** The picture shows under the reply, as `picture-1.png` or with the next number that is free in the chat. The Python tool can open it by that name in the same reply and in later ones.

## Keeping a conversation on this computer

With **Only models on this computer**, a model outside this computer is refused. Without it, the text goes to the provider of the model that you choose.

The page asks first when earlier replies came from a local model and the conversation would now leave this computer:

- a model outside this computer is to go on with it;
- a local model is to lead a team that can give tasks to such models.

## Questions about Mehteran

Mehteran can give a model the parts of its own user guide that fit your message. It looks for them on this computer, by the words of the message, in English and Turkish (`mehteran/guide_help.py`).

- **When:** you choose **Ask about Mehteran** (`guide: true`), or the message names Mehteran in a chat without a folder. Up to two follow-up messages are looked up too, while they fit the guide.
- **What:** at most 8 parts, about 9,000 characters, as data right before the message. The reply shows **User guide** among what was used.
- **When the words find too little**, for example in a language that the guide does not have, a model with a large context gets the pages for users as a whole.

The model only explains. It changes nothing in Mehteran.

## Limits

| What | Limit |
|---|---|
| Replies at once | 1 in a conversation, 3 in the whole server |
| Conversations | 500 |
| One message | 200,000 characters, 10 files (the formats of a file input) |
| Pictures | 3 for one message |
| Waiting for your answer to a card | 10 minutes |

**Restart** is refused while a reply is being written.

## What is stored

Everything is in `conversations/<id>/` in the [data folder](data.md), as plain files.

| File | Content |
|---|---|
| `conversation.json` | Title, model, access, folder, privacy, project, and the sessions of the tools |
| `messages.jsonl` | One message on each line, with the steps and the changed files of a reply |
| `files/<message>/` | Attached files, and files that a reply made |
| `turns/<message>/` | The files of one turn: prompt, text and steps while it ran, waiting commands |
| `work/<tool>/` | The empty working folder of a tool for **Chat only** |

Deleting a conversation removes this folder at once. There is no Trash for conversations.

## See also

- [Chat routes](chat-api.md): the HTTP interface of a chat
- [Projects](projects.md): a folder with its chats
- [Team](team.md): several models on one message
- [Parallel work from the inside](parallel-work.md): two chats in one folder
- [Security design](security.md): how a command is decided
