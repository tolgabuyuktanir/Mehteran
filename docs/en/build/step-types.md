# Step types

Each step of a workflow does one thing and gives its result to the next one. Some steps ask a model, some work only on this computer, and one waits for you. This page lists them by their work, with the name in the editor and the type in [the workflow file](workflow-file.md).

Every kind of step has a player of the band, which you see on the step: [The band](../reference/the-band.md).

## Read and save

No model is called in these steps.

| Step | Type | What it does | Main settings |
|---|---|---|---|
| **Extract document text** | `document.extract` | Reads a file or a web page into text. Scans go through OCR, audio and video through speech to text. | `file`, `ocr`, `max_chars` |
| **Merge texts** | `text.merge` | Joins texts, for example the branch that was taken. | `template` |
| **Export document** | `document.export` | Saves the text as files. Markdown tables become real tables. | `formats` |
| **Share on X** | `share.x` | Gives a link that opens the post window of X with the text filled in. You press "Post" yourself. | `text` |

## Ask a model

| Step | Type | What it does | Main settings |
|---|---|---|---|
| **AI step** | `ai.cli` | Asks a model. The connected texts are added as data. | `provider`, `prompt`, `output` (`text` or `json`), `json_schema` |
| **AI for each part (loop)** | `ai.map` | Splits a text into parts (headings, paragraphs, chunks, files) and asks the model once for each part, in parallel. | `split`, `max_items`, `prompt` |
| **Check and correct** | `ai.refine` | One model writes, a second one checks, the first one corrects. | `prompt`, `criteria`, `review_provider`, `max_checks` |
| **Browser agent** | `ai.agent` | A model opens the sites that you list and reads them. After an approval it can fill in forms. See [Browser agent steps](../reference/browser-agent.md). | `prompt`, `sites`, `mode` (`read`, `act`) |

**Check and correct** stops when a check finds no problem, or after 3 checks. The problems that are left are its output `issues`.

## Decide

| Step | Type | What it does | Main settings |
|---|---|---|---|
| **Condition** | `condition` | Takes the `true` or the `false` branch. It tests the text, or asks a model a yes/no question. | `operator` (`ai`, `contains`, `not_contains`, `equals`, `regex`, `is_yes`, `empty`), `question` |
| **Human approval** | `approval` | Stops the branch until you approve or reject. No program needs to stay open meanwhile. | `instructions` |

## Calculate and check

No model is called in these steps.

| Step | Type | What it does | Main settings |
|---|---|---|---|
| **Run Python code** | `code.python` | Runs Python code in a sandbox: totals, tables, charts, files. See [Python code steps](../reference/python-steps.md). | `code`, `packages` |
| **Validate expense tables** | `expense.validate` | Checks the number of columns, the currency codes and the form of the amounts. | `source` |

## Make pictures and video

| Step | Type | What it does | Main settings |
|---|---|---|---|
| **Create an image** | `image.generate` | Makes one picture from a description. | `prompt`, `source`, `shape` |
| **Generate a video** | `video.generate` | Makes a short video from a description with [your own video model](../use/own-models.md). | `card` (`card:<id>`), `prompt`, `shape` |
| **Create a video** | `video.make` | Makes an MP4 with a narration and subtitles from the pictures of the connected image steps. | `script`, `voice` (`local`, `elevenlabs`, `none`), `shape` |

- **The source of a picture** is `openai`, `gemini`, `diagram` (a model draws it), `local` (on this computer), or `card:<id>` for [your own model](../use/own-models.md). OpenAI and Gemini bill each picture to your API key.
- **Generate a video** takes a picture from one connected image step when the model's own workflow loads exactly one picture.

### The steps of the video series

The experimental [Social video series](../use/video-series.md) template uses three steps of its own. Without `premium` they use the voice of this computer. With `premium` they use cloud pictures and a cloud voice.

| Step | Type | What it does | Main settings |
|---|---|---|---|
| **Check video tools** | `video.check` | Checks the topics and the video tools before any model call. With `premium`, it checks the service keys too. | `topics`, `lang`, `premium` |
| **Voice preview** | `video.preview` | Makes a WAV file of the first scene's narration, to listen to. It needs FFmpeg. | `source`, `lang`, `premium` |
| **Render video series** | `video.series` | Makes an MP4 with a narration and subtitles for each topic. | `source`, `topics`, `platform`, `mode` |

## The files that go in and come out

| | Formats |
|---|---|
| Documents in | `pdf`, `docx`, `pptx`, `epub`, `md`, `txt`, `odt`, `rtf` |
| Tables in | `csv`, `tsv`, `xlsx` |
| Images in | `png`, `jpg`, `tif` |
| Audio and video in | `mp3`, `wav`, `m4a`, `mp4`, `mov` and more |
| Out (**Export document**) | `md`, `docx`, `html`, `pdf`, `epub`, `eml`, `json`, `csv`, `xlsx`, `pptx` |

An `eml` file is an e-mail draft that your mail program opens. Mehteran never sends mail.

Every setting of every step is in [the workflow file reference](../reference/workflow-file.md).
