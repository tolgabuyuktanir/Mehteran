# Chat

In the **Chat** tab you talk with every model in one conversation: Claude Code, Codex, Antigravity CLI and the models on this computer. Mehteran writes no answer itself. It gives your message to the model that you choose, shows the reply while it is written, and keeps the conversation on this computer.

![The Chat tab: Claude Code answers with a table of promises and deadlines, then Codex CLI gives a second opinion in the same conversation](../../assets/readme/en-chat.jpg)
*Claude Code answers with a table and suggests a fact for the memory. The next message goes to Codex CLI, which gets Claude's reply too and gives a second opinion.*

## Start a chat

1. Open the **Chat** tab. The list of your chats is on the left, the messages are beside it, and the message field is below.
2. Choose the model in the message field. **Automatic** takes the first model of [your order](usage-limits.md) that can do the work.
3. Choose the **Mode**: what the model may do in a folder. See [the modes](#what-the-model-may-do-the-mode).
4. Write your message and choose **Send**. Each reply shows the model that wrote it.

A chat can also work in a folder on your disk. When several chats belong to one folder, make a [project](projects.md). To let several models work on one message, turn on [Team](team.md).

## Change the model

You can choose another model for any message. Mehteran keeps the conversation itself, so the new model gets the earlier messages too.

- **Ask again.** **Try again with…** under the last message answers it again with the model that you choose. The new reply takes the place of the old one.
- **At a usage limit.** With **Automatic**, the next model of your order goes on with the reply, and a line above the reply says so. A model that you chose by name is not replaced. See [Usage limits](usage-limits.md#in-a-chat-and-in-a-team).

## Write while a reply is written

- **The queue.** **Send** puts your message in a queue above the field. When the reply ends, the waiting messages go together as one message. A message with another model or other settings goes on its own.
- **Change your mind.** You can take a message out of the queue. **Try again** and **Edit** wait in the queue too.
- **Limits of the queue.** It waits while another chat is open. It is lost when you reload the page.
- **Add to the reply.** With Claude Code, **Add to this reply** gives plain text to the reply that is being written.

## Files, pictures and memory

- **Files.** A message takes up to 10 files. Their text goes to the model with the message.
- **Pictures.** Ask for a picture. The model makes it with **Pictures on this computer** (install it in the **Setup** tab) or with [a model of your own](own-models.md) in ComfyUI. It costs nothing, and the picture is drawn on your computer.
- **Limits of pictures.** A picture takes a minute or more and shows under the reply. One message gets at most 3. A scheduled message makes none.
- **Memory.** Every model gets the facts about you that you saved, at most 200. You add a fact, or a model suggests one under its reply and you choose **Save**. See [The shared memory](memory.md).
- **Connections, skills, plugins and hooks.** You add them once for every model. See [The toolbox](toolbox.md).

## Commands with /

Type `/` in the message field to see the list.

| Command | What it does |
|---|---|
| `/compact` | Summarizes the conversation. From then on, the models get the summary instead of the earlier messages. |
| `/clear` | Starts a new chat. |
| `/plan`, `/manual`, `/accept`, `/auto` | Switch the mode. `/mode plan` does the same. |
| `/status` | Brings `docs/status.md` of the project up to date. Only in a project. |
| `/help` | Lists the commands. |

## What the model may do: the mode

The **Mode** next to the model is your decision about the folder. No model, and no model that takes over, gets more than you chose.

| Mode | What the tool does |
|---|---|
| **Chat only** | No tools and no folder. |
| **Read a folder** | Reads the folder and changes nothing. |
| **Plan** | Reads the folder and answers with a plan. It changes nothing and runs no command. |
| **Manual** | Each file change and each command waits until you allow it. |
| **Accept edits** | Changes files without asking. Each command waits until you allow it. |
| **Auto** | Changes files and runs commands without asking. |

In **Auto**, each tool has its own brake. Claude Code blocks what its own check finds risky. Codex asks before a command leaves its sandbox. Antigravity CLI asks for all but simple commands.

In a project, the project settings come first: a chat can be given less than its project, not more.

Not every tool offers every mode:

| Tool | Modes |
|---|---|
| Claude Code, Antigravity CLI | All |
| Codex CLI | All but **Manual**, after you install **Codex in your folders** in the **Setup** tab |
| A local model that can call tools (marked **tools** in Setup, for example `qwen3`) | Reads and changes files; runs no commands |
| Gemini CLI, a local model without tools | **Chat only** |

### Allow a command

A command that needs your answer waits on a card under the reply. The card shows the command and its folder.

- **Allow** runs it once.
- **Always allow in this project** (outside a project: **in this chat**) keeps it for later.
- **Deny** refuses it. The model goes on without it. Without an answer, the command is refused after 10 minutes.

Read a command before you allow it. Without the sandbox, it can change files outside the folder or use the network.

### The sandbox for commands

**Run commands in a sandbox** is on by default on macOS. Commands then get no network, and they can write only in the folder. You find the switch under the message field, and for a project in its settings. Windows and Linux have no sandbox yet.

- **Turn it off for a command that needs the network**, for example `npm install` or `git push`.
- **When the sandbox stops a command**, a card under the reply says so. **Turn off for this chat** (or **Turn off for the whole project**) turns it off. Then **Go on** asks the model to continue. Turn it off only if you trust what the commands do.

| Tool | What the sandbox does |
|---|---|
| Claude Code | No network, writes only in the folder, and Mehteran's data folder is hidden |
| Codex CLI | No network, writes only in the folder; a request to run a command outside is refused |
| Antigravity CLI | The same as Codex, but a command often cannot even read your folder. Turn the sandbox off when Antigravity should run commands. |

### See and undo what changed

- **The steps.** While the tool works, the current step shows under the reply: the tool, a short description and the time. Click the tool names there to see the last steps. Each command shows its time and the last lines of its output.
- **Undo.** Before each message that may change files, Mehteran keeps the state of the folder. Under the reply you see the changed files and lines. **Undo** puts them back as they were before that message, and **Do it again** brings the changes back.
- **Limits of the undo.** Files over 50 MB and folders such as `.git` and `node_modules` are not kept. The rules are in [Undo of file changes](../reference/undo.md).

## Two chats in one folder

Two chats can change files in the same folder at the same time.

1. The second chat works in a copy of the folder. A line above the reply says so.
2. When its reply ends, its changes come into the folder.
3. When both chats changed the same lines, the folder keeps the first change. The reply shows the other change and keeps its version of the file.

- **Commits.** The copy has no git. A commit has to wait until the other chat has ended.
- **Sometimes the message waits instead**, for example in the **Manual** mode or in a very large folder.
- **Changes of other chats.** When another chat changed files, the model is told their names and reads them again. It is never told what was said in the other chat.

The details are in [Parallel work](../reference/parallel-work.md#a-second-chat-in-the-same-folder).

## What leaves your computer

Your message, its files and the conversation go to the service of the model that you choose, and to no Mehteran server. A model on this computer sends nothing out.

- **Only models on this computer**, in the list of models, keeps the whole chat here. Only local models can then be chosen.
- **Mehteran asks first** before a conversation that a local model answered goes on with a model outside this computer. It also asks when a local model is to lead a team that can give tasks to such models.

## Scheduled messages

The clock in the message field sends the message to this chat later: on certain days at a time, every few hours, or once.

- Messages are sent only while Mehteran is open.
- A scheduled message uses a subscription only if you allowed that in the **Setup** tab. See [Subscriptions and the providers' terms](../start/provider-terms.md).
- It cannot change files, takes no files and saves no facts. Claude Code fetches no web pages for it.
- Its schedule is in the **Runs** tab, in the group **Scheduled**.

## Ask about Mehteran

Ask your questions about Mehteran in the chat. When your message names Mehteran, or you choose **Ask about Mehteran** under an empty chat, the model gets the fitting parts of this guide and answers from them. **User guide** then shows under the reply. This works with every model, also with a local one and without the internet.

In a project the name alone does not count, because it may be the name of your code. Use the button in the guide there.

## Sound and voice typing

- **Sound.** When a reply is ready, you hear a short call of drum and cymbals, also while you are on another tab of Mehteran. A reply that you stop makes no sound. **Sound when a reply is ready** in the **+** menu turns it off in this browser.
- **Voice typing on macOS.** Switch **Dictation** on in System Settings, Keyboard. Then press the microphone key.
- **Voice typing on Windows 11.** Press Windows + H.

Mehteran has no microphone button of its own.

## Delete a chat

**Delete** removes a chat, its files and its scheduled messages at once. Chats have no Trash. **Delete old runs…** and the storage limit do not cover them.

## See also

- [Chat in the reference](../reference/chat.md): each mode and the rules for commands
- [Projects](projects.md)
- [Team](team.md)
- [Scheduled messages](../reference/scheduled-messages.md)
