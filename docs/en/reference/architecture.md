# Architecture

How Mehteran carries out a request, and where each rule is. The decision behind it, in Turkish, is [0003](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0003-orchestrator-architecture.md).

A request goes down through these layers. Each one answers a single question, and its code is in one place.

![A request goes down through orchestration, resolver, policy and adapter to a result; resolver and policy give a reason for what they leave out](../../assets/figures/request-path-en.svg)
*The way of a request. Each box has the file that holds its code.*

## The parts

- **Request** (`request.py`). Its limits do not change: privacy, folder access, paid parts, time. Work that is given on, such as a task of a team, gets its request from `narrow()`, which can only take rights away.
- **Cards** (`cards.py`, `agents.py`). An agent, a model or a capability is described by one card: where it runs, what it costs, whether it was tried. An unknown value is read in the strictest way.
- **Resolver** (`resolver.py`). It gives the parts that can be used, in the order of the user, and a reason for each of the others. It scores nothing and calls no model.
- **Policy** (`policy.py`). One function, `check()`, decides on privacy, cost, trust and access. It is asked when the work is accepted, and again right before it runs.
- **Adapters** (`providers/`). Each command-line tool has one adapter: how it is started, how its output is read, and what it can do. `providers/acp.py` speaks the Agent Client Protocol.
- **Guards**. `providers/folder_guard.py` keeps file tools inside the folder. `providers/command_guard.py` decides on commands or asks the user. The tool's own sandbox limits what an allowed command can do.
- **Worker** (`worker.py`). Each model call is a process of its own, so that it can be stopped. Its output is written to files that the page reads while it runs.

## One message from start to end

![The page, the server, the worker, the tool and the tool server are separate processes; they meet in the files of the data folder](../../assets/figures/processes-en.svg)
*The processes and the files between them. The blue dots are the way of a prompt, the green ones the way back of the answer.*

This is the way of a chat message that may change files:

1. **The page sends the message** (`POST /api/chat/<id>/messages`). The server checks the session key, the model and the rights of the chat. A message that may not go to this model is refused here, and the chat does not change.
2. **The server stores the message** in `messages.jsonl` and starts one thread for the turn. A chat has one turn at a time, and the server has at most three.
3. **It keeps the state of the folder** for the undo, or makes a copy when another chat works there (see [Parallel work from the inside](parallel-work.md)).
4. **It builds the prompt**: the facts of the memory, the earlier messages that the tool's own session has not seen, and the new message. What comes from files or from earlier replies stands between data tags, so that a model does not take it for an instruction.
5. **It waits for a place.** Each tool has a limit for calls at once. Then `policy.check()` is asked again, because a setting may have changed meanwhile.
6. **It starts a worker**, `python -m mehteran.worker <job.json>`, in a process group of its own. The environment has no API key that would bill an account, unless you allowed it.
7. **The worker starts the tool** through the adapter and gives it the prompt on stdin. It writes the text to `stream.txt` as it arrives, and the steps of the tool to `result.json`.
8. **The page asks for news every 150 ms** and says how many bytes it has. So it gets only the new part, and a page that was loaded again gets the text from the start.
9. **A command waits for an answer** when the rules do not decide it (see [Security design](security.md)). The question and the answer are small files in the folder of the turn.
10. **The tool ends, then the worker.** The server compares the folder with step 3, closes the undo entry and adds the reply with its list of files to `messages.jsonl`.

"Stop" ends the whole process group: the worker, the tool, and what the tool started in that group. What was written until then stays as a stopped reply.

### How the processes talk

| From, to | How | Why |
|---|---|---|
| Page, server | HTTP on `127.0.0.1` with the session key | Another website cannot send requests |
| Server, worker | Files in the folder of the turn or of the step | Nothing is lost when one of them ends; a person can read them |
| Worker, tool | stdin and stdout, in the tool's own JSON format where it has one | The official program, without changes |
| Tool, Mehteran's tools | MCP over stdio (`tool_server.py`), started by the tool | No port and no token that another program could use |
| Tool server, server | `<n>.request.json` and `<n>.reply.json` in the folder of the turn | The limits of a task are checked in the server, not in the process of the model |
| Worker, local model | HTTP on this computer, for example to Ollama | The call is in the worker too, so "Stop" works in the same way |

A file that another process reads is written under a temporary name and then moved into place. So a reader never sees half a file. Texts that only grow, such as `stream.txt`, are read from the last position.

## Where the state is

Each kind of state has one place. All of it is in the [data folder](data.md), except the files of your projects.

