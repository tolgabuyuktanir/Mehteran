# Privacy and security

Mehteran runs on your computer and has no server of its own. Text leaves the computer only for a model or a service that you chose. What a model may do is decided by rules in Mehteran, not by the model.

## What leaves your computer

| What | When | To whom |
|---|---|---|
| The text of a chat or of a step | When a model outside this computer answers | The provider of that model |
| What a model asks a connection | When the model uses the connection | That service |
| The description of a picture or the text of a narration | When a step uses OpenAI, Gemini or ElevenLabs | That service |
| The address of a web page | When a workflow reads the page | That site |
| The words of a search for connections | When you search in the public registry | The public MCP registry |
| The problem report | When you share it yourself | GitHub |

In a chat, a model outside this computer can get:

- your message, the earlier messages and the text of attachments,
- the parts found in the shared memory and in project documents,
- the files that it reads in the folder you gave.

### Keep everything on this computer

Turn on **Only models on this computer**, in a chat or in the options of a run. A model outside this computer is then refused. The rule is checked when the work is accepted, and again right before each call.

## What a model may do

### In a workflow

A model call runs in an empty temporary folder, and the tool is asked to use no tools of its own. The text of your document stands between data tags and is marked as data, so that the model does not take it for an instruction. Steps with a connection only read from it, after you allowed it for this workflow.

One kind of step can act on a website: a [Browser agent](../reference/browser-agent.md) step. It opens only the sites that you list, and it can fill in a form only after an approval.

### In a chat

You choose the **Mode**. In a project, a chat can get less than the project allows, not more.

- **Chat only** works in the chat's own empty folder.
- **Read a folder** and **Plan** read the folder that you give, with your own configuration of the tool. They change nothing.
- **Manual**, **Accept edits** and **Auto** can change files and run commands in it. **Undo** takes back the changes of files.

A task that one model gives to another never gets more rights than your message had. All modes are on the page [Chat](../use/chat.md#what-the-model-may-do-the-mode).

### Commands

- **The card:** a command waits on a card until you allow it. In **Auto**, commands also run without a card. Codex runs what its own sandbox allows without a card, in every mode that works in a folder.
- **The sandbox:** on macOS, commands have no network and can write only in the folder. It is on by default. On Windows and Linux there is no sandbox yet.
- **Your keys:** a command that names Mehteran's data folder is refused.

## Programs that you add

An agent, a plugin that starts a program, and a hook run with your rights. Add only what you trust. A hook stays off until you have seen its whole command and allowed it. See [Your own agents](../use/own-agents.md) and [The toolbox](../use/toolbox.md).

## Who can reach Mehteran

- **Only this computer:** the interface listens only on `127.0.0.1`.
- **No other web site:** each start creates a new session key that every request must carry. So other web sites cannot send commands to Mehteran.
- **No code from a result:** the page shows results as text and never runs code that stands in them. A strict Content-Security-Policy blocks such code as well.

## Files, addresses and logs

- **Saving results to a folder** never writes into a system folder or over an existing file. Deleting a run removes only the folder of that run.
- **A web address in a workflow** must be public. Addresses of this computer and of the local network are refused, also after a redirect.
- **Logs** mask obvious secrets, for example `sk-…`, `Bearer …`, and keys of Google and GitHub.

## See also

- [Where your data is](your-data.md)
- [Subscriptions and the providers' terms](../start/provider-terms.md)
- [Security design](../reference/security.md): the technical side
