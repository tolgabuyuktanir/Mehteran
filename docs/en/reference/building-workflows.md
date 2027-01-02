# Building a workflow in the app

You can build a workflow on a canvas, or describe it and let a model write the first draft. Both ways make the same [workflow file](workflow-file.md), and the same check looks at it.

**In the architecture:** Orchestration; a model that writes a draft or tests a step runs in a Worker ([the parts](architecture.md#the-parts)). **Code:** `mehteran/drafting.py`, `mehteran/schema.py`, `mehteran/ui/editor.js`. **How to use it:** [Build your own workflow](../build/build-a-workflow.md).

## Ways to start

| Start | Where | Who writes the steps |
|---|---|---|
| **What would you like to do?** | The box on top of the **Workflows** tab | A ready workflow that fits, or a model |
| **New workflow** | The **Workflows** tab | You, on an empty canvas with three starters |
| A copy of a template | **Open in the visual editor** | The template; you change your copy |
| A file | **Import** | Its author; see [Built-in templates](templates.md) |

When you edit a built-in template, the editor opens your own copy with the id `<id>-copy` and `based_on`. The first **Save** creates it.

## What would you like to do?

1. Write what you want to do. While you write, up to three ready workflows that fit show under the text, also your own. The page compares your words with the names and descriptions in Turkish and English, without asking a model. A click opens the run form.
2. When none fits, select **Build the workflow**. The box names the model: the one that you last chose for **Describe it, I will build it** in this browser, or else the automatic choice of your installed tools.
3. The model writes the workflow with the instruction of every AI step. The box shows **Transcript of the AI tool** live; **Stop** ends the work.
4. A draft that passes the check is saved to your workflows, and its page opens on **Run**. Nothing runs until you start it. A draft that does not pass opens in the editor with its problems.

The page then shows the card **Here is what I built** with the steps and their instructions:

| On the card | What it does |
|---|---|
| **Edit the instruction** | Changes one instruction in place |
| **Change** | Takes one sentence, for example "make it shorter". The model writes the workflow again from its file and the sentence. A result that passes the check replaces it; otherwise the workflow stays as it was |
| **Looks good** | Closes the card |
| **Delete** | Deletes the workflow |

## A new workflow

**New workflow** asks only for the name. Mehteran makes the id from it: "Haftalık İş Raporu" gives `haftalik-is-raporu`. It adds a number while the id is taken, and uses `workflow` when the name has no Latin letters. You can write another id under **Advanced settings**. After the first save the id does not change.

The empty canvas offers three starters:

- **Read a document → AI → Save**
- **A text I type → AI → Save**
- **Describe it, I will build it**

The first two add the steps, their connections and the inputs of the run form: the file or the text, the model and the language of the answer. One **Undo** brings the empty canvas back. The editor names no problem before the first step.

## The canvas

### Add a step

Select a step type in the palette. Mehteran then does all of this as one **Undo** step:

- It puts the new step to the right of the selected step and connects the two. When no step is selected, it takes the step that was added last. The earlier step must give a text.
- After a condition, it uses the first branch that leads nowhere yet.
- A step that asks a model gets the first model input of the run form. When there is none, Mehteran makes one.
- A step that reads a document gets no connection. It takes the only file input of the run form, or a new one when there is none.
- A video step also takes the picture of every image step.

A step that you drop on the canvas is connected only from the selected step. On a narrow window the palette is folded into one button, **+ Add step**: under 1680 pixels for an existing workflow, under 1100 pixels for a new one.

### Choose the model of a step

The model is one list: the model inputs of the run form, the automatic choices and the tools. **Details** holds the tool's model, its thinking level, the written value for a name that is not in the lists, and **Test this model**.

### Fields and languages

The panel of a step first shows the fields that matter most. `GET /api/node-types` marks them with `basic`; the other fields are under **Advanced settings**.

A name, description or label has one field, in the language of the interface. The text for the other language (Turkish or English) is under **Advanced settings**. Until you write one there, both languages show the same text.

## Problems and warnings

The editor names the step by its title and the field by its label. A click opens that field.

| | Problem | Warning |
|---|---|---|
| Meaning | The workflow does not pass the check | It passes, but probably does not do what you want |
| Running | Blocked | Allowed; **Run** shows the warning too |
| Saving | Only with **Save as draft**; a draft cannot run until it passes the check | Allowed |

There are four warnings:

- A step has no incoming connection, and its instruction uses no field of the run form. Steps that read a file, make a picture or a video, or run code are left out.
- A video step has no narration and no connected text.
- Nobody uses the result of a step.
- The workflow has no step that saves files or makes a video, and names no result.

A draft never contains credentials.

## Describe a change

The box **Describe a change** takes your words and lets a model change the workflow. It is in two places:

| | On the **Instructions** tab | In the editor |
|---|---|---|
| Where | Under the steps | The **General** tab of the panel, with no step selected |
| What the model gets | The saved workflow | The workflow with your unsaved edits, at most 60,000 characters of YAML |
| A result that passes the check | Is shown first; you save it, or save it as your copy of a template | Replaces the workflow on the canvas as one **Undo** step |
| Saved | When you choose to save the change | When you select **Save** |
| The model | The same as for the box on top of the **Workflows** tab | The same |
| With `privacy: local` | The setting does not change the model | The workflow goes only to a local model |

In the editor, the id, the author, `based_on`, the privacy setting and the positions of the remaining steps do not change. If you edit the workflow while the model works, the editor does not apply the answer.

A small model may drop something, for example the text that a step works on. When no step uses a field of the run form any more, a warning names the field. The **Change** button on the card gives the same warning.

## Describe it, I will build it

On the empty canvas you write what the workflow should do, in at most 4,000 characters, and choose the model.

1. The model writes the draft in one call.
2. If the draft does not pass the check, one more call repairs it with the list of problems.
3. The draft opens unsaved, with a note that asks you to check the instruction of every step. A draft that still has problems opens on the YAML tab.

Mehteran never saves or runs this draft by itself. The server works on at most two drafts or step tests at once.

What a draft looks like:

- Each step that asks a model uses a model input of the run form: one for the whole workflow, or one per role when you ask for different models. A model input that no step uses is left out.
- It saves the final text, and an earlier result when you ask for it, each in the formats that you name. Without a format it saves Markdown and Word.
- It has a `language` input and uses steps with [instructions only](workflow-file.md).
- It can use your [connections and skills](step-connections.md), and the connections of Mehteran's own list.

Mehteran sends your description to the tool of the model that you choose, like the prompt of any step.

## Test this step

**Test this step** runs one step with your unsaved changes. It is under the instruction of an AI step without connections and skills, and under the question of a condition that asks a model.

- The texts of the earlier steps come from the last run in which those steps finished; the panel names that run. You can also paste a sample text.
- The panel shows the model, the usage of its tool and the answer.
- It is one model call. A repair of the answer's format may add one. The calls count on the usage page.
- Mehteran saves nothing, and the source run does not change.

## How the server does it

A draft and a test are jobs of the server. The model call runs in its own process, like a step of a run, so **Stop** ends the tool too.

| Route | What it does |
|---|---|
| `GET /api/node-types` | The step types and their fields, from `nodes.REGISTRY` |
| `POST /api/editor/draft` | Starts a draft or a change |
| `POST /api/editor/try` | Starts a test of one step |
| `POST /api/editor/try/source` | Finds the run whose texts the test can use |
| `POST /api/editor/jobs/<id>` | The state and the live log |
| `POST /api/editor/jobs/<id>/cancel` | Stops the job |

The prompt for a draft holds a summary of the step types, the rules, two example files, and your description between data tags. The files of a job are in `jobs/editor/` of the data folder. They are removed with the job, and when the server starts.

`schema.warnings()` makes the warnings. No built-in template has one (`tests/test_mehteran_drafting.py`).

## See also

- [Workflow file reference](workflow-file.md)
- [Connections and skills in AI steps](step-connections.md)
- [Built-in templates](templates.md)
- [How a run works](how-a-run-works.md)
