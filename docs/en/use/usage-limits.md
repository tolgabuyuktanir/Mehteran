# Usage limits and switching models

When a tool reports a usage or rate limit, the step does not fail:

- An `auto` step moves on to the next model of your order.
- A step with a **Fallback model** switches to it at once.
- Otherwise the step shows "waiting for the usage limit" and tries again when the limit resets. A wait does not count as a failed attempt.

On the run page, a waiting or failed step offers **Keep waiting** and **Continue with another model**. A loop keeps the parts it already has. A limit seen by one run is known to the others, so they do not call that tool until it resets.

The header shows what is left of each tool's usage limit on every tab, for example "Remaining · Claude 31% · 5 hours · Codex 7% · Weekly": for each tool, the window closest to its limit, with its name. Click it to see each window (5 hours, weekly) with the time to its reset. Claude Code and Codex report these values; Mehteran asks Claude Code every few minutes without a model call. The tools report percentages, not token counts. On the Setup tab, each tool's card shows one bar (the window closest to its limit). The card's **Details** show every window and Mehteran's own counts (today, last 5 hours, last 7 days). From the first run on, Mehteran keeps the computer awake, so a run that waits overnight continues.
