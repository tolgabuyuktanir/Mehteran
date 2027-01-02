# Hooks

A hook is a command that runs by itself at a moment of a chat, for example a formatter or the tests. Mehteran runs it, not the tool of the model. So it works the same with Claude, ChatGPT, Antigravity and the local models.

**In the architecture:** Orchestration ([the parts](architecture.md#the-parts)). **Code:** `mehteran/hooks.py`, `mehteran/chat.py`. **How to use it:** [The toolbox](../use/toolbox.md).

## When a hook runs

| Moment | When | What happens with the output |
|---|---|---|
| **Before each message** | Before the model gets your message | It goes to the model with your message, as data |
| **After files change** | The model changed files, in a chat whose mode may change files: Manual, Accept edits or Auto | Goes back to the model when the command fails and you chose this |
| **After each reply** | The reply is ready | The same |

Hooks do not run in scheduled messages, and not for a team with a plan. A plugin's hook does not run in a chat with "Only models on this computer", because it could send the text out.

## Make a hook

Open **Setup** → **Hooks**. Write your own, or start from one of the ten ready hooks of Mehteran: format code (Prettier, Ruff, gofmt, rustfmt), check it (Ruff, TypeScript), run the tests (npm, pytest), and give the model the state or the latest commits of Git.

| Field | Meaning |
|---|---|
| **Name** | For the list and the reply |
| **When** | One of the three moments |
| **Command** | One line. `{files}` stands for the changed files, only with "After files change". It must stand alone, outside quotation marks |
| **Only for these files** | Patterns such as `*.py *.pyi`, only with "After files change". Empty means all files |
| **Where** | All chats, or one project |
| **When the command fails, the model corrects its work** | For tests and checks. Not with "Before each message" |

You can also ask in a chat: "Make a hook that formats my Python files". The model writes a draft, and a card under its reply lets you read, change, save and allow it.

## Off until you allow it

A new hook is off. Before it is switched on, a window shows the whole command, when it runs and what it can do. **Allow and switch on** is your yes to exactly this command.

Mehteran remembers what you allowed. When the command, the moment, the files or the plugin's program change, the hook is off again and asks anew. The box **Runs by itself** switches it off.

## What a hook may do

A hook is a program with your rights. It can read, change, delete and send out your files. There is no sandbox.

A hook that uses files of the project can also run what a model or somebody else wrote there: the tests, but also the settings of Git or Prettier, which can name programs. When you also open folders that you do not trust, limit the hook to one project under **Where**.

### What it receives

- **Its folder:** the folder of the chat. In a chat without a folder it is an empty one in Mehteran's data folder.
- **Its environment:** no API key from Mehteran's environment.
- **Its standard input:** one JSON object.

| Field | Value |
|---|---|
| `session_id`, `cwd` | The id of the chat, and the folder |
| `hook_event_name` | `UserPromptSubmit`, `PostToolUse` or `Stop`; for a plugin also `SessionStart` |
| `prompt` | Your message, before it goes to the model |
| `files` | The changed files, with "After files change" |
| `last_assistant_message` | The text of the reply, with "After each reply" |

## The model corrects its work

With **When the command fails, the model corrects its work**, a failed check goes back to the model:

1. The command ends with an error, or takes too long.
2. The model gets the command, its output and the exit code.
3. It corrects what comes from its work, or says what you have to do.
4. The hooks run again.

This happens at most three times in one reply. Each time is one more model call. When the model cannot go on, for example because of a limit, the reply stays and says so.

## What you see

Under the reply, **Hooks** lists what ran, with the result and the output. **Stop** also ends a hook. **Undo** also takes back what a hook changed in the files of the folder.

## Hooks of a plugin

A plugin for Claude Code or Codex can bring hooks. The window of the plugin shows them. They stay off after the installation. You allow each one under **Setup** → **Hooks**, where you can read the files it uses.

| Event of the plugin | Moment in Mehteran |
|---|---|
| `SessionStart` | Before the first message of a chat |
| `UserPromptSubmit` | Before each message |
| `PostToolUse` | After files change; once for each changed file, at most 20 |
| `Stop` | After each reply |

The other events belong to steps that only one tool has. The page names them as left out.

What your own hook prints is only data for the model. What a plugin's hook says is an instruction that the models follow, like the skills of the plugin. A plugin's hook can also refuse a message.

## Limits

| What | Limit |
|---|---|
| Hooks of your own | 50 |
| The command | One line of 2,000 characters, without hidden characters |
| One run | 5 minutes; a plugin sets its own time, at most 10 minutes |
| Output for the model | 10,000 characters: the start and the end |
| Output under the reply | 4,000 characters |

On macOS and Linux the command runs in `bash`, and what it leaves running is ended. On Windows it runs in `cmd`, and a program that it leaves in the background can go on there.

The hooks and what you allowed are in `configurations/hooks.json` in the data folder.

## See also

- [Plugins](plugins.md)
- [Undo of file changes](undo.md)
- [Security design](security.md)
