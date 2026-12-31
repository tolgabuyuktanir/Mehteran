# Architecture

How Mehteran carries out a request, and where each rule is. The decision behind it, in Turkish, is [0003](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0003-orchestrator-architecture.md).

```text
Chat · Project · Workflow · Schedule
                 │
Request          who started it, for whom, and its limits        request.py
                 │
Orchestration    a chat turn · a run · a team                    chat.py, engine.py, asks.py
                 │
Resolver         which models and capabilities can do this?      resolver.py
                 │
Policy           may this request use this one, right now?       policy.py
                 │
Sockets          the tools, the local models, ComfyUI, MCP       providers/, sockets.py, connections.py
                 │
Result           text, and files with their origin               toolstream.py, artifacts.py
```

## The parts

- **Request** (`request.py`). Its limits do not change: privacy, folder access, paid parts, time. Work that is given on, such as a task of a team, gets its request from `narrow()`, which can only take rights away.
- **Cards** (`cards.py`, `agents.py`). An agent, a model or a capability is described by one card: where it runs, what it costs, whether it was tried. An unknown value is read in the strictest way.
- **Resolver** (`resolver.py`). It gives the parts that can be used, in the order of the user, and a reason for each of the others. It scores nothing and calls no model.
- **Policy** (`policy.py`). One function, `check()`, decides on privacy, cost, trust and access. It is asked when the work is accepted, and again right before it runs.
- **Adapters** (`providers/`). Each command-line tool has one adapter: how it is started, how its output is read, and what it can do. `providers/acp.py` speaks the Agent Client Protocol.
- **Guards**. `providers/folder_guard.py` keeps file tools inside the folder. `providers/command_guard.py` decides on commands or asks the user. The tool's own sandbox limits what an allowed command can do.
- **Worker** (`worker.py`). Each model call is a process of its own, so that it can be stopped. Its output is written to files that the page reads while it runs.

## Two ways to work

- **A chat turn** (`chat.py`): one model answers with its tools. With **Team** on it gives tasks to other models through `give_tasks` (`asks.py`); tasks that change files work in copies (`copies.py`).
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
