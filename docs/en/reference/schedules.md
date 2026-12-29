# Schedules and the background

## Schedule a run

A workflow can run by itself, for example every morning at 08:00.

In the Run section of a workflow's page, fill in the inputs and choose "Run on a schedule instead of now". Then choose the days and a time (local time), "Every few hours" (1 to 168), or "Once, at" with a date and time in the future, and "Save the schedule". A one-off schedule starts once and is then shown as "done" ("time passed" when it did not start at its time), without "Resume"; "Edit" gives it a new time. When it was missed while Mehteran was closed, it starts when Mehteran opens. While "Run in the background" is off, the schedule form says so and turns it on with one click. The inputs, the model choices, "only models on this computer" and "save the results to a folder" are saved with the schedule.

- The schedules are in the Runs tab, in the "Scheduled" group, and those of one workflow also in the Runs section of its page: the rule, the next time and the status of the last run. Each one has Pause/Resume, "Run now", Edit (the name and the rule; for a scheduled message also its text and model) and Delete. A click on a schedule opens its last run; a scheduled message (see [Chat, the memory and scheduled messages](chat.md)) opens its conversation.
- Each run uses the workflow as it is at that moment. A changed template applies from the next run on. When a run cannot start (for example, a deleted template or a missing input), the schedule shows why.
- A workflow that needs a file cannot be scheduled, because a schedule keeps only text values.
- Times that passed while Mehteran was closed start one run when it opens again, not one per missed time.
- While the last run of a schedule is still queued or running, its time is skipped. A run that waits for an approval does not hold up the next one.
- Approval steps wait for you. A desktop notification tells you when a scheduled run waits for an approval, is ready, or did not finish (macOS: Notification Center; Linux: `notify-send`; Windows: no notification yet).
- The schedules are kept in `<data>/configurations/schedules.json`. Command line: `mehter schedules`.

## Run in the background

Runs start only while Mehteran is open. Setup → "Background running" → Turn on (command line: `mehter background on`). Mehteran then starts when you sign in to the computer, with no window and without opening the browser. Open it at `http://127.0.0.1:8766/` or with `./mehter ui` whenever you like.

- macOS: a LaunchAgent, `~/Library/LaunchAgents/com.mehteran.ui.plist`. Linux: a systemd user service, `~/.config/systemd/user/mehteran.service`. Windows: a script in the Startup folder (not tested on Windows).
- The service runs `python -m mehteran ui --no-browser` with the Python of this Mehteran. It gets the `PATH` of the moment you turned it on, so that it finds the AI tools. No other variable is copied: API keys never go into the service file. When you install a tool in a new folder later, turn the background off and on again.
- When Mehteran is already open in a terminal, the background server waits and takes over within about 30 seconds after you close it.
- Its output goes to `<data>/logs/background.log`.
- Turn off stops the background server and removes the service file. When the page you use is served by it, the page stops working; runs that are going on stop and can be resumed later.
- After a code update the background server keeps the old code until it starts again (sign out and in, or turn it off and on).
