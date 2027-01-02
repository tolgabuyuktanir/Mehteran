# Usage limits and switching models

Each AI tool has a usage limit of its own. When one tool reaches it, Mehteran can give the work to the next model of your order. It does this only as far as you allowed: a model that you chose by name is not replaced silently.

## Set your order

Open **Setup** → **Order and permissions**. **Model order** is the list that **Automatic** (`auto`) goes through from the top. It takes the first model that can do the work and is not at its limit. Until you change it, the order is made from the installed tools.

## In a chat and in a team

With **Automatic**, the next model of your order goes on with the reply.

- **What it gets.** The conversation, the text and the steps so far, and the names of the changed files. It works in the same folder, with the same rights or fewer.
- **What you see.** A line above the reply says who took over from whom. Open it to read what the first model had written.
- **In a team.** Tasks and the work of the lead are handed over in the same way.

Sometimes nobody takes over:

| Case | What happens | What you can do |
|---|---|---|
| You chose the model by name | The reply ends and says when the limit resets. | Allow it in **Setup** → **Order and permissions**: **Hand over in a chat also when I chose the model by name** |
| A command may have run without a result | The reply names the command, so that it does not run twice. | Check what the command did. Then use **Try again with…**. |
| Only a paid model is left | A handover never uses paid parts. | Choose the model yourself. |
| A model on this computer worked on it | The work does not go to a model outside this computer. | Choose the model yourself. |

## In a workflow

When a tool reports a usage or rate limit, the step does not fail:

- A step with an automatic choice moves on to the next model of your order.
- A step with a **Fallback model** switches to it at once.
- Any other step shows "waiting for the usage limit" and tries again when the limit resets. A wait does not count as a failed attempt.

On the page of the run, a waiting or failed step offers **Keep waiting** and **Continue with another model**. A loop keeps the parts that it already has. When one run meets a limit, the other runs know it and do not call that tool until it resets.

From the first run on, Mehteran keeps the computer awake. So a run that waits overnight continues.

## See what is left

The bottom of the side panel shows, on every tab, what is left of each tool's usage limit. The bar and the percentage are for the window that is closest to its limit. Click it to see each window (5 hours, weekly) and the time to its reset.

- **Who reports it.** Claude Code and Codex report these values, as percentages and not as token counts. Mehteran asks Claude Code every few minutes, without a model call. Gemini CLI and Antigravity CLI report no limits.
- **In Setup.** The card of each tool shows one bar. Its **Details** show every window and Mehteran's own counts: today, the last 5 hours and the last 7 days.

## See also

- [Handover at a usage limit](../reference/handover.md)
- [Usage, model switching and logs](../reference/usage-and-logs.md)
- [Local models and tools](local-models.md): models without a usage limit
