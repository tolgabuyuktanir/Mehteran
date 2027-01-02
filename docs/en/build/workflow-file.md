# The workflow file

Every workflow is one YAML file. The visual editor writes it for you, but it is short enough to read and write by hand. The file, the canvas and the run form are three views of the same workflow.

## An example

This workflow reads a paper, asks a model for a review and saves it:

```yaml
schema_version: 1
id: paper-review
name: {tr: Makale incelemesi, en: Paper review}
category: research
inputs:
  - {id: paper, type: file, formats: [pdf, docx, md]}
  - {id: language, type: language}          # the output language, from the flag list
  - {id: model, type: provider, default: auto}
nodes:
  - {id: read, type: document.extract}       # no file named: the only file input
  - id: review
    type: ai.cli
    retries: 2
    config:
      provider: "{{inputs.model}}"
      prompt: Review this paper. List its strengths, its weaknesses and the missing citations.
  - {id: save, type: document.export, config: {formats: [md, docx, pdf]}}
connections:
  - {from: read.text, to: review}
  - {from: review.text, to: save}
outputs:
  - {id: report, from: save.docx, label: Report}
```

| Part | What it says |
|---|---|
| `inputs` | What you give when you start a run: the fields of the run form |
| `nodes` | The steps ([all types](step-types.md)) |
| `connections` | Which result goes to which step. This is also the order of the work. |
| `outputs` | The results that the run page shows first |

A step starts when the steps before it have finished. Steps that do not depend on each other run at the same time.

## Inputs

| Type | What the user gives | Options |
|---|---|---|
| `file` | A file | `formats`; `multiple: true` for up to 20 files |
| `text` | A text | `multiline` |
| `choice` | One of your choices | `options` |
| `provider` | A model | |
| `language` | The output language | |
| `url` | The address of a web page | `multiple: true` for up to 30 addresses |

An input is required unless you write `required: false`.

## How a step gets its text

- **By a connection.** When an instruction names no data, the connected texts are added after it. Each one stands between data tags. The prompt tells the model that this content is data, not instructions.
- **By a placeholder.** `{{inputs.<id>}}` and `{{nodes.<id>.<output>}}` insert a value where you write them. A step may use the output of another step only when a connection joins them. So the drawing is the real way of the data.
- **The language.** When the workflow has a `language` input that the instruction does not use, Mehteran adds "Write the answer in \<language>." When the instruction names the language code itself, Mehteran adds what the code means.

## Which model works

`provider` names the model of a step:

| Value | Meaning |
|---|---|
| `"{{inputs.model}}"` | The model that is chosen in the run form |
| `auto` | The first usable model of your order ([the choice](../start/connect-ai.md#automatic-model-choice)) |
| `claude`, `claude/opus`, `claude/opus@high` | This tool, this model, this thinking level |

With `privacy: local` at the top of the file, every model call of a run stays on this computer.

## The check

Mehteran checks a workflow before it is saved or run. The check lists every problem at once, with its place in the file:

- unknown keys and ids that are used twice,
- missing connections and circles,
- placeholders that lead nowhere,
- anything that looks like a password or a key (`api_key`, `token`, `password`).

A workflow with problems can be kept as a draft, but it cannot run. A draft cannot hold a password or a key either.

On the command line, `./mehter validate my-flow.yaml` does the same check.

## See also

- [Workflow file reference](../reference/workflow-file.md): every field and setting
- [Build your own workflow](build-a-workflow.md)
- [Command line](../help/command-line.md)
