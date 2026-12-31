# Step types

| Type | What it does | Main settings |
|---|---|---|
| `document.extract` | Reads a file or a web page into text. Scans go through OCR, audio and video through speech to text. | `file`, `ocr`, `max_chars` |
| `ai.cli` | Asks a model. The connected texts are added as data. | `provider`, `prompt`, `output` (`text` or `json`), `json_schema` |
| `ai.map` | A loop: splits a text into parts (headings, paragraphs, chunks, files) and asks the model once per part, in parallel. | `split`, `max_items`, `prompt` |
| `ai.refine` | Check and correct: one model writes, a second one checks, the first one corrects. It stops when a check finds no problem, or after 3 checks; the problems that are left are the output `issues`. | `prompt`, `criteria`, `review_provider`, `max_checks` |
| `condition` | Takes the `true` or the `false` branch. It can ask a model a yes/no question or test the text. | `operator` (`ai`, `contains`, `equals`, `regex`, `is_yes`, `empty`…), `question` |
| `text.merge` | Joins texts, for example the branch that was taken. | `template` |
| `approval` | Stops the branch until a person approves or rejects. No program needs to stay open meanwhile. | `instructions` |
| `document.export` | Saves the text as files. Markdown tables become real tables. | `formats`: `md`, `docx`, `html`, `pdf`, `epub`, `eml`, `json`, `csv`, `xlsx`, `pptx` |
| `code.python` | Runs Python code in a sandbox: totals, tables, charts, files. See [Python code steps](../reference/python-steps.md). | `code`, `packages` |
| `ai.agent` | Browser agent: a model opens the sites that you list and reads them. After an approval it can fill in forms. See [Browser agent steps](../reference/browser-agent.md). | `prompt`, `sites`, `mode` (`read`, `act`) |
| `share.x` | Gives a link that opens the post window of X with the text filled in. You press "Post" yourself. | `text` |
| `image.generate` | Makes one picture from a description. | `prompt`, `source` (`openai`, `gemini`, `diagram`, `local`, or `card:<id>` for [your own model](../use/own-models.md)), `shape` |
| `video.generate` | Makes a short video from a description with [your own video model](../use/own-models.md). When the model's workflow loads exactly one picture, one connected image step gives it. | `card` (`card:<id>`), `prompt`, `shape` |
| `video.make` | Makes an MP4 with a narration and subtitles from the pictures of the connected image steps. | `script`, `voice` (`local`, `elevenlabs`, `none`), `shape` |
| `video.check` | Validates the topics and checks the video tools before any model call. | `topics`, `lang`, `premium` |
| `video.preview` | Renders the first scene’s narration as a WAV file for review. | `source`, `lang`, `premium` |

The experimental [Social video series template](../use/video-series.md) uses both steps. With `premium` on, `video.check` also checks the required service keys. `video.preview` needs FFmpeg and uses the local voice unless `premium` is on.

[The workflow file reference](../reference/workflow-file.md) has every setting of these steps.

Input files can be `pdf`, `docx`, `pptx`, `epub`, `md`, `txt`, `csv`, `tsv`, `xlsx`, `odt`, `rtf`, images (`png`, `jpg`, `tif`) and audio or video (`mp3`, `wav`, `m4a`, `mp4`, `mov` and more). An `eml` export is an e-mail draft that your mail program opens; Mehteran never sends mail.
