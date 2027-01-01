# Chat

The **Chat** tab holds your conversations with the models: the list on the left, the messages, and the message field below. Claude Code, Codex, Antigravity CLI and the models on this computer work in the same conversation. A reply appears as it is written, and each reply shows the model that wrote it. Conversations are kept on this computer.

![The Chat tab: Claude Code answers with a table of promises and deadlines, then Codex CLI gives a second opinion in the same conversation](../../assets/readme/en-chat.jpg)
*Claude Code answers with a table and suggests a fact for the memory. The next message goes to Codex CLI, which gets Claude's reply too and gives a second opinion.*

A chat can also work in a folder on your disk. For that, make a [project](projects.md). For connections, skills, plugins and hooks, see [The toolbox](toolbox.md). To let several models work on one message, see [Team](team.md).

## Write and send

- **Change the model on any message.** Mehteran keeps the conversation itself, so the new model gets the earlier messages too. **Try again with…** under the last message answers it again with the model you choose.
- **A usage limit does not end the work.** With an automatic choice, the next model of your order goes on from there, and a line over the reply says so. [Details](usage-limits.md#in-a-chat-and-in-a-team).
- **Write while a reply is written.** **Send** puts the message in a queue above the field; when the reply ends, the waiting messages go together as one message. A message with another model or other settings goes on its own. You can take a message out of the queue. The queue waits while another chat is open, and it is lost when you reload the page. **Try again** and **Edit** wait in the same way.
- **Two chats in one folder.** Two chats can change files in the same folder at the same time. The second one works in a copy, and its changes come into the folder when its reply ends. A line above the reply says so. When both changed the same lines, the folder keeps the first change; the reply shows the other one and keeps its version of the file. A commit has to wait until the other chat has ended, because the copy has no git. In some cases the message waits in the queue instead, for example in the "Manual" mode or in a very large folder. [Details](../reference/parallel-work.md#a-second-chat-in-the-same-folder).
- **Chats that share a folder hear of each other.** When another chat changed files in the folder, the model is told which ones, so that it reads them again. The reply then shows **Changes of other chats**. Only file names are given, never what was said in the other chat.
- With Claude Code, **Add to this reply** gives plain text to the reply that is being written.
- **Commands with `/`**: type `/` in the message field to see the list. `/compact` summarizes the conversation: from there on, the models get the summary instead of the earlier messages. `/clear` starts a new chat. `/plan`, `/manual`, `/accept` and `/auto` switch the mode (see below), and so does `/mode plan`. In a project, `/status` brings `docs/status.md` up to date. `/help` lists the commands.
- **Files**: a message takes up to 10 files. Their text goes to the model with the message.
- **Pictures**: ask for a picture, and the model makes it with **Pictures on this computer** (install it on the Setup tab), or with [a model of your own](own-models.md) in ComfyUI. The picture is drawn on your computer: it costs nothing and nothing leaves the computer. It takes a minute or more, and it shows under the reply. One message gets at most 3 pictures. A scheduled message makes no pictures.
- **Memory**: facts about you and your preferences that every model receives (at most 200, one line each). You add them, or a model suggests one under its reply and you choose **Save**. See [The shared memory](memory.md).
- **Sound**: when a reply is ready, you hear a short mehter call, a davul (drum) and a zil (cymbals), also while you are on another tab of Mehteran. A reply that you stop makes no sound. **Sound when a reply is ready** in the **+** menu turns it off; this browser remembers the choice.
- **Voice typing**: use the dictation of your operating system; it writes into the message field. macOS: switch **Dictation** on in System Settings, Keyboard, then press the microphone key. Windows 11: press Windows + H. Mehteran has no microphone button, and the command-line tools give no voice typing that Mehteran can use.

## What the model may do: the mode

The **Mode** next to the model says what the tool may do in the folder:

| Mode | What the tool does |
|---|---|
| **Chat only** | No tools and no folder. |
| **Read a folder** | Reads the folder and changes nothing. |
| **Plan** | Reads the folder and answers with a plan. It changes nothing and runs no command. |
| **Manual** | Each file change and each command waits until you allow it. |
| **Accept edits** | Changes files without asking. Each command waits until you allow it. |
| **Auto** | Changes files and runs commands without asking. Claude Code blocks what its own check finds risky; Codex asks outside its sandbox, Antigravity for all but simple commands. |

- **A command waits on a card** under the reply, with the command and its folder. **Allow** runs it once. **Always allow in this project** keeps it for later. **Deny** refuses it, and the model goes on without it. Read a command before you allow it: without the sandbox it can change files outside the folder or use the network, as in the desktop apps.
- **Run commands in a sandbox** (macOS; on by default): commands get no network and can write only in the folder, and Mehteran's data folder is hidden from them. Turn it off for a command that needs the network, for example `npm install`. You find it under the message box (in a project: in the project settings, next to the commands). Claude Code keeps all three limits. Codex keeps the first two; with the sandbox on, its requests to run a command outside its sandbox are refused. The same holds for Antigravity CLI; in its sandbox a command often cannot even read your folder, so turn the sandbox off when Antigravity should run commands. On Windows and Linux there is no sandbox yet. Details: [full reference](../reference/chat.md).
- **When the sandbox stops a command**, a card under the reply says so. **Turn off for this chat** (in a project that has it on: **Turn off for the whole project**) turns the sandbox off, then **Go on** asks the model to continue. Turn it off only if you trust what the commands do.
- **Not every tool offers every mode.** Claude Code and Antigravity CLI offer all of them. Codex CLI offers them after you install **Codex in your folders** on the Setup tab, but not **Manual**. A local model that can call tools (marked **tools** on the Setup tab, for example `qwen3`) reads and changes files, and runs no commands. Gemini CLI offers only **Chat only**.
- **In a project, the project settings come first.** A chat can be given less than its project, not more.
- **You see what the tool does.** While it works, the step that runs shows under the reply: the tool, a short description and the time. Click the tool names there to open the list of the last steps. Each command shows with its time and the last lines of its output.
- **Undo**: before each message that may change files, Mehteran keeps the state of the folder. Under the reply you see the changed files and lines; **Undo** puts them back as they were before that message, and **Do it again** brings the changes back. Files over 50 MB and folders such as `.git` and `node_modules` are not kept.

The details of each mode and of the command rules are in the [full reference](../reference/chat.md).

## Privacy and more

- **Only models on this computer** keeps a conversation local. Before a conversation that a local model answered continues with a model outside this computer, the page asks first. It asks the same when a local model is to lead a team that can give tasks to such models.
- **Questions about Mehteran**: ask them here. When a message names Mehteran, or you choose **Ask about Mehteran** under an empty chat, the model gets the parts of this guide that fit and answers from them. Under the reply you see **User guide**. This works with every model, also with a local one and without the internet. In a project, use the button in the guide: there the name alone does not count.
- **Scheduled messages**: the clock in the message field sends the message to the conversation on days at a time, every few hours, or once. Messages are sent only while Mehteran is open. A scheduled message follows the same rule as a scheduled run (see [Subscriptions and the providers' terms](../start/provider-terms.md)): it uses a subscription only when you allowed that on the Setup tab. It cannot change files, takes no files and saves no facts, and Claude Code does not fetch web pages for it. Its schedule is on the Runs tab, in the **Scheduled** group.

**Delete** removes a conversation and its scheduled messages at once. There is no Trash for conversations, and **Delete old runs…** and the storage limit do not cover them. The details are in the [full reference](../reference/chat.md).
