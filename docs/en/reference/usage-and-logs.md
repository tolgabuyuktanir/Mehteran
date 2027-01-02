# Usage, model switching and logs

Mehteran counts its model calls, shows what the AI tools report about your limits, and writes a live log for each step. When the model of a step stops, another one can take over.

**In the architecture:** the Orchestration counts, waits and switches; the log belongs to the Result of a run ([the parts](architecture.md#the-parts)). **Code:** `mehteran/usage.py`, `engine.py`, `failures.py`, `livelog.py`, `toolstream.py` and `ui/live.js`. **How to use it:** [Usage limits](../use/usage-limits.md).

## When the model of a step stops

This section is about the steps of a workflow. A chat does not wait: the next model takes over inside the reply, or the reply ends ([Handover at a usage limit](handover.md)).

### At a usage limit

1. Without a fallback model the step waits until the limit resets. When the tool gives no time, the step tries again after `quota_wait_minutes` (30). It gives up after `quota_max_hours` (24).
2. With a fallback model the step switches at once, and the log of events says so (`event_switched_auto`).
3. When the fallback model reports a limit too, the step waits.

You can also choose another model while the step waits.

### After a failure

When the model fails for good, that is, its last attempt failed or timed out, the fallback model tries the step once (`event_switched_failed`). A step with `auto` moves to the next tool of your model order in the same way.

Two cases have no other model: an agent step (`ai.agent`), because it may have acted on a website already, and a step that failed before it asked a model.

### Failures that are not repeated

Some failures would come again with the same model (`mehteran/failures.py`):

- The sign-in is gone.
- The account has no credit. This is not a usage limit: the step does not wait for a reset.
- The text is too long.
- The tool does not know the model.
- The tool is missing.

Mehteran does not repeat such a call. The other model takes over at once, or the step fails. The run page then says what to do for that kind of failure.

### The fallback model

A step names it next to `retries`, and it is off unless written: `fallback_provider: gemini/gemini-2.5-pro`, or an input of the type `provider`, as `"{{inputs.backup}}"`. In the editor it is **Fallback model** in the advanced settings of the step. Only AI steps and conditions that ask a model take it. The check of the workflow refuses it on other steps, and it refuses names that are not provider names.

### Switching by hand

A step that waits for a usage limit, failed, was cancelled or was interrupted offers **Keep waiting** (the default) and **Continue with another model**. `POST /api/runs/<run>/nodes/<node>/switch` does the same.

- The new model must be configured. A run with "Only models on this computer" offers only local models. Before a step moves from a local model to a cloud model, the page asks you.
- A waiting step runs again at once with the new model. The others are tried again.
- The run keeps the new model (`providers` of the run), and the events show "Model switched: {old} → {new}".

In every kind of switch a loop keeps the parts that it already has, because the answer of a part is stored by its prompt, not by the model. The policy is asked again before each attempt and each call, so a switch gives no new rights.

## What Mehteran counts

Each model call of a run or a chat is a row of the table `calls`: provider, model, start, seconds and outcome. The outcome is `ok`, `failed`, `quota` or `aborted`; for a limit also until when. `GET /api/usage` gives the counts of each provider:

```text
{generated, refreshing, providers: [{provider, tool ("claude"|"codex"|"gemini"|"antigravity"|"ollama"|null), configured,
  calls, ok, failed, quota, aborted, seconds, last_call,
  windows: {today|5h|7d: {calls, ok, failed, quota, aborted, seconds}}, models: {<model>: {...the same counts}},
  last_quota: {at, until, message}|null, resets_at (until, while it is in the future)|null,
  tool_reported: {...}|null,
  setup_quota: <the last limit of a Setup model test>|null}]}
```

## What the tools report

`tool_reported` is only what a tool itself says about your limits. The tools report percentages, not token counts. `null` means unknown; the interface then shows Mehteran's own counts.

| Tool | Where the value comes from |
|---|---|
| Codex | The newest entry with limits in its session logs (`~/.codex/sessions/**/rollout-*.jsonl`, or under `$CODEX_HOME`) |
| Claude Code | Its answer to `/usage` in print mode, without a model call; also the `rate_limit_event` of each workflow call |
| Gemini CLI, Antigravity CLI, Ollama | Nothing (`null`) |

### Codex

```text
{source: "codex-session-log", observed_at, plan, limit_reached,
 windows: [{name: "primary"|"secondary", used_percent, window_minutes, resets_at, expired}]}
```

`primary` is the 5-hour window and `secondary` the weekly one. `expired` means that the window has reset since. Mehteran's own calls of `codex exec` are `--ephemeral` and write no session log. So the value comes from your last interactive use of Codex. No credentials file is read.

### Claude Code

```text
{source: "claude-usage-command" | "claude-rate-limit-event", observed_at,
 windows: [{name: "five_hour"|"seven_day"|"seven_day_model", model, utilization (0–1), resets_at}]}
```

- `model` belongs to `seven_day_model`, the weekly window of one model.
- `GET /api/usage` asks Claude Code in the background when the last answer is older than 5 minutes, and then says `refreshing: true`.
- **Check usage** asks now (`POST /api/usage/probe/<provider>`, only for a Claude provider).
- A Claude Code that does not know `/usage` gets one call with the smallest model and a one-word prompt, only when you ask with **Check usage**.

## Where you see what is left

The interface shows what is left of a window: 100 % minus the used share that the tool reports.

| Place | What it shows |
|---|---|
| The bottom of the side panel | For each tool a bar and a percentage for the window closest to its limit. A click opens every window and **Refresh** |
| The card of an AI tool in Setup | One bar with the time to the reset; every window under **Details** |
| **Details** → **Usage** | Mehteran's own counts (today, last 5 hours, last 7 days), the last usage limit with a countdown, and **Check usage** for Claude Code |
| The run form and the model choice of a step | A short hint beside the tool: "5 hours: 54 % left" |

- The colour warns from 80 % used. From 95 % used, or at a limit, it is the colour for an error.
- The name of the window stands beside **Remaining** only when it is the same for every tool. A 5-hour share and a weekly share are not one scale.

## Live logs

While a step works, it writes `nodes/<node>/log.txt`, in the language of the run:

- the attempts, the waits and the model switches,
- each model call and its answer,
- a "still working" line every 30 seconds,
- the parts of a loop, each line with its label (`part 3: `).

A log holds at most 2 MB. Obvious secrets are replaced by `[hidden]`: `sk-…` and `Bearer …`, and the keys of Google, GitHub, GitLab, Slack, AWS, Hugging Face and Stripe, and JWTs. Text is written in whole lines, so a secret is masked whole. A long line is written up to its last word but one.

### What each tool shows while it works

| Tool | In the log |
|---|---|
| Ollama | The answer, as the model writes it |
| Antigravity CLI | The answer, as it is written, and the error line of a failed result |
| Claude Code | The text of each message as it arrives, and each tool use as a short line (`· tool: Read`) |
| Codex | The answer at the end. In a chat with a folder it arrives as it is written |
| Gemini CLI | The answer at the end |
| An agent that you added | Its text and its tool uses, as they arrive |
| A provider given by its command | The answer at the end |

The adapter passes on what a tool prints on stdout while it works (`on_output` of `mehteran/providers/base.py`), and `mehteran/toolstream.py` turns events into text. Raw JSON is never shown, nor is what Codex writes to stderr. The answer that the step gets is the same as without the log, and it is not written a second time when the streamed text already ends with it.

## What the interface shows

The code is `mehteran/ui/live.js`.

### The page of a run

- A progress bar for the whole run, and for each step its time, its attempts and why it waits.
- The live log of the chosen step, or of the step that works now. It follows the end and pauses when you scroll up (**Paused · jump to the end**). **Copy** copies it.
- The panel of a step lists its model switches.

### The header

The header shows what works now, runs and chat replies ("2 running"), in a warning colour while something waits for a usage limit. A click lists them; each has a link and a stop button (■). It asks every 4 seconds while something works, every 20 seconds otherwise, and four times less often while the window is hidden.

### My workflows

- **Recent runs** has the last 5 runs; the runs of one batch count once. Each shows its name or main input, the workflow, the time and its status; a failed run also the first line of its error. While one is not finished, the list is fetched every 5 seconds, when the page is visible.
- **Results** opens a finished run and **Open** one that is not finished. **Run again** opens the run form with the same values. **All runs** opens the Runs tab.
- **Favorites** are the workflows with a star. They are kept in `<data>/configurations/library.json`.
- **Same as last time** in the run form fills in your last values of this workflow: models, choices and texts. They are kept in this browser. Files are never kept, nor anything that is named like a key or a password.
- The key `/` puts the cursor in the search.

## API

| Route | Answer |
|---|---|
| `GET /api/usage` | The counts and what the tools report, as above |
| `POST /api/usage/probe/<provider>` | Asks Claude Code now |
| `POST /api/runs/<run>/nodes/<node>/switch` `{provider: "gemini/<model>", review?: true}` | `{ok}`. `review: true` changes the checking model of an `ai.refine` step |
| `GET /api/runs/<run>/log?node=<node>&offset=<bytes>` | `{text, offset, size, done, status}`, at most 64 KB. Start at `offset` 0, then use the returned `offset`. `done`: the step has ended and everything was read |
| `GET /api/activity` | `{runs, chats, time}`: the runs that work, are queued or wait, and the chat replies that are being written |
| `PUT /api/templates/<source>/<id>/favorite` `{on}` | Sets or removes the star. The list of workflows has the field `favorite` |

A run in `/api/activity` has `id`, `workflow_name`, `status`, `started`, `elapsed`, `done`, `total`, `waiting_quota` and `nodes`. `nodes` has only the steps that work or wait, each with `id`, `status`, `started`, `elapsed`, `attempts`, `waiting_reason` and `progress`.

## See also

- [Usage limits](../use/usage-limits.md): what to do when a limit is reached
- [Handover at a usage limit](handover.md): the same in a chat and in a team
- [AI tools](providers.md): the adapters and the automatic choice
- [How a run works](how-a-run-works.md): the order of the steps, retries and waiting
