# Workflow file reference

A workflow is one YAML file: the fields of its run form, its steps and the connections between them. This page lists every field that the file may have.

**In the architecture:** Orchestration; each model call of a step becomes a Request ([the parts](architecture.md#the-parts)). **Code:** `mehteran/schema.py` (the check), `mehteran/nodes.py` (the step types), `mehteran/placeholders.py`. **How to use it:** [The workflow file](../build/workflow-file.md).

The file says what has to be done and in which order. Mehteran starts a tool or a model for each step, passes the results on and keeps them. The file holds no key and no password.

## A complete example

```yaml
schema_version: 1
id: my-review
name: {tr: İnceleme, en: Review}
description: Reviews a paper and saves the review.
version: "1.0"
category: research
inputs:
  - {id: paper, type: file, label: {tr: Makale, en: Paper}, formats: [pdf, docx, epub, md, txt]}
  - {id: language, type: language}
  - {id: model, type: provider, default: auto}
  - {id: note, type: text, multiline: true, required: false, default: ""}
nodes:
  - id: extract
    type: document.extract
    config: {file: "{{inputs.paper}}"}
  - id: review
    type: ai.cli
    retries: 2
    timeout: 900
    config:
      provider: "{{inputs.model}}"
      prompt: |
        Review this paper. Write in {{inputs.language}}.
        Note from the reader: {{inputs.note}}
        {{nodes.extract.text}}
  - id: save
    type: document.export
    config: {source: "{{nodes.review.text}}", title: Review, lang: "{{inputs.language}}", formats: [md, docx, html]}
connections:
  - {from: extract.text, to: review}
  - {from: review.text, to: save}
outputs:
  - {id: report, from: save.docx, label: Report}
layout:
  extract: {x: 0, y: 0}
  review: {x: 324, y: 0}
  save: {x: 648, y: 0}
```

Check a file with `./mehter validate my-review.yaml`.

## Top-level fields

| Field | Values | Needed | Meaning |
|---|---|---|---|
| `schema_version` | `1` | yes | The version of this format |
| `id` | an id | yes | The name of the file in your library. See [Ids and texts](#ids-and-texts) |
| `name` | a text or `{tr, en}` | yes | The name that the library shows |
| `description` | a text or `{tr, en}` | no | What the workflow does |
| `version`, `category` | up to 80 characters | no | Your version number; the group in the library |
| `tier` | `core`, `experimental` | no | `core`: the "Start here" group. `experimental`: a badge and a notice |
| `privacy` | `local` | no | Every model call of a run stays on this computer |
| `based_on`, `author` | up to 80 characters | no | The template that it was made from; who shared it. "Share" writes both |
| `inputs` | a list | no | The fields of the run form |
| `nodes` | a list | yes | The steps |
| `connections` | a list | no | Which result goes to which step |
| `outputs` | a list | no | The results that the run page names |
| `layout` | a map | no | Where the editor draws each step |

### Ids and texts

- **Ids** start with a lower-case letter. Then come lower-case letters, digits, `-` and `_`, 64 characters at most.
- **Texts for people** (`name`, `description`, `label`) are one text, or a map such as `{tr: Makale, en: Paper}`, up to 2,000 characters for each language. Another interface language shows the English text.

### outputs

Each entry has `id`, `from` (`<step>.<output>`) and an optional `label`. Without `outputs` the run page shows the files that the steps saved. It always shows the video of a `video.make` step.

### layout

The visual editor writes `layout`; the engine ignores it. Each entry is a step id with exactly `x` and `y`, whole numbers from −100000 to 100000 (canvas pixels). Without `layout` the editor places the boxes in flow order, in several rows when one row would be too small to read.

## Inputs

An input is one field of the run form.

| Field | Values | Default | For | Meaning |
|---|---|---|---|---|
| `id` | an id | needed | all | The name in `{{inputs.<id>}}` |
| `type` | see below | needed | all | The kind of field |
| `label`, `description` | a text or `{tr, en}` | none | all | The texts of the field |
| `required` | `true`, `false` | `true` | all | May a run start without it? With `false`, the run form shows the field under "Optional", so its texts need not say it |
| `default` | depends on the type | none | all but `file` | The value at the start |
| `formats` | a list of file types | all | `file` | The files that the field accepts |
| `multiple` | `true`, `false` | `false` | `file`, `url` | Several files or addresses |
| `options` | a list of texts or `{value, label}` | needed | `choice` | The choices, each up to 200 characters |
| `multiline` | `true`, `false` | `false` | `text` | A large text box |

### Input types

| Type | What the person gives | `default` |
|---|---|---|
| `file` | One file, or 1 to 20 files with `multiple: true`, 500 MB together | not allowed |
| `text` | A text of up to 200,000 characters | a text, or a `{tr, en}` map |
| `choice` | One of `options` | one of the values |
| `provider` | A model, see [Which model](#which-model) | the name of a model |
| `language` | A language, see [the output language](#the-output-language-for-template-authors) | a language code |
| `url` | One web address, or up to 30 with `multiple: true`, one per line | an address, or several lines |

- A `text` default as a map, such as `{tr: "genel okur", en: "the general reader"}`, follows the interface language. It falls back to English, then to the text that is there.
- A `url` input with `multiple: true` skips empty lines and lines that start with `#`.

### File types

| `formats` | How `document.extract` reads them |
|---|---|
| `pdf`, `docx`, `epub`, `md`, `txt` | The text. A scanned PDF goes through text recognition (OCR) |
| `pptx` | The text, the tables and the speaker notes of each slide |
| `csv`, `tsv`, `xlsx` | Markdown tables |
| `png`, `jpg`, `jpeg`, `tif`, `tiff` | Text recognition with Tesseract |
| `odt`, `rtf` | Pandoc |
| `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv` | Speech to text with whisper.cpp |

OCR, Pandoc and speech to text are [local tools](local-tools.md) that you install in Setup.

## The output language (for template authors)

Use an input of type `language` with the id `language` for the language that a workflow writes in:

```yaml
inputs:
  - {id: language, type: language, label: {tr: Rapor dili, en: Report language}}
```

- **The run form** shows every language with its flag and starts at the interface language. Leave out `default`: with `default: en` a Turkish user gets English documents unless they change it.
- **The value** is the language code (`tr`, `en`, `ar`, `uz`). Give it to an export step as `lang: "{{inputs.language}}"`.
- **An instruction needs no sentence about the language.** When it does not use `{{inputs.language}}`, Mehteran adds `Write the answer in <language>.`
- **An instruction that names the code** gets its meaning at the end, for example `The language code "sq" means Albanian.` A small model may not know the code.
- **Without a value**, a run from the command line or the API uses the message language (`--lang`, `X-Lang`).

`options` is not allowed here. To offer only some languages, use a `choice` input with the id `language` and language codes as its options: `options: [tr, en, ar]`. The form shows them with flags, and starts at the interface language when it is one of them.

## Fields of every step

| Field | Values | Default | Meaning |
|---|---|---|---|
| `id` | an id | needed | The name in connections and in `{{nodes.<id>.<output>}}` |
| `type` | a [step type](#step-types) | needed | What the step does |
| `label` | a text or `{tr, en}` | the id | The title of the step |
| `description` | a text or `{tr, en}` | none | What the step does, in one sentence. The engine ignores it |
| `config` | a map | empty | The settings of the type |
| `retries` | 0 to 10 | by type | More attempts after a failure |
| `timeout` | 1 to 86400 seconds | by type | The time limit of one attempt |
| `fallback_provider` | a model | none | The model that goes on when the step's model is at its usage limit or fails |

- An `approval` step takes no `retries` and no `timeout`: it waits for a person.
- `fallback_provider` is allowed only for types with a `provider` setting. A step with an `auto` model tries the next models of your order first. After a failure the other model gets one attempt; a browser agent step does not change its model after a failure.
- The **Instructions** tab and the editor show `description` above the instruction. It is removed when the instruction changes and no new description is written with it.

### Which model

`provider`, `review_provider`, `fallback_provider` and the value of a `provider` input name a model in the same way:

| Value | Meaning |
|---|---|
| `auto` | The first model of your order that may do the work now |
| `auto:strong`, `auto:fast` | The same order, with the strong or the fast model of each tool |
| `auto:local` | The first model on this computer |
| `claude`, `codex`, `ollama` | A tool with its usual model |
| `claude/opus` | A tool and a model |
| `claude/opus@high` | Also a thinking level |
| `my-agent` | [Your own agent](../use/own-agents.md), by the id of its card, without a model or a level |
| `{{inputs.model}}` | What the person chose in a `provider` input. Nothing else may stand beside it |

The Resolver turns `auto` into a model when the run starts. A model chosen by name is never replaced silently. The Policy is asked at the start and again before each call ([AI tools](providers.md)).

## Step types

The column "Retries / time" has the defaults. "Call time" is `timeout` of the [settings file](data.md), 1200 seconds unless you changed it. It applies when the step has a `provider`.

| Type | Name in the app | Outputs | Retries / time |
|---|---|---|---|
| `document.extract` | Extract document text | `text` | 0 / 3600 s |
| `ai.cli` | AI step | `text` | 2 / call time |
| `ai.map` | AI for each part (loop) | `text` | 2 / call time, for each call |
| `ai.refine` | Check and correct | `text`, `issues` | 2 / call time, for each call |
| `ai.agent` | Browser agent | `text` | 0 / 1800 s, or the call time when that is longer |
| `condition` | Condition | `true`, `false` | 0 / 60 s, with a model: call time |
| `approval` | Human approval | `text`, `comment` | none |
| `text.merge` | Merge texts | `text` | 0 / 60 s |
| `document.export` | Export document | one file for each format | 0 / 300 s |
| `code.python` | Run Python code | `text`, `file`, `image` | 0 / 300 s |
| `image.generate` | Create an image | `image` | 1 / 600 s, a diagram: call time |
| `video.generate` | Generate a video | `video` | 0 / 3600 s |
| `video.make` | Create a video | `video`, `subtitles` | 0 / 1800 s |
| `share.x` | Share on X | `text`, `url` | 0 / 60 s |
| `expense.validate` | Validate expense tables | `text` | 0 / 600 s |
| `video.check` | Check video tools | `text` | 0 / 600 s |
| `video.preview` | Voice preview | `audio` | 0 / 600 s |
| `video.series` | Render video series | `zip` | 0 / 600 s |

In the tables below, "needed" means that the check refuses the step without the field. Settings that take a text may use [placeholders](#placeholders), unless the table says otherwise.

### document.extract

Reads a file or a web page into text. No model is called.

| Field | Values | Default | Meaning |
|---|---|---|---|
| `file` | exactly one placeholder: a `file` or `url` input, or the file output of a step | the only `file` or `url` input | What to read |
| `max_chars` | a whole number | no limit | Cuts each file after this many characters |
| `max_age_days` | 1 to 3650, or a placeholder | all items | Feeds: only the items of the last days |
| `ocr` | `auto`, `always`, `never` | `auto` | Text recognition; `auto`: only pages without a text layer |
| `ocr_languages` | Tesseract codes joined with `+`, such as `tur+eng` | `tur+eng`, as far as installed | The languages of the page. For Ottoman: `ara` or `fas` |
| `speech_model` | `auto`, `tiny`, `base`, `small`, `medium`, `large-v3-turbo-q5_0` | `auto` | The whisper.cpp model for audio and video |
| `speech_language` | `auto`, `tr`, `en`, `ar`, `fa`, `ur`, `de`, `fr`, `es`, `it`, `ru`, `az`, `nl`, `pt`, `zh`, `ja` | `auto` | The spoken language |

- With several files or addresses, each text stands between `<document name="<name>" index="<n>">` and `</document>`. An `ai.map` step with `split: files` takes them apart again.
- `text` is empty when an optional input was left empty.

**Tables.** The first row is the header. A CSV may use a comma, a semicolon, a tab or a vertical bar; Mehteran finds out which. The text is read as UTF-8, else as Windows Turkish (cp1254). Each visible sheet of an `.xlsx` file becomes a table under `## <sheet name>`, and dates become `2024-01-31`.

A note in the text says where one of these limits cut it: 1,000 rows and 40 columns for a table, 300 characters for a cell, 20 sheets, 500,000 characters for a file.

### Web pages and feeds

A `document.extract` step that reads a `url` input fetches the page from this computer (`mehteran/urlfetch.py`).

| Rule | Value |
|---|---|
| Addresses | `http` and `https`, up to 2,000 characters, no user name or password |
| Refused hosts | Each one that resolves to an address of this computer, the local network, a link-local, multicast or reserved address |
| Redirects | At most 3, each checked in the same way |
| Time and size | 10 seconds, 5 MB, no proxy |
| JavaScript | Not run: a page that builds its text in the browser gives little or no text |

The connection goes to the address that was checked. An HTML page becomes its title, headings, paragraphs and lists, without scripts, styles, navigation and forms. Plain text stays as it is. A PDF is read like an uploaded one.

**Feeds.** An RSS (0.9x, 1.0, 2.0) or Atom feed becomes a list of at most 50 items, newest first: title, date in UTC, link and a summary of up to 600 characters. An item without a date is kept when `max_age_days` is set. A line before the items says how many were kept. A feed with a DTD (`<!DOCTYPE>`, `<!ENTITY>`) is refused.

**Several addresses.** An address that cannot be read is noted in its place. The step fails only when none can be read.

### ai.cli

Asks one model. Its instruction goes to the tool that you chose, with the connected texts and your [memory](memory.md).

| Field | Values | Default | Meaning |
|---|---|---|---|
| `provider` | a [model](#which-model) | needed | Who answers |
| `prompt` | a text | needed | The instruction |
| `output` | `text`, `json` | `text` | `json`: the answer must be JSON; `text` is then the JSON with indents |
| `json_schema` | a JSON Schema object as text, without placeholders | none | With `json`: the form that the answer must have |
| `must_match` | a regular expression (Python, any case) | none | With `text`: what the answer must contain |
| `connections` | up to 10 ids | none | [Services that the model may read from](step-connections.md) |
| `skills` | up to 10 names | none | [Skills](step-connections.md) that the model follows |

**JSON.** Mehteran checks these keywords: `type`, `enum`, `const`, `required`, `properties`, `additionalProperties: false`, `items`, `minItems`, `maxItems`, `minLength`, `maxLength`, `minimum`, `maximum`. JSON inside a code fence is accepted. An Ollama model also gets the schema as its answer format.

**must_match.** Use it for a line that a condition reads, for example `Disagreements: \d+`. Then no condition takes a branch because the line is missing.

With either check, a wrong answer is asked for once more with the reason. A second wrong answer fails the attempt. So the estimate counts 2 calls for each attempt.

### ai.map

A loop: splits a text into parts and asks the model once for each part, at most 4 at a time.

| Field | Values | Default | Meaning |
|---|---|---|---|
| `source` | a text | the connected texts | What to split |
| `split` | `headings`, `paragraphs`, `chunks`, `files` | `chunks` | How to split |
| `chunk_chars` | 500 to 200000 | 12000 | With `chunks`: the length of a part |
| `max_items` | 1 to 200 | 50 | With more parts the step fails |
| `provider` | a model | needed | Who answers |
| `prompt` | a text | needed | The instruction for each part. May use the [item placeholders](#placeholders) |
| `heading` | `true`, `false` | `true` | Puts `## <title of the part>` above each answer |

- `headings`: splits at the highest heading level that the text has. Text before the first heading is a part too.
- `paragraphs`: one part for each paragraph.
- `chunks`: whole paragraphs, grouped up to about `chunk_chars` characters.
- `files`: one part for each file of a step that read several. The title is the file name.

`text` has the answers in order. Finished parts are kept, so a retry asks only for the others.

```yaml
  - id: chapters
    type: ai.map
    config:
      source: "{{nodes.extract.text}}"
      split: headings
      max_items: 150
      provider: "{{inputs.model}}"
      prompt: "Summarise chapter {{item.index}} of {{item.count}}: {{item.title}} {{item.text}}"
```

### ai.refine

One model writes a text, a second one checks it, and the first one corrects it.

| Field | Values | Default | Meaning |
|---|---|---|---|
| `provider` | a model | needed | Writes and corrects |
| `prompt` | a text | needed | The instruction |
| `criteria` | a text | none | More points to check. The instruction and the source are always checked |
| `review_provider` | a model | `provider` | Checks the text |
| `max_checks` | 2, 3 | 3 | The most checks |

The step ends when a check finds no problem, or at the last check. `issues` has the problems that the last check still found; without a problem it is empty. See [How a run works](how-a-run-works.md).

### ai.agent

A model opens sites in Chrome and reads them ([Browser agent steps](browser-agent.md)).

| Field | Values | Default | Meaning |
|---|---|---|---|
| `provider` | Claude Code, or `auto` | needed | Who drives the browser |
| `prompt` | a text | needed | The task |
| `sites` | host names, one per line | needed | The sites that the step may open. Another site stops it |
| `mode` | `read`, `act` | `read` | `act` also types and sends; an `approval` step must come before it |
| `headless` | `true`, `false` | `false` | Without a window |

`text` is the report of the model. A run with "Only models on this computer" refuses this step.

### condition

Tests a text and takes one of two branches.

| Field | Values | Default | Meaning |
|---|---|---|---|
| `value` | a text | the connected text | The text to test |
| `operator` | see below | `contains` | The test. A new condition in the editor starts with `ai` |
| `question`, `provider` | a text, a model | needed for `ai` | The question, and who answers it |
| `match` | a text | needed, but not for `ai`, `is_yes`, `empty` | What to compare with |
| `case_sensitive` | `true`, `false` | `false` | Is `A` different from `a`? |
| `pass` | a text | `value` | The text that the branch carries on |

| `operator` | `true` when |
|---|---|
| `ai` | the model answers the question about the text with yes |
| `contains`, `not_contains` | the text has `match`, or does not have it |
| `equals` | both are the same, without the spaces at the ends |
| `regex` | the regular expression `match` (Python) is found |
| `is_yes` | the first word of the text is yes |
| `empty` | the text has nothing but spaces |

`ai` and `is_yes` read the first word and ignore its formatting. Yes, y, true, evet, e and doğru mean `true`. No, n, false, hayır, h, yanlış and değil mean `false`. With `ai`, any other answer is asked for once more; then the step fails. With `is_yes` it fails at once: an unclear answer takes no branch. The answer of the model stays in the folder of the step (`answer.md`).

The operator is called `is_yes` because YAML reads a bare `yes` as true. See [Branches](#branches) for the connections.

### approval

Stops its branch until a person approves or rejects.

| Field | Values | Default | Meaning |
|---|---|---|---|
| `show` | a text | the connected texts | What the person sees |
| `instructions` | a text or `{tr, en}`, without placeholders | none | What to check |

`text` is the approved text. `comment` is what the person wrote.

### text.merge

Joins texts without a model. `template` is a text with placeholders; without it, the connected texts are joined in order, each under its step's title when there are several. This step also [joins branches](#branches).

### document.export

Saves Markdown text as files. It also [joins branches](#branches).

| Field | Values | Default | Meaning |
|---|---|---|---|
| `source` | Markdown text | the connected texts and pictures | What to save |
| `title` | a text | the id of the step | The title of the document; the subject of an e-mail |
| `lang` | a language code | `en` | The language of the document |
| `formats` | a list, see below | `[md]` | One file for each. Each format is an output, such as `save.docx` |
| `filename` | an id | the id of the step | The file name without its ending |
| `converter` | `auto`, `builtin`, `pandoc` | `auto` | Who writes Word. `auto`: Pandoc when it is installed and the text has formulas |

| Format | What you get |
|---|---|
| `md` | The Markdown text |
| `docx`, `html`, `pdf` | Markdown tables become real tables. `pdf` needs Typst |
| `epub` | An e-book. Needs Pandoc |
| `xlsx` | One sheet for each Markdown table, named after the heading above it. The header row is frozen and has a filter. Numbers in the language of the text (`1.234,56` in Turkish) become numbers |
| `pptx` | A 16:9 deck: a title slide, then a slide for each heading and after each `---`. Lines with `> ` become speaker notes. Long text gets a smaller font or a second slide |
| `eml` | An e-mail draft without sender and recipient. Your mail program opens it; Mehteran never sends mail |
| `json` | The JSON of the text, or its first table as a list of objects |
| `csv` | The first table, or JSON that is a list. UTF-8 with a mark for Excel. A cell that could run as a formula gets a `'` |

Links stay links in HTML, PDF and e-mail; Word shows "text (address)". `json`, `csv` and `xlsx` fail the step before anything is written when the text has neither JSON nor a table.

### Pictures in a document

Connect an image step or a Python step to the export step. Its picture goes where its connection stands in the list of connections: a text, the picture, a second text. The title of the step is the caption.

| Format | The picture |
|---|---|
| `docx`, `html` | In the text. The HTML page stays one file |
| `pdf` | A numbered figure |
| `pptx` | A slide of its own, with the title of its heading |
| `epub`, and `docx` written by Pandoc | In the text |
| `md`, `eml` | Only the caption, in italics |

- Word and PowerPoint need Typst to show an SVG drawing. Without it they show its description.
- Only the files of connected steps are read. An image line with another file or address stays text (`mehteran/pictures.py`).
- A written `source` places a picture itself, with a line of its own:

```markdown
![Caption]({{nodes.drawing.image}})
```

### code.python

Runs Python in a sandbox, without a model ([Python code steps](python-steps.md)).

| Field | Values | Default | Meaning |
|---|---|---|---|
| `code` | Python code, without placeholders | needed | It finds `text`, `texts`, `inputs` and `files` |
| `packages` | one package per line, up to 30, without placeholders | none | Installed after you agree |

`text` is what the code prints, `image` the first PNG or JPEG that it saves, and `file` the other file; several files come as one `.zip`.

### image.generate

Makes one picture from a description.

| Field | Values | Default | Meaning |
|---|---|---|---|
| `source` | see below | `openai` | Who draws |
| `prompt` | a text | needed | The description. Connected texts are added after it |
| `shape` | `square` 1:1, `landscape` 3:2, `portrait` 2:3, `wide` 16:9, `tall` 9:16 | `square` | The shape |
| `provider` | a model | needed for `diagram` | Who draws the diagram |

| `source` | Who draws | What leaves this computer |
|---|---|---|
| `openai` | GPT Image 2.6, billed for each picture | The description, to OpenAI |
| `gemini` | Nano Banana 3, billed for each picture | The description, to Google |
| `diagram` | The step's model writes an SVG drawing: one model call | The description, to that model |
| `local` | Z-Image Turbo with stable-diffusion.cpp, free | Nothing |
| `card:<id>` | [Your own model](../use/own-models.md) | See [Files of your own parts](#files-of-your-own-parts) |

- **The cloud services** need a key under **Setup → Image and video services**, or `OPENAI_API_KEY` and `GEMINI_API_KEY` in the environment at the start. A run that accepts only models on this computer refuses them.
- **`local`** needs "Pictures on this computer" from Setup, or `mehter install-local image` (about 6.7 GB). A picture takes about a minute on a Mac with Apple silicon. Linux and Windows use the processor and are much slower.
- **A diagram** is cleaned before it is saved: only shapes, text, gradients and styles stay.

`image` is `image.svg` for a diagram, else a picture file such as `image.png`.

### video.generate

Makes a short video with [your own video model](../use/own-models.md).

| Field | Values | Default | Meaning |
|---|---|---|---|
| `card` | `card:<id>` | needed | The model that you added |
| `prompt` | a text | needed | The description. Connected texts are added after it |
| `shape` | `wide` 16:9, `tall` 9:16, `square` 1:1 | `wide` | The shape |

`video` is an `.mp4`, `.webm` or `.mov` file. The run page plays the first two.

When the model's workflow loads exactly one picture, connect exactly one image step: it gives the start picture. Other workflows use the pictures that are named in their own file.

### video.make

Makes one MP4 from the pictures of the connected steps and a narration (`mehteran/movie.py`).

| Field | Values | Default | Meaning |
|---|---|---|---|
| `script` | a text | the connected texts | The narration |
| `voice` | `local`, `elevenlabs`, `none` | `local` | This computer's voice (macOS `say` or eSpeak NG), the cloud service, or silent |
| `shape` | `wide` 1280×720, `tall` 720×1280, `square` 1080×1080 | `wide` | The size |
| `lang` | a language code | the `language` input, else the interface language | The language of the narration |
| `subtitles` | `true`, `false` | `true` | Draws the subtitles into the video. `video.srt` is always written, and `video.vtt` for the player of the run page |

1. Each picture is a scene, in the order of the connections. The paragraphs are shared out over the scenes in order. Without a picture each paragraph is a scene on a dark ground.
2. A heading belongs to the paragraph after it. A rule (`---`) is not read.
3. A picture with nearly the shape of the video fills the frame. Another one is shown whole.
4. Typst draws the frames, the voice reads each scene, and FFmpeg writes the MP4. With `none` a scene lasts as long as its text takes to read.

The limits are 40 scenes, 20,000 characters, and 2,500 characters in one scene; a subtitle has at most 84 characters. Typst and FFmpeg must be installed; "Speech to text" in Setup brings FFmpeg.

`elevenlabs` sends the narration to ElevenLabs, needs its key (`ELEVENLABS_API_KEY`) and is refused when only local models may run. A new attempt does not pay again for scenes that were already spoken.

### share.x

`text` is the post (the connected text when it is empty), 4,000 characters at most. `url` opens the post window of X with the text filled in. You press "Post" yourself; Mehteran sends nothing.

### Steps of single templates

These steps were made for one template each. They work in other workflows too, but expect exactly the form below.

| Type | Fields (all needed, except `premium`) | What it does |
|---|---|---|
| `expense.validate` | `source` | Checks the tables of a text: 9 columns, at least one row, a currency code or `?` in column 4, plain amounts or `?` in columns 5 to 7. Gives the text on |
| `video.check` | `topics` (1 to 8 lines), `lang`, `premium` | Checks the topics, FFmpeg, ffprobe, Pango and the voice before a model is called. Gives the topics on |
| `video.preview` | `source` (the storyboard as JSON), `lang`, `premium` | Speaks the first scene into `preview.wav`. Needs FFmpeg |
| `video.series` | `source`, `topics`, `lang`, `platform`, `mode`, `premium` | Renders one MP4 for each topic into `videos.zip` |

- `premium` (default `false`) uses OpenAI for the pictures and ElevenLabs for the voice, with your keys. Without it the voice is the one of this computer.
- `platform` is `instagram`, `youtube`, `tiktok` or `whatsapp`. `mode` is `short` (about 20 seconds) or `standard` (about 40 seconds).
- `expense.validate` belongs to `receipts-to-expense-table`, the video steps to [Social video series](../use/video-series.md).

## Placeholders

| Placeholder | Value | Where |
|---|---|---|
| `{{inputs.<id>}}` | The value of an input. A file input gives its path; several files give one path per line | Settings that take a text |
| `{{nodes.<id>.<output>}}` | The output of a step; for a file, its path | The same, when a connection joins the two steps |
| `{{item.text}}`, `{{item.title}}` | The text and the title of the part | The `prompt` of `ai.map` |
| `{{item.index}}`, `{{item.count}}` | The number of the part, and how many there are | The `prompt` of `ai.map` |

- **One pass.** Text that a placeholder inserts is never searched for placeholders again. So a document cannot pull other values into a prompt.
- **Data, not instructions.** In a prompt each output of a step stands between `<data source="...">` and `</data>`, as do `{{item.text}}` and `{{item.title}}`. The prompt begins with a note that the content of these tags is data. A `</data>` inside the text is broken up.

## Connections

```yaml
connections:
  - {from: extract.text, to: review}   # one output
  - {from: extract, to: review}        # the whole step: its text
```

- `from` is `<step>.<output>` or `<step>`, `to` is a step. A connection from a whole step brings its `text`; into an export step or `video.make` also its picture.
- A step starts when all steps connected to it have ended. Steps that do not depend on each other run at the same time.
- A step may use the output of another step only when a connection joins them. So the drawing is the real flow of the data.
- The order of the list counts: texts and pictures arrive in this order.
- A connection may not close a circle. For a loop use `ai.map`.

### Instruction-only steps

A step may be only an instruction and a model. The connections say what it works on.

```yaml
schema_version: 1
id: minimal
name: Summary
inputs:
  - {id: doc, type: file}
nodes:
  - {id: read, type: document.extract}
  - {id: summary, type: ai.cli, config: {provider: claude, prompt: "Summarise this document in five points."}}
  - {id: urgent, type: condition, config: {operator: ai, provider: claude, question: "Does it ask for something urgent?"}}
  - {id: alert, type: ai.cli, config: {provider: claude, prompt: "Write a short alert for the manager."}}
  - {id: save, type: document.export, config: {formats: [md, docx]}}
connections:
  - {from: read.text, to: summary}
  - {from: summary.text, to: urgent}
  - {from: urgent.true, to: alert}
  - {from: summary.text, to: save}
  - {from: alert.text, to: save}
```

| Step | When it names no data | What it gets |
|---|---|---|
| `ai.cli`, `ai.refine`, `ai.agent`, a diagram | No `{{nodes.*}}` and no file input in the instruction | The connected texts after the instruction, each under its step's title and between data tags, and the line about the language |
| `ai.map` | No `source`; no `{{item.text}}` | The connected texts to split; each part after the instruction, and the line about the language |
| `text.merge`, `document.export` | No `template`, no `source` | The connected texts in order, each under `## <title>` when there are several |
| `condition`, `approval`, `share.x` | No `value`, no `show`, no `text` | The connected text |
| `document.extract` | No `file` | The only file or address input of the workflow |

Say in the instruction what the input is, what to do, and what the result looks like. Say also what to write when something is missing, for example: "If the notes name no date, write 'Unspecified'." **Test this step** in the editor shows what the model makes of it.

### Branches

A connection from a condition must name its branch, `true` or `false`:

```yaml
nodes:
  - id: gate
    type: condition
    config: {value: "{{nodes.assess.text}}", operator: is_yes}
  - id: escalate
    type: ai.cli
    config: {provider: claude, prompt: "Escalate: {{nodes.gate.true}}"}
  - id: reply
    type: ai.cli
    config: {provider: claude, prompt: "Reply: {{nodes.gate.false}}"}
  - id: report
    type: text.merge
    config: {template: "{{nodes.escalate.text}}{{nodes.reply.text}}"}
connections:
  - {from: assess.text, to: gate}
  - {from: gate.true, to: escalate}
  - {from: gate.false, to: reply}
  - {from: escalate.text, to: report}
  - {from: reply.text, to: report}
```

- The steps on the other branch are skipped. This does not fail the run.
- `text.merge` and `document.export` join branches: they run when at least one connection comes from a branch that was taken. The output of a skipped step is empty there.
- Every other step runs only when all its connections were taken.

## Validation

Mehteran checks a file before it is saved as finished, imported or run. The check lists every problem at once, with its place in the file. It refuses:

- unknown fields at any level, and a field or an id that appears twice;
- unknown step types, and values that a field does not allow;
- an AI step without an instruction or a model, an `ai` condition without a question or a model, and a reading step that cannot know its file;
- connections to a step or an output that does not exist, and circles;
- placeholders that lead nowhere, or to a step without a connection;
- a browser agent with `mode: act` and no approval before it;
- regular expressions and JSON Schemas that cannot be read, when they have no placeholder;
- anything that looks like a credential: fields such as `api_key`, `token` or `password`, and values that look like API keys.

| What | At most |
|---|---|
| The file | 1,000,000 characters |
| `nodes` | 100 |
| `inputs`, `outputs` | 30 each |
| `connections` | 400 |
| One text in `config` | 200,000 characters |

**Warnings** do not stop a run. They name a step without an input, a step whose result nobody uses, and a workflow that saves nothing. The editor can keep a file with problems as a draft; a draft does not run.

## Files of your own parts

A workflow names your own agents and models by the id of their card. You add them on the page; Mehteran keeps them as files in `<data>/configurations/cards/`. An id has lower-case letters, digits and `-`, 40 characters at most, and is made from the name.

| Part | In the workflow | Files |
|---|---|---|
| An agent (`mehteran/agents.py`) | `provider: my-agent` | `<id>.json` |
| A model in ComfyUI (`mehteran/cards.py`, `mehteran/comfyui.py`) | `source: "card:<id>"`, `card: "card:<id>"` | `<id>.json`, and `<id>.workflow.json` from ComfyUI's **Export (API)** |

```json
{"name": "My agent", "kind": "agent", "socket": "acp", "connect": {"command": ["opencode", "acp"]}}
```

```json
{"name": "My pictures", "provides": "image.generate", "socket": "comfyui",
 "connect": {"url": "http://127.0.0.1:8188", "inputs": {"prompt": [["6", "text"]], "seed": [["3", "seed"]]}}}
```

- `inputs` says which inputs of the ComfyUI workflow get the `prompt`, `width`, `height`, `seed` and, for a video, the `picture`.
- A file with an unknown field or a wrong value gives a message in the list. The other parts keep working.
- The card does not say where a part runs or what it costs. The trial finds this out and keeps it in `<data>/configurations/card-states.json`.

### What a run may do with them

- **An agent** works only after its trial. `auto` never takes it, and a run that accepts only models on this computer refuses it.
- **A model with a node that is not ComfyUI's own** stays "not known". Only a step that names it can use it, not a run that accepts only models on this computer.
- **A paid model, or one with unknown nodes,** must be tried in Setup before a step can use it: there you agree to it.
- **A scheduled or batch run** uses only a model that was tried.
- **A node that changed in ComfyUI** since the trial: the step is refused before any work, and the model counts as not tried.
- **A part that is not there** is reported before the run starts (`cards` in `POST /api/needs`), and in the import preview.

ComfyUI keeps the result in its output folder, the job with its description in its history, and a start picture in its temporary folder.

## See also

- [Building a workflow in the app](building-workflows.md)
- [How a run works](how-a-run-works.md)
- [Connections and skills in AI steps](step-connections.md)
- [Built-in templates](templates.md)
