# Team

With **Team** on, several models work on one message. The model that you chose becomes the Mehterbaşı, the lead. It starts at once and gives tasks to your other models while it works, also in a project. For example, Claude writes the code, Codex reviews it, and a local model checks the texts.

- **Up to 4 tasks run at the same time**, also those that change files. Each of these works in its own copy of the folder, and Mehteran puts the changes together.
- **The lead chooses a model for each task**, not only a tool: for example Opus for the hard part and Haiku for simple work. When you name a model in your message, it takes that one.
- **The lead can ask again.** It can ask the same model a new question or have its work corrected; that model still knows what it did.
- **What a task gets**: your memory and the attached files that the lead chooses for it.
- **What you see**: over the reply, each task's model, result and changed files. One **Undo** takes back everything that the message changed.
- **Cost**: each task is a model call and counts against your usage limits. A message has at most 8 tasks.
- **A usage limit in a task**: with an automatic choice, another model goes on with the task, or with the work of the lead. [Details](usage-limits.md#in-a-chat-and-in-a-team).
- **A model that cannot use tools** leads with a plan instead: at most 4 tasks, only with **Chat only**, and nothing is sent until you choose **Start the plan**.
- A team needs at least two models that you can use. A scheduled message has no team.

## Example: one app, three tools

This video builds a mehter (Ottoman military band) rhythm machine that runs in the browser. First, Codex writes the plan. Then Claude Code is chosen in the same chat and **Team** is turned on. Claude Code leads: it gives the sound engine to Codex and the moving scene to Antigravity CLI. The video also shows how to approve a command, undo the changes and build a workflow from one sentence.

[![The mehter rhythm machine that Claude Code, Codex and Antigravity CLI built together](../../assets/video/team-en.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/team-en.mp4)
*From the plan to a working app (77 seconds, shortened; the team's reply really took about 12 minutes). The interface is in Turkish, the captions are in English.*

The details are in the [full reference](../reference/team.md).
