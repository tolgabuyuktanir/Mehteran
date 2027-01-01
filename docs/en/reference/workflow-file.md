# Workflow file reference

A text input’s `default` can be a string shared by all languages or a map such as `{tr: "genel okur", en: "the general reader"}`. The run form and runs started without a value use the interface language, falling back to English and then to the available translation.

```yaml
schema_version: 1
id: my-review                 # lower-case letters, digits, "-" and "_"; at most 64
author: Ayşe Yılmaz           # optional, at most 80 characters: who shared the file ("Share"); based_on likewise
name: {tr: İnceleme, en: Review}   # a text, or a {tr, en} map (the same for description and labels)
description: What the workflow does.
version: "1.0"
category: research
inputs:
  - {id: paper, type: file, label: {tr: Makale, en: Paper}, formats: [pdf, docx, epub, md, txt]}
  - {id: sources, type: file, multiple: true, required: false, formats: [pdf, md, csv, xlsx]}   # several files
  - {id: language, type: language}   # the output language: any language, chosen from the flag list (see below)
  - {id: model, type: provider, default: auto}
  - {id: note, type: text, multiline: true, required: false, default: ""}
nodes:
  - id: extract
    type: document.extract
    config: {file: "{{inputs.paper}}"}
  - id: review
    type: ai.cli
    retries: 2                 # extra attempts (0 to 10)
    timeout: 900               # seconds per attempt
    config:
      provider: "{{inputs.model}}"   # or a fixed name: claude, claude/opus, claude/opus@high
      prompt: |
        Review this paper. Write in {{inputs.language}}.
        {{nodes.extract.text}}
  - id: save
    type: document.export
    config: {source: "{{nodes.review.text}}", title: Review, lang: "{{inputs.language}}", formats: [md, docx, html]}
connections:
  - {from: extract.text, to: review}
  - {from: review.text, to: save}
outputs:
  - {id: report, from: save.docx, label: Report}
layout:                        # optional: where the editor draws each node
  extract: {x: 0, y: 0}
  review: {x: 324, y: 0}
  save: {x: 648, y: 0}
```

Top-level fields: `schema_version: 1`, `id`, `name`, `description`, `version`, `category`, `tier` (optional; `core`: the "Start here" group), `privacy` (optional; `local`: every model call of a run stays on this computer), `based_on`, `author`, `inputs`, `nodes`, `connections`, `outputs`, `layout`.

`description` of a node (optional; a text or `{tr, en}`): what the step does, in one sentence. The Instructions section and the editor show it above the instruction. The engine ignores it. An edit in place, in the editor's field or by "Describe a change" that changes the instruction removes it, unless "Describe a change" also wrote a new one.

`layout` is written by the visual editor: for each node, the position of its box in canvas pixels. Only node ids of the workflow, each with exactly `x` and `y`, whole numbers from −100000 to 100000. The engine ignores it. Without it, the editor places the boxes automatically in flow order; a flow that would be too small to read in one line goes in several rows, one under the other. The editor opens with the whole flow in sight; on a narrow screen it starts at the first step.

