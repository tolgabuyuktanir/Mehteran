# Schedules and the background

A workflow can run by itself, automatically: for example every morning at 08:00, or when a file arrives in a folder. A schedule does that. It can also send a message to a chat ([Scheduled messages](scheduled-messages.md)).

**In the architecture:** a way in, beside the page and the command line. A schedule makes the same **Request** as you do, with the origin `schedule` ([the parts](architecture.md#the-parts)). **Code:** `mehteran/schedules.py`, `mehteran/background.py`. **How to use it:** [Run a workflow](../use/run-a-workflow.md).

Runs start only while Mehteran is open. To keep it open without a window, turn on [Run in the background](#run-in-the-background).

## Schedule a run

1. Open the page of a workflow and fill in the inputs in its Run section.
2. Choose **Run on a schedule instead of now**.
3. Choose when it runs.
4. Press **Save the schedule**.

| Choice | When it starts |
|---|---|
| **On these days, at** | On the chosen days at one time, in local time |
| **Every few hours** | Every 1 to 168 hours |
| **Once, at** | At one date and time in the future |
| **When a file arrives in a folder** | For each new file ([below](#when-a-file-arrives-in-a-folder)) |

The schedule keeps the inputs, the model choices, **Only models on this computer** and **Also save the results to this folder**. It keeps only text values. So a workflow that needs a file can be scheduled only with a folder.

While **Run in the background** is off, the form says so and turns it on with one click.

## See and change your schedules

The schedules are in the **Runs** tab, in the group **Scheduled**. Those of one workflow are also on its page, under Runs. Each row shows the rule, the next time and the status of the last run.

| Button | What it does |
|---|---|
| **Pause**, **Resume** | Stops the schedule, or goes on from now. Times that passed meanwhile do not start |
| **Run now** | Starts a run at once |
| **Edit** | Changes the name and the rule; for a scheduled message also its text and model |
| **Delete** | Removes the schedule. Its past runs stay in the history |

A click on a schedule opens its last run. A click on a scheduled message opens its conversation. On the command line, `mehter schedules` lists them.

## What happens at the time

1. Mehteran looks about every 20 seconds for a schedule whose time has come.
2. It reads the workflow as it is at that moment. A changed workflow counts from the next run on.
3. It checks the inputs and the models again, and starts the run.
4. An approval step waits for you, as in any run.
5. A desktop notification tells you when the run waits for an approval, is ready, did not finish, or could not start.

When a run cannot start, for example because the workflow was deleted or an input is missing, the schedule shows why.

Notifications come on macOS (Notification Center) and Linux (`notify-send`). Windows has none yet.

### When the time does not fit

| What happens | Result |
|---|---|
| Mehteran was closed at the time | One run starts when it opens, not one for each missed time |
| The last run is still queued or running | This time is skipped |
| The last run waits for an approval | The next run starts anyway |
| A one-off has started | It is shown as "done", without **Resume**. **Edit** gives it a new time |
| A one-off did not start at its time | It is shown as "time passed" |

## Which models a schedule may use

Nobody watches a scheduled run. So the policy is stricter for it: it may use only local models and tools with an API key that you allowed.

A subscription or a free account is refused, because the providers' terms do not clearly allow automated use. You can allow it in Setup → **Order and permissions** → **Scheduled and batch runs**. See [Rules for unattended runs](provider-terms.md).

The policy is asked when you save the schedule, when a run starts, and right before each call. A schedule that could not run is refused when you save it. What the check looks at: [Requests and policy](requests-and-policy.md).

## When a file arrives in a folder

A schedule can start a run for each new file in a folder, for example for invoices that you drop into `~/Invoices`.

1. In the schedule form choose **When a file arrives in a folder**.
2. Enter the full path of the folder.
3. If you like, enter a file pattern such as `*.pdf`. The default is `*`. It is a file name only, without a folder path.

The workflow must have a file input. The new file goes into the first one. The other inputs keep the values of the schedule.

### Which files start a run

- Files that are in the folder when you set the rule do not run.
- Mehteran remembers the files it has seen, so a restart does not run old files again. A file that arrived while Mehteran was closed runs when it opens.
- A new file runs when its size and time are the same at two looks. So a file that is still being copied or downloaded waits.
- These are left alone: hidden files (names that begin with `.`), `~$*`, `.part`, `.crdownload` and `.tmp` files, folders, links and subfolders.
- Files that the first file input does not accept (its `formats`) are left alone too.

A run reads only a copy of the file. Mehteran never writes into the watched folder.

### Limits

| What | Value |
|---|---|
| Time between two looks | about 15 seconds |
| Runs that start at one look | at most 5; the other new files wait for the next look |
| Size of a file | at most 500 MB; a larger one does not run, and a notification says so |

- When the folder cannot be found, the schedule shows "folder not found" and a notification tells you once. Watching goes on when the folder is back.
- When a run cannot start, for example because the workflow was deleted, the file waits and the schedule shows why.
- Such a schedule has no next time and no **Run now**.
- Files that arrive while the schedule is paused run after **Resume**.

## Run in the background

In Setup → **Background running**, press **Turn on**. On the command line: `mehter background on`. Mehteran then starts when you sign in to the computer, without a window and without opening the browser. Open it at `http://127.0.0.1:8766/` or with `./mehter ui` whenever you like.

| System | What is added |
|---|---|
| macOS | A LaunchAgent: `~/Library/LaunchAgents/com.mehteran.ui.plist` |
| Linux | A systemd user service: `~/.config/systemd/user/mehteran.service` |
| Windows | The script `Mehteran.vbs` in the Startup folder (not tested on Windows) |

The service runs `python -m mehteran ui --no-browser` with the Python of this Mehteran.

- **What it gets.** The `PATH` of the moment you turned it on, so that it finds the AI tools, and `MEHTERAN_HOME` and `MEHTERAN_LANG` when they are set. No other variable is copied: API keys never go into the service file.
- **A tool in a new folder.** When you install one later, turn the background off and on again.
- **Mehteran is open in a terminal.** The background server waits. It takes over within about 30 seconds after you close the other one.
- **After an update of the code.** The background server keeps the old code until it starts again. Sign out and in, or turn it off and on.

**Turn off** stops the background server and removes the service file. When it serves the page that you use, the page stops working. Runs that are going on stop, and you can resume them later.

## What is stored

| Place | What it holds |
|---|---|
| `<data>/configurations/schedules.json` | All schedules, at most 50: rule, inputs, models, next time, last run, last error, and the files seen in a watched folder |
| `<data>/logs/background.log` | The output of the background server |
| `<data>/background.pid` | The process id of the background server |

A schedule stays on this computer. Its runs send to a provider only what the same run would send when you start it yourself.

## See also

- [Scheduled messages](scheduled-messages.md)
- [How a run works](how-a-run-works.md)
- [Requests and policy](requests-and-policy.md)
