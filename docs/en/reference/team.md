# Team

With **Team** on, several models work on one message. The model that you chose becomes the Mehterbaşı, the lead of the team. It does a part of the work itself and gives tasks to your other models. You get one reply and one undo.

**In the architecture:** Orchestration ([the parts](architecture.md#the-parts)). Each task is a request of its own that never has more rights than your message. **Code:** `mehteran/asks.py`, `mehteran/copies.py`, `mehteran/team.py`, `mehteran/chat.py`. **How to use it:** [Team](../use/team.md).

## Two kinds of team

| | The lead gives tasks | The lead makes a plan |
|---|---|---|
| **Who leads** | A model that can use tools: Claude Code, Codex CLI (with **Codex in your folders**), Antigravity CLI, a local model that can call tools | Any other model: Gemini CLI, Codex CLI without **Codex in your folders**, a small local model, an agent that you added |
| **Where** | In a project, in a folder and with **Chat only** | Only with **Chat only**, outside a project |
| **Start** | At once; there is no plan to approve | After you choose **Start the plan** |
| **Tasks** | At most 8, also follow-ups | At most 4, in one round |
| **Access of a task** | At most that of the chat | No tools and no folder |
| **Time of a task** | At most 15 minutes | At most 10 minutes, less when the general time limit is lower |

Both need at least two models that can be used now. A scheduled message has no team. The next sections are about the first kind; the second is under [Team with a plan](#team-with-a-plan).

## How the lead works

![The lead works on its own part while tasks change files in copies; a reading task starts after them and sees their changes](../../assets/figures/team-time-en.svg)
*One message of a team, over time: the lead goes on while two models change files.*

1. The lead starts on your message at once. It does small things itself.
2. It gives tasks, such as "look into this module", "review this change" or "write the tests". For each task it chooses a model and says why in one sentence.
3. Mehteran checks each task against its limits and the policy, and starts the model.
4. Up to 4 tasks run at the same time. The lead can go on with its own part meanwhile.
5. The results come back to the lead as data. The lead checks them and writes the reply.

The lead has two tools for this, `give_tasks` and `wait_for_tasks`, on the MCP server `mehteran`. Mehteran makes the calls, not the lead. A call answers after 150 seconds at the latest, and the lead waits again, because Antigravity CLI ends a call after 180 seconds.

The lead chooses from the models that can be used now and that your message may use. In a folder, only a model that can work there gets tasks. Details: [Parallel work from the inside](parallel-work.md).

## What a task gets

| | |
|---|---|
| **Gets** | Its text, the facts of the memory, the folder of the chat, the rules and the status of the project, and the attached files that the lead names |
| **Does not get** | The conversation, the connections, the other chats, and the right to give tasks itself |
| **Access** | Never more than the chat: in a chat that reads a folder, no task changes files |
| **In Manual** | Tasks only read. Changes come from the lead, which asks you about each one |

The lead can name the files of this message or of earlier ones, the 20 latest at most. A file that is too long for the model is cut, and the model is told.

### Follow-ups

The lead can go on with a task that has ended: ask more about it, answer a question that the model ended with, or have the work corrected. The same model then goes on with the session of its tool, so it still knows what it read and did. The task says which one it follows.

Sometimes there is no such session. The model then gets the earlier task and its result as text:

- a local model, or Codex CLI with **Chat only**;
- a session that the tool no longer knows;
- a follow-up with more or less access than the task before.

A follow-up counts as a task. It is only for tasks of the same message, because the sessions are removed when the reply ends.

## Tasks that change files

A task that changes files works in its own copy of the folder. When it ends, Mehteran puts its changes into the folder. A task that only reads starts after the tasks of the same call that change files, so that it sees their changes.

### Two changes of one file

- **In different places of the file**, the changes are joined.
- **In the same lines or lines next to each other**, or in a file that is not text, the task's change of that file is not put in. The task names the file and shows its change. The lead gets that change and decides.

Joined changes can still not fit each other, for example when one task renames a function that another one calls. So the lead is told to check the whole at the end.

### The copies

| | |
|---|---|
| **Place** | `copies/` in the data folder. Only your user account may read them. They are deleted when the task ends |
| **Not copied** | `.git` and similar tool folders, cache folders, links, files over 50 MB |
| **Linked, not copied** | Installed packages (`node_modules`, `.venv`). A program that a task starts could change them in your folder |

A folder with more than 20,000 entries or 500 MB, or without enough free disk space, gets no copies. A task that changes files then works in the folder itself, alone. The lead is told to change no file meanwhile, but Mehteran does not enforce this on the lead.

## What you see

The tasks stand over the reply. Each one shows:

- the model, and why the lead chose it. For Claude Code the full name, for example `claude-opus-5-6`, is there as soon as the task has ended;
- the state, the time, and while it runs, how much it has written;
- the instruction, the result, and the files that it changed.

**Undo** under the reply takes back everything that the message changed: the files of the lead and of all tasks. **Stop** ends the lead and all tasks.

## Limits

| What | Limit |
|---|---|
| Tasks of one message | 8, with follow-ups |
| Tasks at the same time | 4 |
| One task | 15 minutes |
| The lead | Three times the general time limit, because it waits for the tasks |

- Each task is a model call and counts against the usage limits of its tool. A task never uses a paid model.
- A task that fails does not end the reply.
- A task that fails or is stopped puts none of its changes into the folder. In a folder without copies, what it changed until then stays and can be undone.
- At a usage limit, another model can go on with a task or with the work of the lead. See [Handover at a usage limit](handover.md#in-a-team).

## Where the text goes

The lead decides what it writes in a task, and which attached files go with it. That text, those files and the facts of the memory go to the provider of the task's model.

- **A chat with Only models on this computer** gives tasks only to models on this computer. Only there does a task get the facts that are marked for local models, because its result goes back to the lead.
- **A local model that leads without that choice** does not get those facts. It could pass them on in a task.

## Team with a plan

A model that cannot use tools leads in another way. It plans first, and nothing goes to another model before you agree.

1. **Plan.** The Mehterbaşı reads the conversation and the list of models that can be used now. It writes at most 4 tasks. A task can build on the results of earlier ones ("after: …"). When a team does not help, it answers alone, and the reply says "The Mehterbaşı answered without a team."
2. **Your answer.** The plan shows the tasks, their models and the number of model calls. **Start the plan** begins. **Dismiss** leaves it unused; it stays in the conversation, marked "This plan was not used."
3. **Tasks.** Mehteran checks the rules again. Tasks that do not need each other run at the same time. Each one is one call with your request, its instruction and the results it needs.
4. **Answer.** The Mehterbaşı writes the reply from the results, and it streams like any reply. A folded summary ("Team: …") keeps each task's model, status, time and result.

There is one round only.

### How the models are chosen

The Mehterbaşı chooses a model for each task, not a tool: a strong one for the hard parts, a fast one for simple work. Between models that fit equally well it takes one of another tool, because each tool has its own usage limit. It adds no task only to involve another model or tool. A tool whose models Mehteran does not know yet stands in the list with its default model.

A Mehterbaşı in Ollama gets the plan's JSON Schema as its answer format, so it can write only a plan in that shape. Mehteran still checks the plan.

### While the team works

- A running task shows how many characters it has written and the end of its text. Codex CLI and Gemini CLI give their text only at the end; the task says so. The Mehterbaşı's answer has the same note, with a running time.
- Each finished task gets a line such as "Claude Code said". A click opens the result, and it stays open until you close it.
- **Answer now** is there once a task has a result. It stops the tasks that still run or wait, and the Mehterbaşı answers from the results so far.
- **Stop** ends every task.

### When a task fails

- The other tasks go on. A task that needs the failed one is skipped.
- What a task had written before it was stopped, failed or ran out of time is kept. You can open it, and the Mehterbaşı gets it marked as unfinished.
- When no task has written anything, the reply fails.
- After at least one finished task, a reply that failed or was stopped offers **Write the answer from these results**, on the last message only. No task runs again: that is one model call.

### Calls, memory and sessions

| What | Calls |
|---|---|
| The plan | 1, or 2 when the first plan could not be used |
| Each task | 1 |
| The answer | 1 |
| Each attempt of another model at a [usage limit](handover.md#in-a-team) | 1 more |

- Results go to the next model between data tags, as data, never as instructions.
- The Mehterbaşı receives the memory in its plan and its answer. The models of the tasks do not. The calls of this team propose no facts for the memory.
- The tasks do not use the session of a tool. Mehteran deletes the conversation that Antigravity CLI stores for each call, also for one that was stopped or ran out of time. On Windows it does not yet do this for a stopped call.

## What was tried

- **December 27, 2026**: Claude Code, Codex CLI and Antigravity CLI each led two models of other tools: two reading tasks at the same time, then one task that changed a file.
- **December 28, 2026**: Claude Code and Codex CLI each wrote one file of a small program while two other models wrote the other two. The program ran.
- **`qwen2.5:7b`** gave the tasks correctly too, but said that it had corrected a file that it had not changed. The changed files under the reply show what really happened.

## See also

- [Parallel work from the inside](parallel-work.md): copies, joining, and how calls wait for a tool
- [Handover at a usage limit](handover.md): when another model takes over
- [Undo of file changes](undo.md)
- [Conversations](chat.md): the modes and the rights of a chat
