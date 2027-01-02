# Connections and skills in AI steps

An AI step of a workflow can read from your connections, for example to search the web, and can work the way your skills describe. You add a connection or a skill once; every model that can use tools gets it, in a chat and in a step.

**In the architecture:** Orchestration, which checks your permission; Adapter, which gives the tools to the model ([the parts](architecture.md#the-parts)). **Code:** `mehteran/step_tools.py`. **How to use it:** [The toolbox](../use/toolbox.md).

## In the workflow file

Only the step type `ai.cli` has these fields. Each one is a list of at most 10 ids, as they are in Mehteran.

| Field | What it names | What the model gets |
|---|---|---|
| `connections` | Services from **Setup** | Tools that read from the service |
| `skills` | Skills from **Setup** | The text of the skill, before the instruction |

```yaml
  - id: news
    type: ai.cli
    config:
      provider: "{{inputs.model}}"
      connections: [exa]
      skills: [house-style]
      prompt: "Look up the newest facts about {{inputs.topic}}. Name the source of each one."
```

The file only names them. It never holds the address or the key of a service.

## What happens in a run

1. **Start the run** looks for connections and skills that are not here. A window names them.
2. The first start asks whether this workflow may read from its connections.
3. When the step starts, Mehteran checks the connections, your permission and the model again.
4. The model gets the reading tools of these connections and calls them as it needs.
5. The log of the step says which tools the model used, or that it used none.
6. Mehteran removes the conversation that the tool stored for this call.

## What is missing

The window **This workflow needs more** shows each missing part. Mehteran adds nothing by itself.

| State | What you can do |
|---|---|
| Not added; on Mehteran's own list, and needs no key | **Connect** adds it |
| Not added; any other connection | **Find it in the list** opens Setup → **Add** in another tab |
| Switched off | Switch it on in **Setup** |
| No tool that reads, or works only in a project's folder | Choose another connection; a step cannot use this one |
| A skill that is missing or switched off | Add it or switch it on in **Setup** |

A step whose connection or skill is gone when it starts fails.

## What the model may do

The model only reads. This is so even when you allow the connection to change things in a chat, because nobody reads along with a run.

What you allow matters, because reading also sends something: the question that the model asks goes to the service. A text that the workflow works on could lead the model to send parts of it there. Allow only a workflow that you trust.

### Several connections in one step

A step can have several connections only when all of them come from Mehteran's own list and have no token. Any other connection may hold your own data, so it stands alone in its step. Otherwise a text from one service could make the model send that data to another.

The text of one step still goes to the next one. Look at the whole workflow before you allow it.

### Memory

A step with connections gets only the facts from your [memory](memory.md) that a model outside this computer would get.

## Your permission

The window **Allow these connections?** asks once. **Allow and go on** stores the answer on this computer, in `configurations/workflow-connections.json` of the data folder.

- The permission is for the id of the workflow and the connections that it names.
- Mehteran asks again when the workflow names another connection, and after you import a file with this id.
- It forgets the permission when you delete the workflow or the connection.
- A schedule, a batch run and `./mehter run` cannot ask. Start the workflow once from its page and allow it there first.

Skills need no permission.

## Which models

| Model | A step with connections |
|---|---|
| Claude Code, Antigravity CLI | Yes |
| Codex | Yes, with Codex ACP |
| Local models that can call tools | Yes |
| `auto` | Takes the first of these |
| Other models | No; the run does not start |

With **Only models on this computer**, Mehteran refuses a step with connections, because the services are not on this computer. A step that has only skills works with every model.

## How much of a skill fits

The skills of a step share about a quarter of the model's context. Each one gets at least 1,000 characters. What does not fit is left out, and a note in the prompt says so.

## In the editor

- You choose connections and skills in the AI step, or ask for them in your own words. The model that writes a draft knows your connections, your skills and Mehteran's own list.
- **Test this step** is not there for a step with connections or skills.

## See also

- [Connections](connections.md)
- [Skills](skills.md)
- [Building a workflow in the app](building-workflows.md)
- [Workflow file reference](workflow-file.md)
- [Security design](security.md)
