# Local models with tools

Ollama and a local server have no file tools of their own. Mehteran runs the tools for them, so that a model on this computer can work in a folder and use your connections.

**In the architecture:** Adapter, Worker ([the parts](architecture.md#the-parts)). **Code:** `mehteran/local_agent.py`, `mehteran/folder_tools.py`. **How to use it:** [Local models and tools](../use/local-models.md).

## How a turn works

1. The model gets your message, the names of files in the folder, and the list of its tools.
2. It asks for a tool.
3. Mehteran checks the call, does it, and gives the result back.
4. Steps 2 and 3 repeat until the model answers without asking for a tool.

All of this happens in the worker, so "Stop" works as for the other tools.

## What the model can do

| Mode of the chat | Tools |
|---|---|
| **Read a folder**, **Plan** | List the files, search them for a text, and read them: text files, documents (PDF, Word, Excel, PowerPoint, EPUB, `.odt`, `.rtf`) and the text in pictures |
| **Accept edits** | The same, and change one place in a text file, or write a whole text file |
| With connections | The tools of your connections, with the same limits as for the other tools |

The model cannot delete or move a file, and it runs no command on your computer. Some documents need a [local tool](local-tools.md), for example Tesseract for scanned pages.

When the sandbox for [Python code](python-steps.md) is installed, the model can also run Python code there. As for other models, the chat and the project decide whether it gets the tools of the [project](projects.md), skills, tasks of a [team](team.md) and [pictures](chat.md#pictures).

## Which models can use tools

The model must be able to call tools. Setup → **Local models** marks such a model with "tools", for example `qwen3` or `gpt-oss`. A model without the mark, for example `gemma3`, only chats, and the page says so.

A model of a local server is not checked before the call.

## What Mehteran checks

- **The path.** A path outside the folder is refused, also through a link.
- **The undo.** A change in `.git`, `node_modules`, a virtual environment or a cache is refused, because it could not be undone.
- **A whole file.** An existing file is replaced as a whole only after the model has read all of it.

The changes of a reply are listed under it, with **Undo**.

## Connections and privacy

What the model looks up with a connection goes to that service. So the model then does not get the facts of the memory that are kept for local models only. **Only models on this computer** switches the connections off.

## Limits

| What | Limit |
|---|---|
| Steps with tools in one turn | 25. The same call three times also ends the tools; the model then answers with what it has |
| Context with Ollama | At least 16,384 tokens, when the model and the memory allow it. `num_ctx` in the settings wins |
| Context with a local server | Mehteran counts on 8,192 tokens |
| Descriptions of the tools | A quarter of the context. When the connections have more tools, the model gets those that fit the message, and `find_tools`, which finds the others |
| One result of a tool | A fifth of the context; the rest is left out |
| One list, one search | 300 files; 60 lines |
| A text file | 5 MB |

When the context gets full, the oldest results are left out first. The model can call the tool again.

## Check the work of a small model

A small model makes mistakes. Look at the list of changed files, not only at the text of the reply.

In a trial on December 27, 2026 the tasks were to read, change and make a file, and to use three connections:

| Model | Result |
|---|---|
| `qwen3:8b` | Did all seven tasks |
| `qwen2.5:7b` | Read files well. It did not always make the change it was asked for, and once it wrote made-up content |

## See also

- [Local models and local tools](local-tools.md): installing Ollama and models
- [AI tools](providers.md): the adapters of Ollama and of a local server
- [Connections](connections.md) and [Undo](undo.md)
