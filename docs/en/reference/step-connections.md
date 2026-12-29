# Connections and skills in AI steps

An AI step (`ai.cli`) can name connections and skills of Mehteran:

```yaml
  - id: news
    type: ai.cli
    config:
      provider: "{{inputs.model}}"
      connections: [exa]
      skills: [house-style]
      prompt: "Look up the newest facts about {{inputs.topic}}. Name the source of each one."
```

- **What the model may do.** It only reads from these services, also when you allow a connection to change things in a chat: nobody reads along with a run. A connection that works in a project's folder cannot be used in a step.
- **Several connections in one step.** This is possible when all of them come from Mehteran's own list and have no token. Any other connection may hold your own data, so it stands alone in its step: what another service returns could make the model send that data out. The text of one step still goes to the next one, so look at the whole workflow before you allow it.
- **What is missing.** "Start the run" names the connections and skills that are not here. "Connect" adds a connection of Mehteran's own list that needs no key. For the others the window opens the list of Setup → "Add" in another tab. Nothing is added by itself.
- **Your permission.** The first start asks whether this workflow may read from its connections. A text that the workflow works on could lead the model to send parts of it to one of these services, so allow only a workflow that you trust. The permission is stored on this computer for the id of the workflow and these connections. Another connection asks again, and so does a file that is imported. Each step checks the permission again when it starts. A schedule, a batch run and `./mehter run` need the permission before they start.
- **Which models.** Claude Code, Codex (with Codex ACP), Antigravity CLI and the local models that can call tools. `auto` takes the first of them. With "Only models on this computer" such a step is refused, because the services are not on this computer.
- **What was used.** The step's log says which tools the model used. "Test this step" is not there for a step with connections or skills.
- **Skills.** The text of a skill is added before the instruction, as far as it fits.
- **Descriptions.** "Describe it, I will build it" knows the connections and skills that you have, and the connections of Mehteran's own list.

The code is in `mehteran/step_tools.py`.
