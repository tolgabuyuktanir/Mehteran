# Local models and local tools

These are optional programs that work on your computer: Ollama for models, and tools that read, write and convert files. Mehteran installs each one only when you ask.

**In the architecture:** Ollama is reached through an Adapter; the other tools are used by the steps of a run and by the tools of a chat ([the parts](architecture.md#the-parts)). **Code:** `mehteran/ollama.py`, `mehteran/localtools.py` and one module for each tool. **How to use it:** [Local models and tools](../use/local-models.md).

## What you can install

| Tool | What it is for | Version | Folder in `.runtime` |
|---|---|---|---|
| Ollama | Models on this computer | 0.40.16 | `ollama` |
| Tesseract OCR | Reads scanned PDFs and images | 5.5.4 | `tesseract`, `tessdata` |
| Speech to text | Writes down audio and video | whisper.cpp 1.9.3, ffmpeg 9.0.2 | `speech`, `whisper-models` |
| qpdf | Repairs damaged PDFs | 12.4.2 | `qpdf` |
| Typst | Makes PDFs | 0.15.1 | `typst` |
| Pandoc | EPUB, `.odt`, `.rtf`, real equations in Word | 3.14 | `pandoc` |
| Image tool | Draws pictures (stable-diffusion.cpp, Z-Image Turbo) | `master-1280-e368242` | `image`, `image-models` |
| Browser | The browser of agent steps (Playwright MCP) | 0.0.84 | `browser-mcp` |
| Codex ACP | Lets Codex work in a folder | 2.18.0 | `codex-acp` |
| graphify | The map of a project's code | 0.9.137 | `code-map` |
| uv, Node.js | Start many MCP servers | uv 0.14.0, the latest LTS of Node.js | `uv`, `node` |
| Python sandbox | Runs Python code steps (Deno, Pyodide) | 2.9.10, 314.0.8 | `python` |

## How an installation works

- **You start it**, on the Setup tab or on the [command line](#command-line). No administrator rights are needed.
- **What is there is used.** Most tools are also found on PATH. Mehteran's own copy comes first. Ollama is the other way round: see [Which Ollama is used](#which-ollama-is-used).
- **The place** is `<code folder>/.runtime`, the same folder as for the AI tools.
- **The download is checked**: against a SHA-256 or sha512 sum that Mehteran brings, by micromamba for the packages of conda-forge, or, for Node.js, against the sums that nodejs.org publishes.
- **micromamba** is needed for Tesseract, speech to text and qpdf. When it is missing, it comes first, together with Poppler. The confirmation says so.

The installation downloads from the source that is named below for each tool. After that the tools work on this computer and send your files nowhere. The exceptions are the browser, which opens websites, Codex ACP, which belongs to Codex, and the MCP servers that uv and Node.js start.

## Ollama

Ollama runs models on this computer; your text is sent nowhere. The exception is a cloud model (`…:cloud`, `…-cloud`).

A step uses a model as `ollama/<model>`, for example `ollama/gemma3:4b`, and the run form offers the installed models. Mehteran calls the HTTP API on `127.0.0.1`, port 11434, in a worker, with its own system prompt and the same data tags as for any other model. So cancel and timeout work the same.

### Which Ollama is used

1. An Ollama that already runs is used as it is.
2. Else the `ollama` of the system is started: on PATH, the macOS app or the Windows install.
3. Else the one that Mehteran installed.

Mehteran runs `ollama serve` on `127.0.0.1` when a run or a download needs it. When Mehteran ends, it stops this server, but only if it started it. The log is `<data>/jobs/ollama-serve.log`.

Mehteran installs the official archive of the GitHub release and runs no install script. The sums are in `mehteran/ollama.py`. They come from the `sha256sum.txt` of the release, which matches GitHub's own digests. On Linux, unpacking needs Python 3.14 or the program `zstd`.

### Models

Setup → **Local models** shows the installed models with size and date, and a list of recommended ones with size on disk, memory, languages and a note.

- **Download.** One at a time, with progress and cancel. Mehteran warns when the computer has too little memory. It refuses when the disk is too full, unless you force it.
- **Place.** Models stay in Ollama's own folder: `~/.ollama/models`, or `OLLAMA_MODELS`.
- **Vision model** `qwen2.5vl:7b` (6.0 GB). The steps of Mehteran do not send images to a model yet, so it works as a text model for now.
- **Embedding model** `bge-m3:567m` (1.2 GB). It cannot be the model of a step. It serves the search in the documents of a project.

### Models from Hugging Face

Ollama downloads a GGUF model itself. Its name is `hf.co/<user>/<repository>:<tag>`, and a step uses it as `ollama/hf.co/<user>/<repository>:<tag>`. Mehteran finds the name (`mehteran/huggingface.py`):

- **For a link or a name** it lists the GGUF files of the repository with their sizes and an estimate of the memory. It offers one first: Q4_K_M, when there is one and the memory is enough.
- **For search words**, or a repository without GGUF files, it lists the most downloaded GGUF repositories.
- **It cannot download** a model that asks for permission on its page, because no Hugging Face account is used, or one that is split into several files, which Ollama does not support.

What you type goes to huggingface.co only when you press **Find**. A download also asks it for the size first. Anyone can publish a model there, so prefer a publisher you know. `auto:local` takes a model of Ollama's own library first.

### Context and settings

Mehteran sizes the context (`num_ctx`) of each call itself: the prompt and room for the reply.

| Limit | Value |
|---|---|
| At least | 8,192 tokens; 16,384 for a turn with tools, when the model and the memory allow it |
| At most, by the model | Its maximum, from `/api/show` |
| At most, by the memory | 1,024 tokens for each GB, between 4,096 and 131,072 |

When the prompt still fills the whole context, the step fails with "The document is too long for this model" instead of answering from a cut text. Use a loop step or a model with a larger context.

In `<data>/configurations/providers.toml`, `[providers.ollama]` may set `model` (the default model) and `options`: `num_ctx`, `temperature`, `top_p`, `seed`. A `num_ctx` there wins over the calculated one.

## Tools that read files

The step `document.extract` uses these tools by itself. When one is missing, the step fails with a message that says what to install.

### Tesseract OCR

Tesseract reads scanned PDFs and images. Poppler's `pdftoppm` first turns a PDF page into an image (300 dpi).

| Setting of the step | Values |
|---|---|
| `ocr` | `auto` (default: images, and the pages of a PDF with almost no text), `always`, `never` |
| `ocr_languages` | For example `tur+eng`. Empty: Turkish and English, as far as they are installed |

- **Files:** PDF, `png`, `jpg`, `jpeg`, `tif`, `tiff`.
- **Limits:** 500 pages for each file, 180 seconds for each page. Cancel stops the running program.
- **Without Tesseract** a PDF that has text on some pages is still read. A fully scanned one fails.
- **Installation:** Poppler when it is missing, then Tesseract from conda-forge, about 460 MB. This package brings the data of 125 languages, among them `tur`, `eng`, `ara` and `fas`.
- **Your own Tesseract**, for example from Homebrew, is used with its own languages.

When a language is still missing, it comes from `tesseract-ocr/tessdata_fast`, tag 4.1.0, checked against the sums in `mehteran/ocr.py`. Besides the four languages above, Setup offers `deu`, `fra`, `spa`, `ita`, `por`, `nld`, `rus`, `ell`, `aze`, `kmr` (Kurmanji), `urd`, `heb`, `hin`, `chi_sim`, `jpn` and `kor`.

There is no Tesseract model for Ottoman Turkish. Use `ara` or `fas` for the Arabic script.

### Speech to text

ffmpeg turns an audio or video file into a 16 kHz mono WAV, and whisper.cpp writes down the text, on this computer.

| Setting of the step | Values |
|---|---|
| `speech_model` | `auto` (the first installed of `base`, `small`, `large-v3-turbo-q5_0`, `medium`, `tiny`), or one of them |
| `speech_language` | `auto` detects it; or `tr`, `en`, `ar`, `fa`, `ur`, `de`, `fr`, `es`, `it`, `ru`, `az`, `nl`, `pt`, `zh`, `ja` |

- **Files:** `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv`. Cancel stops the running program.
- **Installation:** whisper.cpp from conda-forge (about 13 MB), ffmpeg only when the computer has none (about 80–170 MB), then the model `base`.
- **Systems:** macOS and Linux (x64, arm64) and Windows x64. There is no build for Windows on ARM.
- **Models:** `tiny` (78 MB), `base` (148 MB), `small` (488 MB), `large-v3-turbo-q5_0` (574 MB, the most accurate), `medium` (1.5 GB). All are multilingual.

The models come from `ggerganov/whisper.cpp` on Hugging Face, at the pinned revision `5359861c`. Each is checked against the sum in `mehteran/speech.py`.

### qpdf

qpdf repairs damaged PDFs and removes the encryption of PDFs that open without a password. When a PDF cannot be read, `document.extract` lets qpdf write a repaired copy and reads that. Without qpdf the first error stands. It comes from conda-forge, about 6 MB.

## Tools that write files

### Typst

Typst makes the PDF of `document.export` (`formats: [pdf]`). It also draws the diagrams and figures of a document as PNG pictures for Word and PowerPoint, which cannot show an SVG. Without Typst, a workflow with `pdf` fails before it writes anything.

- **What is converted:** headings, paragraphs with their line breaks, nested lists, quotes, code blocks, tables with their alignment, rules, bold, italic, strike-through, inline code, `http(s)` and `mailto` links, and footnotes (`[^n]` with a line `[^n]: text`).
- **What is not:** LaTeX math stays as text. For equations use Word through Pandoc.
- **Safety:** every piece of text goes into the Typst file as a string. So no character of it can act as Typst markup or code.
- **Page:** A4 with page numbers.
- **Languages:** `lang` sets the language; one that is written from right to left turns the whole document. In other documents a mostly Arabic paragraph is set from right to left.
- **Fonts:** Libertinus Serif, which covers Turkish, and Amiri for the Arabic script. Other scripts, such as Chinese, Japanese or Hebrew, use the fonts of the computer.

Typst comes from its GitHub release (14–22 MB), for macOS, Linux and Windows, each x64 and arm64. Amiri 1.003 (1 MB, SIL Open Font License) comes from `aliftype/amiri`. The sums are in `mehteran/typst.py`.

### Pandoc

Pandoc converts documents. Mehteran's own Word export stays the default.

| `converter` of `document.export` | Who makes the Word file |
|---|---|
| `auto` (default) | Mehteran. Pandoc, when it is installed and the text has LaTeX math (`$...$` or `$$...$$`), which becomes real Word equations. A lone `$5` is not math |
| `builtin` | Mehteran |
| `pandoc` | Pandoc, for every Word file |

- `formats: [epub]` needs Pandoc.
- `document.extract` reads `.odt` and `.rtf` through Pandoc, as Markdown with tables. EPUB and Word files are read without it.
- Pandoc always runs with `--sandbox`: a document cannot make it read other files or fetch anything.

It comes from its GitHub release (27–44 MB, about 190 MB unpacked). Windows on ARM uses the x64 build. The sums are in `mehteran/pandoc.py`.

## Tools for chats, agents and code

| Tool | What to know |
|---|---|
| Image tool | For macOS on Apple silicon, and Linux and Windows on x64, where it uses the processor and is much slower. The models take about 6.7 GB; 12 GB of memory are needed. Nothing is billed |
| Browser | Needs Node.js and Google Chrome. About 18 MB. See [Browser agent](browser-agent.md) |
| Codex ACP | Needs Node.js. About 18 MB. See [AI tools](providers.md) |
| graphify | Needs Python 3.11.5 or newer. About 170 MB, in a Python environment of its own. See [Projects](projects.md) |
| uv, Node.js | Only what is missing is installed. See [Connections](connections.md) |
| Python sandbox | The download is about 52 MB. The code gets no network and no file of yours that you did not give it. See [Python steps](python-steps.md) |

- **graphify** comes from PyPI, at the versions and sums of `mehteran/code_map_lock.txt`. Only finished packages are taken, so no install script runs.
- **uv** comes from its GitHub release, with its sum in `mehteran/programs.py`. **Node.js** comes from nodejs.org. A Node.js older than version 20 counts as missing.
- Only Mehteran and what it starts use these two programs. They keep the packages that they download in their usual caches in your home folder.

## Command line

```bash
./mehter install-local ollama                     install Ollama (pinned version, checked)
./mehter install-local ocr [tur eng ara fas]      install Tesseract OCR and language data
./mehter install-local ocr-languages tur ara jpn  add language data (none named: eng tur ara fas)
./mehter install-local typst                      install Typst and the Amiri font
./mehter install-local pandoc                     install Pandoc
./mehter install-local speech [base]              install whisper.cpp (and ffmpeg when missing) and models
./mehter install-local speech-models small tiny   add speech models
./mehter install-local qpdf                       install qpdf
./mehter install-local image                      install the image tool and its models
./mehter install-local browser                    install the browser of agent steps (Playwright MCP)
./mehter install-local codex-acp                  let Codex work in the folder of a chat (Codex ACP)
./mehter install-local code-map                   the map of a project's code (graphify)
./mehter install-local programs                   uv and Node.js, which start many MCP servers
./mehter install-local python                     the sandbox for Python code steps
./mehter browser-signin [url]                     open Chrome with the profile of agent steps, to sign in
```

## API

`<tool>` is one of `ollama`, `ocr`, `typst`, `pandoc`, `speech`, `qpdf`, `browser`, `image`, `codex-acp`, `code-map`, `programs`, `python`. Sizes are in bytes.

### The AI tools and the first question of Setup

| Route | Answer |
|---|---|
| `GET /api/tools` | `{tools, terminal, all_job, runs, primary}`. Each tool has `id`, `name`, `provider`, `installed`, `signed_in`, `sign_in_info`, `templates`, `required`, `configured`, `billing`, `job`, `quota` and more |
| `POST /api/tools/install-missing` | Installs the PDF reader and the tool of `primary`; without `primary`, the tools that the templates use. `{message}` |
| `PUT /api/setup/primary` `{primary}` | `{primary, message?}`; 400 for a value other than the ones below |

- `required` is true for the PDF reader and the tool of `primary`. Without `primary` it is true for the PDF reader and every tool that a template uses.
- `primary` is `claude`, `codex`, `antigravity`, `ollama` or `""`. The route saves it, puts that tool first in `order` (not `ollama`) and starts to install what is missing, for `ollama` also Ollama. `""` clears the choice.

### Local tools

| Route | Answer |
|---|---|
| `GET /api/local-tools` | `{tools, pull}`: the state of all twelve tools and of the model download |
| `POST /api/local-tools/<tool>/install` | Starts the installation; `{message}` |
| `POST /api/local-tools/ocr-languages/install` `{languages: [..]}` | Adds language data |
| `POST /api/local-tools/speech-models/install` `{models: [..]}` | Adds speech models; 400 for an unknown name |
| `POST /api/local-tools/<tool>/cancel` | Stops that installation, also with `ocr-languages` or `speech-models`; `{cancelled}` |

### What a run needs

| Route | Answer |
|---|---|
| `POST /api/needs` `{template \| run, files: {input: [names]}}` or `{tools: [..]}` | `{tools, cards, connections, skills, allow}`; with `{tools}` only `tools` |
| `POST /api/needs/allow` `{template \| run, allow: [names]}` | You allow this workflow to read from its connections |
| `GET /api/step-tools` | `{connections, skills}` that an AI step can name |
| `POST /api/python-packages` `{packages}` | `{ready}`: whether the sandbox has these packages |

In the answer of `/api/needs`, `tools` has the missing tools, each with its `steps` and its install `job`. `cards`, `connections` and `skills` are those that a step names and that cannot be used or are missing here. `allow` has the connections that you did not allow yet.

### Models

| Route | Answer |
|---|---|
| `GET /api/ollama/models` | `{running, installed, recommended, memory, disk_free}`. Starts Ollama when it is installed |
| `POST /api/ollama/pull` `{name, force?}` | `{started, warnings}`; 409 with `problems` when the disk is too full or a download runs |
| `GET /api/ollama/pull` | `{name, status, completed, total, percent, done, error, cancelled, started}` |
| `POST /api/ollama/pull/cancel` | `{cancelled}` |
| `POST /api/ollama/delete` `{name}` | `{ok}` |
| `POST /api/huggingface/find` `{query}` | `{model}` for a link or a name, `{results, repo}` for search words or a repository without GGUF files. 400 for an empty query, 502 when Hugging Face does not answer |

- `installed`: `[{name, size, modified}]`.
- `recommended`: `[{name, size, ram, languages, notes: {tr, en}, installed}]`. A model may have `kind`: `"vision"` or `"embedding"`.
- `model`: `{repo, gated, files: [{name, file, tag, size, ram}], split}`. `name` is the one for `/api/ollama/pull`.
- `results`: `[{repo, downloads}]`.

### The state of a tool

Most tools have `id`, `name`, `installed`, `source` (`"system"`, `"mehteran"` or `null`), `path`, `version`, `pinned_version`, `size`, `download_size`, `install_dir`, `disk_free` and `job`. A `job` is `null` or `{running, code, log}`. Some tools have fields of their own:

| Tool | Fields |
|---|---|
| `ollama` | `running`, `started_by_mehteran`, `url`, `models_dir`, `memory`; no `download_size` |
| `ocr` | `pdftoppm`, `languages`, `available_languages: [{code, size, installed}]`, `languages_job`; no `download_size`, `install_dir` or `disk_free` |
| `typst` | `arabic_font` |
| `speech` | `ffmpeg` (its path or `null`), `ffmpeg_source`, `ffmpeg_version`, `poppler_first`, `models`, `available_models: [{name, size, installed}]`, `models_job` |
| `qpdf` | `poppler_first`: micromamba and Poppler come first |
| `browser` | `node`, `chrome`: their paths or `null`; `profile` |
| `image` | `model`, `models_ready`, `low_memory` |

## See also

- [Local models with tools](local-models-with-tools.md): a model on this computer in your folder
- [AI tools](providers.md): the adapters of Ollama and of a local server
- [Security design](security.md): what the tools may do
