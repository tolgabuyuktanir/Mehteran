# Team

With **Team** on, several models work on one message. The model that you chose becomes the Mehterbaşı, the lead. It starts at once and gives tasks to your other models while it works, also in a project. For example, Claude writes the code, Codex reviews it, and a local model checks the texts.

- **Up to 4 tasks run at the same time**, also those that change files. Each of these works in its own copy of the folder, and Mehteran puts the changes together.
- **The lead can ask again.** It can ask the same model a new question or have its work corrected; that model still knows what it did.
- **What a task gets**: your memory and the attached files that the lead chooses for it.
- **What you see**: over the reply, each task's model, result and changed files. One **Undo** takes back everything that the message changed.
- **Cost**: each task is a model call and counts against your usage limits. A message has at most 8 tasks.
- **A model that cannot use tools** leads with a plan instead: at most 4 tasks, only with **Chat only**, and nothing is sent until you choose **Start the plan**.
- A team needs at least two models that you can use. A scheduled message has no team.

The details are in the [full reference](../reference/team.md).
