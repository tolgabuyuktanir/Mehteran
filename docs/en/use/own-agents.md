# Your own agents (ACP)

An AI tool that speaks the [Agent Client Protocol](https://agentclientprotocol.com) (ACP) can work in Mehteran, also when Mehteran does not know it. You add it with the command that starts it. You do not write code.

After you add the agent and try it:

- You can choose it in a chat.
- A workflow step can use it as its model, together with your other models and with [your own ComfyUI models](own-models.md).

## Before you start

An agent is a program that runs on your computer with your rights. It can read your files and use the internet. Mehteran answers the agent's questions, but cannot lock the program in. Add only a program that you trust.

Mehteran does not know where the agent sends your text or what it costs. For this reason it works only where you choose it by name:

| Where | Does the agent work there? |
|---|---|
| a chat or a workflow step that names it | yes, after the trial |
| **Automatic** model choice | no |
| a task from another model, or a team | no |
| **Only models on this computer** | no |
| scheduled and batch runs | only after the trial, and when you allow subscriptions for these runs (Setup → **Order and permissions** → **Scheduled and batch runs**) |

## Add an agent

1. Install the tool, and sign in to it in a terminal.
2. Find the command that starts the tool as an ACP agent. The documentation of the tool names it, for example `opencode acp`.
3. In Mehteran, open **Setup → AI accounts → Your own agents**, and choose **Add an agent**.
4. Give a name and the command. Do not write a key or a password into the command: Mehteran refuses a command that has something that looks like a key.
5. Choose **Add an agent**.

## Try the agent

A new agent is "not tried yet", and it works nowhere until you try it.

1. Choose **Try it** in its row. Mehteran shows the whole command.
2. If you trust the program, choose **Start and try it**. Nothing starts before this.

The trial sends three short messages to the agent in an empty folder. It uses your account with that tool. You can stop it. Mehteran looks at three things:

1. Does the agent answer?
2. Does it ask before it changes a file?
3. Does it ask before it runs a command?

Mehteran refuses both questions of the agent, so nothing is changed. The result decides what the agent may do:

| What the trial saw | What you can choose in a chat |
|---|---|
| it asked before the file and before the command | a folder to read or edit, and commands |
| it asked only before the file | a folder to read or edit, without commands |
| it did not ask before the file | **Chat only** |

On macOS a chat runs commands in a sandbox, and this sandbox does not work with your own agents. While **Run commands in a sandbox** is on, Mehteran refuses each command of such an agent. If you want the agent to run commands, switch it off for that chat or project. The commands then run with your rights.

A trial shows how the agent behaved once. It does not prove that the agent is safe. A setting of the tool, or a settings file in your project, can let the agent work without a question. When Mehteran sees that an agent changed a file or ran a command without a question, it stops the agent, and the agent counts as "not tried" again. The change is made by then: look at your folder.

The agent counts as "not tried" again when you change its name or command, or when the tool has another version. Mehteran checks the version before it sends your text. After an update of the tool, try the agent again. Some tools do not tell their version: Mehteran cannot notice an update of such a tool.

## What such an agent cannot do

- You cannot choose its model or its thinking level in Mehteran. The agent uses the model that is set in the tool itself.
- It does not get your connections, plugins or Mehteran's own tools, such as **Pictures on this computer**.
- It does not get the variables of your environment whose names say that they hold a key, a token, a password or credentials, nor those with an address that has a sign-in in it. Sign in with the tool itself.
- It cannot run a command when its question has parts that Mehteran does not know. Mehteran refuses such a question, because it could not show you the whole command.

## The list

- **In use**: switch an agent off without removing it.
- **Edit**: change the name or the command.
- **Remove**: Mehteran asks first. A workflow or a chat that names the agent then does not start. The program stays installed.

## When it does not work

| Message | What to do |
|---|---|
| the agent asks you to sign in | Start the tool in a terminal, sign in there, and try again. |
| the agent did not answer | Check that the command starts an ACP agent. Many tools need a word such as `acp` or `--acp`. |
| the agent does not speak version 1 of the protocol | Update the tool. |
| the agent has another version than the one you tried | Try it again in Setup. |
| the agent changed a file or ran a command without asking | Look at what it changed, and at the settings of the tool and of the project. Then try it again in Setup. |

For the file behind an agent, see [Workflow file reference](../reference/workflow-file.md).