Input types: `file` (an upload; `formats` limits the types: `pdf`, `docx`, `pptx` (the text, tables and speaker notes of each slide), `epub`, `md`, `txt`, `csv`, `tsv`, `xlsx`, images `png`, `jpg`, `jpeg`, `tif`, `tiff` (read by OCR), `odt`, `rtf` (read by Pandoc), and audio and video `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv` (speech to text); `multiple: true` takes 1 to 20 files, at most 500 MB together), `text` (`multiline`), `choice` (`options`: texts or `{value, label}`), `provider` (a tool, optionally with model and thinking level), `language` (a language code of the registry; see [The output language](#the-output-language-for-template-authors)), `url` (a web page or a news feed that `document.extract` reads: see below; `multiple: true` takes up to 30 addresses, one per line, and skips empty lines and lines that start with `#`). Inputs are required unless `required: false`.

Web pages: a `document.extract` step whose `file` is a `url` input (or, without `file`, the workflow's only file or address input) reads the page at that address. Only `http` and `https`, no user name or password in the address. The host name is resolved first: every address it resolves to must be public, so addresses of this computer (`127.0.0.1`, `::1`), of the local network (`10.x`, `172.16–31.x`, `192.168.x`, `fc00::/7`), link-local (`169.254.x`, `fe80::`), multicast and reserved ones are refused; the connection goes to the address that was checked. At most 3 redirects, each checked the same way; no proxy; 10 seconds; at most 5 MB. An HTML page becomes readable text (its title, headings, paragraphs and lists; script, style, navigation and forms are left out); plain text is kept; a PDF is read like an uploaded PDF. JavaScript is not run: a page that builds its text in the browser gives little or no text. Code: `mehteran/urlfetch.py`.

News feeds: an RSS (0.9x, 1.0, 2.0) or Atom feed (by its type, or by its start when the server calls it HTML or text) becomes a list of its items, newest first, at most 50: the feed's title, then for each item its title, its publication date in UTC, its link and a summary of at most 600 characters. The step's `max_age_days` (it may be a placeholder such as `{{inputs.days}}`) keeps only the items of the last days; an item without a date is kept. A line before the items says how many were kept and for which period. A feed with a DTD (`<!DOCTYPE>`, `<!ENTITY>`) is refused, wherever it is and in any encoding: no entity is expanded and nothing else is loaded. With several addresses, each text is between `<document name="<address>" index="<n>">` and `</document>` (an `ai.map` with `split: files` takes one address per part); an address that cannot be read is noted in its place, and the step fails only when no address can be read.

Tables: a CSV, TSV or Excel (.xlsx) file is read into Markdown tables, the first row as the header. A CSV may use `,`, `;`, a tab or `|` (detected); UTF-8, or else Windows Turkish (cp1254). Each visible sheet of an .xlsx file is a table under `## <sheet name>`; numbers with a date format become dates (`2024-01-31`). Limits, each with a note in the text where it cut: 1,000 rows and 40 columns per table, 300 characters per cell, 20 sheets, 500,000 characters per file.

Node types:

| Type | Settings (`config`) | Outputs | Default retries / timeout |
|---|---|---|---|
| `document.extract` | `file` (exactly one file placeholder), `max_chars` (per file), `max_age_days` (feeds), `ocr` (`auto`, `always`, `never`), `ocr_languages`, `speech_model`, `speech_language` | `text` (empty when an optional file input was left empty; with several files, each between `<document name="<file>" index="<n>">` and `</document>`) | 0 / 3600 s |
| `ai.cli` | `provider`, `prompt`, `output` (`text` or `json`), `json_schema` (optional, with `json`), `must_match` (optional, with `text`), `connections` and `skills` (optional, lists of ids) | `text` (with `json`: the answer as pretty-printed JSON) | 2 / the `timeout` of the settings file (default 1200 s) |
| `condition` | `value` (the text to test; default: the connected text), `operator` (`ai`, `contains`, `not_contains`, `equals`, `regex`, `is_yes`, `empty`; default `contains`), `question` and `provider` (for `ai`), `match` (not for `ai`, `is_yes` and `empty`), `case_sensitive` (default false), `pass` (the text the branch carries; default: `value`) | `true` or `false`: only the branch taken, carrying `pass` or `value` | 0 / 60 s |
| `ai.map` | `source`, `split` (`headings`, `paragraphs`, `chunks`, `files`), `chunk_chars` (500–200000, default 12000), `max_items` (1–200, default 50), `provider`, `prompt` (may use `{{item.text}}`, `{{item.title}}`, `{{item.index}}`, `{{item.count}}`), `heading` (default true) | `text`: the answers in order, each under `## <part title>` | 2 / the `timeout` of the settings file (default 1200 s), per model call |
| `ai.refine` | `provider` (writes and corrects), `prompt`, `criteria` (optional), `review_provider` (checks; default: `provider`), `max_checks` (2 or 3, default 3) | `text`, `issues` (the problems that the last check still found; not there when it found none) | 2 / the `timeout` of the settings file (default 1200 s), per model call |
| `text.merge` | `template` | `text` | 0 / 60 s |
| `approval` | `show` (the text to approve), `instructions` | `text`, `comment` | none (waits for a person) |
| `ai.agent` | `provider` (Claude Code), `prompt`, `sites` (one host per line), `mode` (`read`, `act`; `act` needs an approval before it), `headless` | `text` (the model's report) | 0 / 1800 s |
| `share.x` | `text` (default: the connected text) | `text`, `url` (X's post window, filled in) | 0 / 60 s |
| `document.export` | `source`, `title`, `lang`, `formats` (`md`, `docx`, `html`, `pdf`, `epub`, `eml`, `json`, `csv`, `xlsx`, `pptx`), `filename`, `converter` (`auto`, `builtin`, `pandoc`) | one file per format; Markdown tables become real tables in Word, HTML and PDF; `xlsx`: one sheet per Markdown table (named after the heading above it), the header row bold and frozen with a filter, numbers written in the language of the text (`1.234,56`, `%12` in Turkish) stored as numbers; `pptx`: a 16:9 deck with a title slide and one slide per heading (also after a `---` line), bullets, real tables, the lines of a quote (`> `) as speaker notes, and a smaller font or a second slide for long text; links (`[text](https://…)`, `<https://…>`) are links in HTML, PDF and the e-mail, and "text (address)" in Word; pictures (below) | 0 / 300 s |
| `code.python` | `code`, `packages` (one per line) | `text` (what the code prints), `file` (what it saves; several files as a .zip), `image` (its first PNG or JPEG) | 0 / 300 s |
| `image.generate` | `source` (`openai`: GPT Image 2.6; `gemini`: Nano Banana 3; `diagram`: the step's model writes an SVG drawing; `local`: Z-Image Turbo with stable-diffusion.cpp on this computer), `prompt` (the description; the connected texts are added after it), `shape` (`square` 1:1, `landscape` 3:2, `portrait` 2:3, `wide` 16:9, `tall` 9:16), `provider` (`diagram` only, then required) | `image` (a file: `image.png`, or `image.svg` for a diagram) | 1 / 600 s |
| `video.generate` | `card` (`card:<id>`: a video model that the user added, see below), `prompt` (the description; the connected texts are added after it), `shape` (`wide` 16:9, `tall` 9:16, `square` 1:1) | `video` (a file: `video.mp4` or `video.webm`) | 0 / 3600 s |
| `video.make` | `script` (the narration; empty: the connected texts), `voice` (`local`: this computer's voice, macOS `say` or eSpeak NG; `elevenlabs`; `none`), `shape` (`wide` 1280×720, `tall` 720×1280, `square` 1080×1080), `lang` (the narration's language code; empty: the workflow's `language` input, else the interface's), `subtitles` (draw them into the video; default yes) | `video` (`video.mp4`), `subtitles` (`video.srt`) | 0 / 1800 s |
| `video.check` | `topics` (1–8, one per line), `lang` (narration language), `premium` (default false) | `text` (validated topics, one per line) | 0 / 600 s |
| `video.preview` | `source` (storyboard JSON), `lang` (narration language), `premium` (use ElevenLabs for the preview, default false) | `audio` (`preview.wav`, first scene’s narration) | 0 / 600 s |

The experimental [Social video series template](../use/video-series.md) uses both steps. With `premium` on, `video.check` also checks the required service keys. `video.preview` needs FFmpeg and uses the local voice unless `premium` is on.

- `image.generate`: one picture per step. OpenAI and Gemini are cloud services: they need the key saved under Setup → Image and video services (or `OPENAI_API_KEY`, `GEMINI_API_KEY` in the startup environment), each picture is billed by the service, and a run that accepts only models on this computer refuses them. `local` draws on this computer with stable-diffusion.cpp and Z-Image Turbo (the Setup tab's "Pictures on this computer": a pinned GitHub build of `sd-cli` and three Apache 2.0 model files from Hugging Face, about 6.7 GB, each checked against its SHA-256 sum; `mehter install-local image`): free, allowed when only local models may run, about a minute per picture on a Mac with Apple silicon; the Linux and Windows builds use the processor and are much slower. A diagram costs one model call; its SVG is cleaned before it is saved: only shapes, text, gradients and styles stay (no script, no event handler, no link or image from outside the drawing). The run page shows the picture under Results (an SVG is served with a sandbox) with a download button.
- Pictures in a document: connect an image step to a `document.export` step, and its picture goes into the document where its connection stands: the connections into an export step are put together in the order they are listed (a text, the picture, a second text). The step's title is the caption; a diagram's description (`<desc>`) is its alt text. Word and HTML put the picture in the text (HTML as a `data:` URL, so the page is one file); PDF puts it in a numbered figure; PowerPoint gives it a slide of its own with the title of its heading; EPUB and a Word file made by Pandoc get it as a `data:` URL (Pandoc runs in its sandbox); Markdown and the e-mail show its caption in italics. An SVG needs Typst in Word and PowerPoint (above). A written `source` places a picture itself with a line `![Caption]({{nodes.<id>.image}})`. Only the files of the connected image steps are read: an image line with any other file or address stays text (`mehteran/pictures.py`).
- The user's own agents (`mehteran/agents.py`): a model input or a step names one by the id of its card, as it names `claude` or `codex`, without a model or a thinking level after it. The card is one file, `<data>/configurations/cards/<id>.json`: `{"name": "…", "kind": "agent", "socket": "acp", "connect": {"command": ["opencode", "acp"]}}`. What the trial found is in `<data>/configurations/card-states.json`. `auto` never takes such an agent, a run that accepts only models on this computer refuses it, and it works only after its trial (see [Your own agents](../use/own-agents.md)).
- The user's own models (`mehteran/cards.py`, `mehteran/comfyui.py`): `source: "card:<id>"` in `image.generate` and `card: "card:<id>"` in `video.generate` name a model that the user added under Setup → Image and video services → Your own models (see [Your own models](../use/own-models.md)). The id is made from the model's name (`[a-z0-9][a-z0-9-]{0,39}`). A model is two files in `<data>/configurations/cards/`: `<id>.json` (`name`, `provides`, `socket`, `connect` with the address and the inputs) and `<id>.workflow.json` (what ComfyUI exported with "Export (API)"). A file with an unknown field or a wrong value gives no model but a message in the list; the other models keep working. The address must be one of this computer. Where a model runs and what it costs is not written in its file: ComfyUI says it for each node, and the trial saves it. A workflow with a node that is not ComfyUI's own stays "not known": a step that names it can use it, a chat and a run that accepts only models on this computer cannot. A model that uses a paid service or unknown nodes must be tried in Setup before a step can use it: the trial is where the user agrees. When a node changed in ComfyUI since the trial, the step is refused before any work and the model counts as not tried again. A scheduled or batch run uses only a model that was tried. The chat takes Mehteran's own image tool first, when it is installed and the computer has the memory, and a free, local, tried model of the user otherwise. A step that names a model that is not there is reported before the run starts (`POST /api/needs` gives `cards`), and the import preview lists it. `video.generate`: a connected image step gives the start picture only when the model's video workflow loads exactly one picture, and then exactly one image step must be connected; an image workflow that loads a picture and a video workflow that loads several use the pictures named in the file; the run page plays `.mp4` and `.webm`. The result, also that of a trial, stays in ComfyUI's output folder, the job with its description in ComfyUI's history, and a start picture in its temporary folder.
- `video.make`: one MP4 from the pictures of the connected image steps and a narration (`mehteran/movie.py`). Each picture is a scene, in the order of its connection; the narration's paragraphs are shared out over the scenes in order (one paragraph for each picture when the counts match; with no picture, each paragraph is a scene on a dark ground). A heading belongs to the paragraph after it, and a rule (`---`) is not read. A picture whose shape is close to the video's fills the frame; another one is shown whole (a drawing on white). The voice reads each scene; `none` gives each scene the time its text takes to read. The subtitles are the scene's sentences in parts of at most 84 characters, timed by their share of the scene's narration; they are drawn into the video (unless `subtitles` is off) and always written as `video.srt` (and `video.vtt` for the run page's player). Typst draws the frames and FFmpeg makes the MP4 (H.264 and AAC, or MPEG-4 when this FFmpeg has no H.264 encoder): Typst is installed on the Setup tab; FFmpeg comes with Speech to text or from the computer. ElevenLabs needs its key under Setup → Image and video services (`ELEVENLABS_API_KEY`) and is refused when only local models may run; it is asked only after the frames are drawn, and a new attempt reuses the scenes it has already spoken. Limits: 40 scenes, 20000 characters of narration, 2500 characters in one scene. The run page plays the video under Results, also when the workflow's `outputs` do not name it (the file is served in parts, HTTP `Range`), with its subtitles as a track the player can show.
- `output: json` (an AI step): the prompt asks for JSON only, with the schema when `json_schema` is given (a JSON Schema object; the check refuses text that is not one). The answer is read as JSON (also from a ```` ```json ```` fence); when it is not JSON or does not match the schema (`type`, `enum`, `const`, `required`, `properties`, `additionalProperties: false`, `items`, `minItems`, `maxItems`, `minLength`, `maxLength`, `minimum`, `maximum`), the model is asked once more with the error. A second wrong answer fails the attempt with the error. A model on this computer (Ollama) gets the schema, or plain JSON without one, as its answer format (Ollama's `format`), so it can write only such JSON; the check above still runs, because Ollama may not support every keyword. The run's reader shows the result pretty-printed. The estimate counts 2 calls per attempt for such a step.
- `must_match` (an AI step with a text answer): a regular expression (Python syntax, any case) that the answer must contain, for example the line `Disagreements: N` that a condition reads. When the answer does not contain it, the model is asked once more with the pattern; a second such answer fails the attempt. A condition therefore never takes a branch because the line is missing or was translated. The check refuses a pattern that does not compile (when it has no placeholder). The estimate counts 2 calls per attempt for such a step.
- `eml`: an e-mail draft that a mail program opens to edit and send (`X-Unsent: 1`): the title as the subject, the text as plain text and as HTML, no sender, no recipient. Mehteran never sends mail.
- `json`, `csv`: when the text is JSON (also in a ```` ```json ```` fence) or has a Markdown table. `json`: the JSON, or the first table as a list of objects. `csv`: the first table, or JSON that is a list of objects or of lists; UTF-8 with a byte order mark for Excel; a cell that starts with `=`, `+`, `-` or `@` (and is not a number) gets a `'` so that a spreadsheet does not run it as a formula. Text with neither fails the step before anything is written. The edited version of a result exports to these formats too.

## The output language (for template authors)

Use an input of type `language` for the language a workflow writes in:

```yaml
inputs:
  - {id: language, type: language, label: {tr: Rapor dili, en: Report language}}
```

- The Run section shows it as the flag list with every language of the registry, and starts at the interface language of whoever runs it. Do not set `default`: with `default: en` a Turkish user gets English documents unless they change it. (`default: <code>` is allowed for a workflow that must start at one language.)
- Its value is the language code (`tr`, `en`, `ar`, `uz`...). Give it to `document.export` as `lang: "{{inputs.language}}"`. When the input's id is `language` and an instruction does not use `{{inputs.language}}`, the line "Write the answer in <English name of the language>." is added to that instruction, so an instruction needs no language sentence of its own. An instruction that names the code itself ("the language with the code "{{inputs.language}}"") gets the line "The language code "sq" means Albanian." at its end, so a small model does not have to know the code.
- From the command line or the API, a run without a value (and without a default) uses the message language (`--lang`, `X-Lang`).
- `options` is not allowed on a `language` input. To offer only some languages, keep a `choice` input with language codes as its options (`options: [tr, en, ar]`, id `language`): it is shown as the flag list with those options, and starts at the interface language when that is one of them.
- The labels and descriptions of a workflow stay `{tr, en}` maps; another interface language shows the English text.

## Instruction-only steps

Describe the input, task and expected output in the instruction. For example: “Extract each decision from the meeting notes into a separate row. Use Decision, Owner and Date columns. If the notes omit the owner or date, write ‘Unspecified’ in that cell.” Use **Test this step** with sample meeting notes to check how missing dates appear.

A step may be only an instruction and a model; the connections say which texts it works on. This is what the editor's simple panel shows (the fields marked `basic` in `GET /api/node-types`: `ai.cli` and `ai.map`: `prompt` (the instruction) and `provider`; `condition`: `question` and `provider`; `document.export`: `formats`; `approval`: `instructions`; `image.generate`: `source`, `prompt`, `shape` and `provider`; `video.make`: `script`, `voice`, `shape` and `lang`; `document.extract` and `text.merge`: none). A new condition node starts with `initial_config` (`{"operator": "ai"}`).

```yaml
schema_version: 1
id: minimal
name: Summary
inputs:
  - {id: doc, type: file}
nodes:
  - {id: read, type: document.extract}                       # no file named: the only file input
  - {id: summary, type: ai.cli, config: {provider: claude, prompt: "Summarise this document in five points."}}
  - {id: urgent, type: condition, config: {operator: ai, provider: claude, question: "Does it ask for something urgent?"}}
  - {id: alert, type: ai.cli, config: {provider: claude, prompt: "Write a short alert for the manager."}}
  - {id: save, type: document.export, config: {formats: [md, docx]}}   # no source: the connected texts
connections:
  - {from: read.text, to: summary}
  - {from: summary.text, to: urgent}
  - {from: urgent.true, to: alert}
  - {from: summary.text, to: save}
  - {from: alert.text, to: save}
```

The rules (a step that names its data, as every built-in template does, works exactly as before):

- `ai.cli`: when the instruction names no data (no `{{nodes.*}}` and no file input), the texts of the connected steps are added after it, in connection order, each under its step's label and between data tags (the same data-not-instructions note as always). When the workflow has an input `language` that the instruction does not use, a last line says "Write the answer in <language>." (`tr` → Turkish, `en` → English; other values as written). A connection from a whole node brings its `text` output; a skipped branch adds nothing.
- `ai.map`: without `source`, the connected texts (joined); without `{{item.text}}` in the instruction, each part (its title and text, as data) and the language line are added after the instruction.
- `text.merge` without `template`, `document.export` without `source`: the connected texts in connection order, each under a `## <label>` heading when there are several; a skipped branch is left out.
- `condition` without `value`: the connected text. `operator: ai` asks the model (`provider`) the `question` with that text as data; the answer's first word decides: yes, y, true, evet, e, doğru → `true`; no, n, false, hayır, h, yanlış, değil → `false` (formatting ignored). Anything else is asked once more; still unclear, the node fails ("did not answer yes or no"). The branch passes on the tested text, not the answer; the answer is kept in the node folder (`answer.md`).
- `approval` without `show`: the connected text.
- `document.extract` without `file`: the workflow's only file input (with none or several, the check asks for it).

The check reports only what is really missing: an AI step without instruction or model, a condition with `operator: ai` without question or model, an extract that cannot know its file.

Conditions in a workflow (a connection from a condition must name its branch):

```yaml
  - id: gate
    type: condition
    config: {value: "{{nodes.assess.text}}", operator: is_yes}   # the AI step answered "yes ..." or "no ..."
  - id: escalate
    type: ai.cli
    config: {provider: claude, prompt: "Escalate: {{nodes.gate.true}}"}
  - id: reply
    type: ai.cli
    config: {provider: claude, prompt: "Reply: {{nodes.gate.false}}"}
  - id: report
    type: text.merge                      # a join: gets the text of the branch taken
    config: {template: "{{nodes.escalate.text}}{{nodes.reply.text}}"}
connections:
  - {from: assess.text, to: gate}
  - {from: gate.true, to: escalate}
  - {from: gate.false, to: reply}
  - {from: escalate.text, to: report}
  - {from: reply.text, to: report}
```

`is_yes` is true when the first word of the text is yes, y, true, evet, e or doğru, and false when it is no, n, false, hayır, h, yanlış or değil (any case, formatting ignored). Any other first word fails the step: an unclear answer takes neither branch. `equals` ignores spaces at both ends. `regex` uses Python's syntax and is checked when `match` has no placeholder. The operator is not called `yes`: YAML reads a bare `yes` as true.

A loop:

```yaml
  - id: chapters
    type: ai.map
    config:
      source: "{{nodes.extract.text}}"
      split: headings          # the highest heading level found; text before the first heading is a part too
      max_items: 150           # more parts: the node fails with a clear message
      provider: "{{inputs.model}}"
      prompt: "Summarise chapter {{item.index}} of {{item.count}}: {{item.title}} {{item.text}}"
```

`split: paragraphs` makes one part per paragraph; `chunks` groups paragraphs into parts of about `chunk_chars` characters (`mehteran.common.documents.segment`); `files` makes one part per file of a several-files extract (the title is the file name). In the prompt, `{{item.text}}` and `{{item.title}}` are put between data tags like node outputs. `{{item.*}}` is allowed only in the prompt of an `ai.map` node.

Placeholders: `{{inputs.<id>}}` and `{{nodes.<id>.<output>}}` (and `{{item.*}}` in a loop's prompt). A file input with several files gives its paths, one per line. Rules:

- A node may use the output of another node only when a connection joins them (`from: <node>.<output>`, `to: <node>`). So the drawing is the real data flow.
- Placeholders are replaced in one pass: text that a placeholder inserts (a document, an answer) is never scanned again.
- In an `ai.cli` prompt, each node output is put between `<data source="...">` and `</data>` tags, and the prompt starts with a note that the content of these tags is data, not instructions. A `</data>` inside the text is broken up, so it cannot end the block.

The check rejects: unknown keys at any level, duplicate ids or keys, connections to missing nodes or outputs, cycles, unknown node types, placeholders that do not resolve or have no connection, and anything that looks like a credential (keys such as `api_key`, `token`, `password`, or values that look like API keys). Every problem is listed at once, with its place in the file.