| State | Place | Written by | After a crash |
|---|---|---|---|
| Messages of a chat | `conversations/<id>/messages.jsonl` | The server; it adds lines. A retry writes the file anew, through a temporary one | All complete messages are there |
| A reply while it is written | `conversations/<id>/turns/<n>/` | The worker | Not read again, except for a turn in a copy: `copy.json` and the text written so far become a stopped reply |
| Runs and steps | `databases/mehteran.sqlite3` (WAL) | The server | The last stored state; "Resume" goes on from it |
| Outputs of steps | `executions/<run>/nodes/<step>/` | The engine and the worker | Finished steps are kept |
| Who drives a run | `executions/<run>/.lock` | The operating system | The lock goes with its process |
| Undo | `checkpoints/<folder>/` | The server, under the lock of the folder | An open entry is closed at the next use |
| A copy of a second chat | `chat-copies-…` beside the data folder | The tool | Its changes come in at the next start |
| Facts of the memory | `configurations/memory.json` | The server | The old or the new list, never half of one |

The database holds only what a run needs to go on. Chats are plain text files: you can read, copy and search them without Mehteran.

## When something ends too early

| What ends | What you see | What goes on |
|---|---|---|
| The page | Nothing is lost | The reply and the runs go on in the server; messages that still waited in the queue of the page are gone |
| The tool, with an error | The reply or the step fails with the text of the tool | A step is tried again as often as its `retries` say |
| The tool, at its usage limit | With `auto` the next model goes on, in a chat and in a step ([Handover](handover.md)) | With a model chosen by name the reply ends and says until when; a step waits |
| The worker | The reply or the step fails with the exit code | The same as for the tool |
| The server, during a reply | After the start, the message has no reply | On macOS and Linux the worker sees it within a second and ends the tool; on Windows a job object does this. **Try again** answers the message. Changes in the folder stay |
| The server, while a second chat works in a copy | A stopped reply with the changes of the copy | The changes come into the folder by the usual rules, with their undo |
| The server, while changes come in | Some of the files are changed until the next start | The plan `landing.json` is completed |
| The server, during a run | The run is "interrupted" | "Resume" keeps the finished steps; `resume_interrupted = true` does it at each start |

The two rules behind this table: a model call that nobody reads must not go on and use up your limit, and work that is finished must not be paid for twice.

## The rights of a request

![The rights of a request only shrink on the way from the user's message to a task](../../assets/figures/rights-en.svg)
*The lead of a team cannot give a task more than it has itself. A task never uses a paid model.*

A request (`request.py`) carries its limits with it, and the code after it reads only the request. There is no second place where a right could be looked up. `narrow()` makes the request of a part of the work and compares each field with the old one:

| Field | May become |
|---|---|
| `privacy` | stricter: from "any model" to "only models on this computer" |
| `access` | less: from edit to read to chat |
| `allow_paid`, `memory_scopes` | a smaller set |
| `timeout`, `subscriptions` | a smaller value |
| `owner_id`, `origin`, `workspace_id` | nothing else: they stay as they are |

A wider value raises an error. So a mistake in the code of a team stops a task; it does not give it more rights.

`policy.check()` then compares the request with the card of the model or capability, in this order: privacy, cost, work without a person present, access, trust. The first "no" is the answer, as a sentence for the user. It is asked twice, when the work is accepted and right before it runs, and the second time it reads the card again.

## Two ways to work

- **A chat turn** (`chat.py`): one model answers with its tools. With **Team** on it gives tasks to other models through `give_tasks` (`asks.py`); tasks that change files work in copies (`copies.py`). How changes and calls keep out of each other's way: [Parallel work from the inside](parallel-work.md).
- **A run** (`engine.py`, `nodes.py`): the steps of a workflow, stored in a database, so that a run goes on after a restart.

## Rules for a change

- The five shared modules (`request.py`, `policy.py`, `cards.py`, `resolver.py`, `artifacts.py`) name no product. What is special about a tool belongs in its adapter.
- A rule on privacy or cost goes into `policy.py` and nowhere else.
- Only the Python standard library is used, and the server listens only on `127.0.0.1`.
- What the user has to agree to is asked in one place: the trial of a new part in Setup, or the card of a command in the chat.

## Not finished

- `memory_scopes` of a request is stored but not used yet: narrowing it stops nothing.
- The privacy of a made file is stored but not checked when a later message goes to a cloud model.
- What a model can read (`reads`) is not checked when the lead gives out a task.
