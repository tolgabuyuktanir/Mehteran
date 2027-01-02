# Handover at a usage limit

A tool can meet its usage limit in the middle of a chat reply or of a task of a team. The next model of your order then goes on with the same work. This page says when that happens, what the next model gets, and what does not go along. Workflows have rules of their own: see [How a run works](how-a-run-works.md#at-a-usage-limit).

**In the architecture:** Policy decides who may take over, Orchestration passes the work on ([the parts](architecture.md#the-parts)). **Code:** `mehteran/handover.py`, `mehteran/chat.py`, `mehteran/policy.py`.

![Claude Code meets its usage limit; Mehteran asks four questions, and Codex goes on with the text, the steps and the files that are there](../../assets/figures/handover-en.svg)
*One message, two attempts. The times are only an example.*

## When another model takes over

Mehteran reacts to one thing only: the tool reported a usage limit, or its limit is known from an earlier call. Any other error, a stop and a time limit end the reply as before. Then these rules are checked in this order (`Chats._hand_over`, `Chats._successor` in `mehteran/chat.py`):

1. **No open step.** A command, or a tool of a connection, that began and gave no result may have taken effect. The next model could do it a second time, for example `npm publish`. So nobody takes over, and the reply names the step. Steps that only read, and changes of files, do not count: what they did can be seen. A step with a name that Mehteran does not know counts as open. A usage limit normally comes between two steps, so this case is rare.
2. **You allowed it.** With `auto`, `auto:fast`, `auto:strong` or `auto:local` the order of that choice goes on. A model that you chose by name is not replaced. You can allow it under Setup → Order and permissions → **Hand over in a chat also when I chose the model by name**. The work then goes to the `auto` order.
3. **A tool that is free.** Each tool is tried once for a message, also when it is in the order with two models. Tools with a known limit are left out.
4. **The same rights, or fewer.** `policy.check()` decides again for the new model, with the folder access and the privacy of the chat. No paid use is allowed, because you did not name the new model. In "Manual" only a tool that can ask about each change takes over. In a project without commands, no tool that runs them unasked does.
5. **What was on this computer stays there.** A model on this computer hands over only to another model on this computer.

### When nobody takes over

When no model passes, the reply fails as before and says when the limit resets. With `auto` the same message can be sent again later, or to a model of your choice with **Try again with…**.

## What the next model gets

It gets what every model gets that is new to a chat: the conversation, the message, the memory and the rules of the project. After the message comes a note (`mehteran/handover.py`):

| Part | Content | Limit |
|---|---|---|
| The text | What the earlier model had written of this reply, without lines for the memory | What the steps and the files leave of the room; the end is kept |
| The steps | Name and short description of its last steps; a step without a result says so | 60 steps and a quarter of the room; the last ones are kept |
| The files | Names and kind of the files that it changed | 200 names and a quarter of the room, then "and … more" |
| The tasks | With **Team**: the tasks that had ended, with their results | 60,000 characters, or the room again when that is less |
| The instruction | Go on from there, do not start again, look at the files first, repeat nothing that changes something outside the folder, answer completely | |

The room is about a quarter of the new model's context, for a task of a team up to half of it. So a small model on this computer can take over too. When several models worked before, they share the room.

All parts except the instruction stand between data tags, because they can hold text from a file or a web page. The output of commands is not in the note: the next model looks itself. When the earlier model had done nothing, there is no note.

What you sent to Claude Code while it was writing goes to the next model as a part of the message, whether Claude Code had read it or not.

The new model writes the whole answer. Mehteran does not put two halves together: the first half can end in the middle of a sentence, and the two models would repeat or contradict each other.

## What stays as it is

- **The folder.** The next model works in the same folder, or in the same copy when the chat works in one. The changes of each model are an entry of their own in the log of the undo. **Undo** under the reply takes back all of them.
- **The hooks.** The commands before the message run once. Checks after the answer see the files of all models that worked on it, also of one that met its limit while it corrected something for a hook. A limit that comes only after the answer, while a model corrects something for a hook, keeps that answer.
- **The sessions.** The session that the earlier tool began for this reply is deleted. An older session stays, and gets with its next message all that it has not seen. The next tool continues its own session of the chat when it has one.
- **A restart.** When Mehteran ends while the next model works in a copy, the reply that the next start writes names that model and keeps the handover.
- **The time limit** counts for each model. A message with a handover can so take longer than one without.
- **Places.** The place of the first tool is free before the next tool waits for one (see [Places for calls](parallel-work.md#places-for-calls)).
- **The counts.** Each call is counted for its own tool. A tool whose limit was known is not called and not counted.

## In a team

- **A task.** The task stays one task, with its copy of the folder and its number; only the model changes. The lead reads "took over from … at its usage limit" with the result. A task does not go to the model of the lead, because the lead can do it itself. All attempts together have the 15 minutes of a task. A follow-up goes to the model that finished the task, with the earlier work as text. When the next model fails too, the lead still gets what the first one had written.
- **The same permission.** When you chose the lead by name and the setting is off, the task fails. The lead gets what was written until then and decides: it can give the work to another model or do it itself.
- **The lead.** The next model that can lead takes its place. When the next model cannot give tasks, it finishes the work alone.
- **The tasks of the earlier lead.** Tasks that had ended stay with their results and are not given again. Running tasks are stopped. The new lead gets what they had written, and the name of a command that had no result yet. It may give them again, and is told to look first at what was done. The limit of 8 tasks counts for the whole message.
- **A team with a plan.** The plan, each task and the final answer can each be handed over; here each attempt has the whole time. A new plan leaves out the tools at their limit; when fewer than two models are left for a team, the plan is not handed over and the reply says until when the limit lasts. `auto` of the message also counts for the tasks after "Start the plan".

## What you see

Over the reply stands a line: who met the limit, after what time, and who took over. Open it to see the steps, the text and the changed files of the earlier model. A plan that another lead wrote has the line too. A task shows the same line. While the reply is written, the text starts again with the new model, and a screen reader hears the line. The reply is marked with the model that finished it.

In the data, a reply and a task have `handovers`, one entry for each change:

```text
{model, to, until, at, seconds, text, steps: [{name, detail, seconds}], changed: [{path, kind}], total}
```

`total` counts all changed files. For a task `changed` is empty here; the task itself names its files. `unsure` is the open step that kept another model from taking over, or `""`.

## How it is tested

`tests/test_mehteran_handover.py` uses one script as three tools; each of them reports its limit at a chosen moment. It covers the order, each rule above, the undo, the copy, the hooks, a message sent in between, "Stop", tasks at the same time, a new lead, and the team with a plan. `tests/mehteran_handover_browser.py` checks the page.

A real usage limit of Claude Code, Codex CLI or Antigravity CLI was not waited for: that these tools report it in the form that Mehteran reads was not tried for this feature.
