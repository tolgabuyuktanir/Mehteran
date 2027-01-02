# Team

With **Team** on, several models work on one message. The model that you chose becomes the Mehterbaşı, the lead of the band: it starts at once and gives tasks to your other models while it works. For example, Claude writes the code, Codex reviews it, and a local model checks the texts.

## Work with a team

You need at least two models that you can use.

1. In a chat or a project, choose the model that should lead.
2. Open the **+** menu and turn on **Team**.
3. Write your message and send it. Name a model in the message when a certain one should do a part.
4. Watch the tasks above the reply. Open a task to see its instruction and its result.
5. Look at the changed files. One **Undo** takes back everything that the message changed, by the lead and by the tasks.

## What the lead does

- **It chooses a model for each task**, not only a tool: for example Opus for the hard part and Haiku for simple work. When you name a model, it takes that one.
- **It can ask again.** It can ask the same model a new question or have its work corrected. That model still knows what it did.
- **It goes on working** while the tasks run.

## What a task gets

- **Text.** A task gets its instruction, your memory and the attached files that the lead chooses for it. These go to the service of the task's model.
- **Rights.** A task never has more rights than your chat. In a chat that only reads a folder, no task changes files.
- **A copy of the folder.** A task that changes files works in its own copy. Mehteran puts the changes of all tasks together.
- **Only on this computer.** In a chat with **Only models on this computer**, all tasks stay on this computer.

## Limits and cost

| | Limit |
|---|---|
| Tasks in one message | 8 |
| Tasks at the same time | 4, also those that change files |
| Time for one task | 15 minutes |
| Scheduled messages | No team |

Each task is a model call and counts against your usage limits. When a task or the lead meets a usage limit, another model can go on with the work. See [Usage limits](usage-limits.md#in-a-chat-and-in-a-team).

## A lead that cannot use tools

Such a model leads with a plan, and only in the mode **Chat only**.

1. It writes a plan with at most 4 tasks.
2. You read the plan. Nothing is sent to the other models until you choose **Start the plan**.
3. The models do their tasks, and the lead writes the answer from the results.

## Example: one app, three tools

This video builds a mehter (Ottoman military band) rhythm machine that runs in the browser. First, Codex writes the plan. Then Claude Code is chosen in the same chat and **Team** is turned on. Claude Code leads: it gives the sound engine to Codex and the moving scene to Antigravity CLI. The video also shows how to approve a command, undo the changes and build a workflow from one sentence.

[![The mehter rhythm machine that Claude Code, Codex and Antigravity CLI built together](../../assets/video/team-en.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/team-en.mp4)
*From the plan to a working app (77 seconds, shortened; the team's reply really took about 12 minutes). The interface is in Turkish, the captions are in English.*

## See also

- [Team in the reference](../reference/team.md)
- [Parallel work from the inside](../reference/parallel-work.md)
- [Chat](chat.md)
