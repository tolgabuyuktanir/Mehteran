# How a run works

A run carries out the steps of a workflow. The engine stores the state of each step in the database. So a run can go on after its program ended, and an approval can wait while no program is open.

**In the architecture:** Orchestration ([the parts](architecture.md#the-parts)). **Code:** `mehteran/engine.py`, `mehteran/nodes.py`. **How to use it:** [Run a workflow](../use/run-a-workflow.md).

![Steps start when the steps before them have ended; a step at a usage limit goes on with the next model, and an approval waits for a person](../../assets/figures/run-graph-en.svg)
*An example: two models read the same document at the same time, then a person decides.*

## The states of a step

![The states of a step: pending, running, waiting for a limit or for a person, and the ways it ends](../../assets/figures/step-states-en.svg)
*The states of a step, with the names that the API uses. “Cancel” is not drawn: a step that runs or waits then becomes `cancelled`.*

## When a step starts

- A step starts as soon as all steps before it have finished. Steps that do not depend on each other run at the same time, at most 4 in one run.
- At most 4 model calls run at the same time in one run, also those of loop parts. Each tool has a limit of its own over all runs (see [AI tools](providers.md)).
- Each step has a number of retries and a timeout for each attempt. A timeout or a cancel stops the model call together with the tool that it started.

A model gets its prompt on stdin, in an empty temporary folder, through the [adapter](providers.md) of its tool, and without the API keys that would bill an account. One call is one attempt; the engine counts the retries. A tool that the settings file names by its command runs through `mehteran.common.calls.call_command`.

## What a run keeps

When a run starts, it stores a frozen copy of the workflow, the full model names (`claude/opus@high`) and the settings of the tools. Resume and retry use these copies, not the template as it is now.

Only one program drives a run at a time: it holds a lock file in the folder of the run.

## At a usage limit

A usage limit does not make a step fail. Mehteran knows it from the report of the adapter, such as `rate_limit_event` of Claude Code, or from the message of the tool (`mehteran.common.calls.is_quota_message`).

1. A step with an automatic choice goes on with the next model of the order. A limit that another run met earlier is known without a call.
2. With a fixed model, or when every model is at its limit, the step waits. It shows "waiting for the usage limit" (`waiting_quota`), and the event log says until when.
3. It tries again at the time that the tool named, else after `quota_wait_minutes` of the settings file (`[general]`, default 30).
4. When the waiting would last longer than `quota_max_hours` in total, the step fails.

A wait does not count as a failed attempt, and **Cancel** ends it at once. In a chat the rules are others: see [Handover](handover.md).

## Conditions

A `condition` step gives only the output of the branch that it takes, `true` or `false`.

- The steps on the other output are skipped, and so is everything that depends only on them.
- A join (`text.merge`, `document.export`) runs when at least one of its connections comes from a branch that was taken. The output of a skipped branch is an empty text there.
- Any other step runs only when all its connections were taken.

A skipped branch does not make the run fail. A failed step does, and everything after it is skipped.

## Loops

An `ai.map` step splits a text into parts and asks the model once for each part, in parallel.

- Each answer is stored with a hash of its prompt without the memory. A retry or a resumed run asks only for the parts that have no answer yet.
- The timeout applies to each model call. The retries apply to the whole step, and finished parts are kept between them.
- A part that reports a usage limit stops the parts that have not started. After the wait, or with the next model, only the missing parts are asked for.
- The headings of the parts ("Part 1") use the workflow's `language` input when it has one, else the language of the run.

## Check and correct

In an `ai.refine` step one model writes the text and a second one (`review_provider`) checks it against the instruction, the data and your `criteria`.

1. The first model writes. It knows the criteria too.
2. The second model answers with a verdict in JSON. Another answer is asked for once more; a second one fails the attempt. A text never counts as checked without a verdict.
3. When the verdict names problems, the first model corrects the text, and the check runs again.
4. The step ends when a check finds no problem, or after `max_checks` checks (2 or 3).

With 3 checks the step makes at most 6 model calls, without retries and repeated questions.

**The text that comes out is always the text that the last check read.** A correction that nobody checks is never made. Problems that the last check still found are in the output `issues`, and the run page shows them in a notice; the step itself succeeds. Without problems `{{nodes.<id>.issues}}` is empty, so a condition with the operator `empty` can send a doubtful text to a person.

Each answer is kept, so a retry goes on from the last finished call, and a usage limit concerns only its own model.

The choice "Only models on this computer" and the limits of scheduled runs apply to both models. A memory fact for local models does not go to a second model outside this computer; the text that a local model wrote with it does.

## Approval

An approval step stops its branch until a person approves or rejects. No program has to stay open meanwhile. The answer can come from the page or the command line, also after a restart.

## Interrupted runs

A run whose program ended, for example because the terminal was closed, shows as "interrupted". **Resume** keeps the finished steps and runs the others.

With `resume_interrupted = true` in `<data>/configurations/engine.toml`, `mehter ui` does this at its start for the runs that were running or waiting for a usage limit. Runs that were cancelled, failed or finished, or that another program drives, stay as they are. The setting is off at first.

From the first run on, Mehteran asks the system not to sleep until Mehteran ends: with `caffeinate` on macOS, the execution state on Windows and `systemd-inhibit` on Linux. So the computer also stays awake while a run waits for a limit.

## Empty input

- A `document.export` step with an empty text fails ("the text to save is empty") and writes no file.
- An `ai.cli` step that receives data, all of it empty, fails before the model is called. Data is a connection, a `{{nodes.*}}` reference or a file input.
- A step without any data is only an instruction ("write a haiku") and runs as written. The editor warns about it.

## Errors and messages

The `error` of a failed step is the full text of the tool. `error_summary` is its last meaningful line, without the frames of a traceback. The run page shows the summary and keeps the full text under "Details".

Mehteran stores its own messages with their key and values, and shows them in the language of the reader: that of the interface, or `--lang` on the command line. An event in `GET /api/runs/<run>` has these fields:

| Field | Content |
|---|---|
| `time`, `node_id`, `kind` | When, which step, what kind of event |
| `message`, `text` | The same text, in the language of the request |
| `key`, `params` | The stored message. A message inside a message is `{"$key": ..., "params": {...}}`. Both are `null` for text that a tool wrote and for older runs |

A step, and a run in the list of runs, has `error` in the language of the request, with `error_key` and `error_params` in the same form.

## See also

- [Choosing a model](choosing-a-model.md): the order of an automatic choice
- [Workflow file reference](workflow-file.md): the fields of each step
- [Schedules](schedules.md): runs that start by themselves
