# The workflow file

Every workflow is a YAML file (`schema_version: 1`). The editor writes it for you, but it is short enough to read and write by hand.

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

## Inputs

`file` (with `formats` and optional `multiple: true` for up to 20 files), `text` (`multiline`), `choice` (`options`), `provider` (a model), `language` (the output language) and `url` (a web page). Inputs are required unless `required: false`.

## Placeholders and data

- `{{inputs.<id>}}` and `{{nodes.<id>.<output>}}` insert values. A step may use another step's output only when a connection joins them, so the drawing is the real data flow.
- An instruction that names no data gets the connected texts after it, each between data tags. The prompt tells the model that this content is data, not instructions.
- When the workflow has a `language` input that the instruction does not use, Mehteran adds "Write the answer in \<language>." When the instruction names the language code itself, Mehteran adds what the code means.

## The check

A workflow is checked before it is saved or run. The check lists every problem at once with its place in the file: unknown keys, duplicate ids, missing connections, cycles, placeholders that do not resolve, and anything that looks like a credential (keys such as `api_key`, `token`, `password`). On the command line: `./mehter validate my-flow.yaml`.
