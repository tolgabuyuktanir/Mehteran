# Usage limits and switching models

## In a workflow

When a tool reports a usage or rate limit, the step does not fail:

- An `auto` step moves on to the next model of your order.
- A step with a **Fallback model** switches to it at once.
- Otherwise the step shows "waiting for the usage limit" and tries again when the limit resets. A wait does not count as a failed attempt.

On the run page, a waiting or failed step offers **Keep waiting** and **Continue with another model**. A loop keeps the parts it already has. A limit seen by one run is known to the others, so they do not call that tool until it resets.

## In a chat and in a team

With an automatic choice (`auto`), the next model of your order goes on with the reply. It gets the conversation, the text and the steps so far and the names of the changed files, and it works in the same folder. Over the reply you see who took over from whom; open the line to read what the first model had written. Tasks of a team are handed over in the same way.

- **A model that you chose by name is not replaced.** The reply ends and says when the limit resets. You can allow it: Setup → Order and permissions → **Hand over in a chat also when I chose the model by name**.
- **When a command may have run without a result**, nobody takes over, so that it does not run twice. The reply names the command. Check what it did, then use **Try again with…**.
- **A handover never uses paid parts**, and what a model on this computer worked on does not go to a model outside it.

The rules and the technical side are in [Handover at a usage limit](../reference/handover.md).

## What is left

The bottom of the side panel shows what is left of each tool's usage limit on every tab: a bar and a percentage for each tool, for the window closest to its limit. When this window is the same for every tool, its name is beside **Remaining**. Click it to see each window (5 hours, weekly) with the time to its reset. Claude Code and Codex report these values; Mehteran asks Claude Code every few minutes without a model call. The tools report percentages, not token counts. On the Setup tab, each tool's card shows one bar (the window closest to its limit). The card's **Details** show every window and Mehteran's own counts (today, last 5 hours, last 7 days). From the first run on, Mehteran keeps the computer awake, so a run that waits overnight continues.
