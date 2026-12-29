# Local models and local tools

They are optional and are installed only when you ask (the Setup tab, or the command line below); so are Typst, Pandoc, speech to text (whisper.cpp with ffmpeg) and qpdf, described after them. Each one that is already on the computer (on PATH) is found and used; Mehteran's own copy in `.runtime` comes first. They go into the same `<code folder>/.runtime` folder as the other tools; no administrator rights are needed.

**Ollama** runs models on this computer; nothing is sent anywhere. Mehteran's adapter `ollama` calls it. A step uses it as `ollama/<model>`, for example `ollama/gemma3:4b`; the run form offers the installed models. Mehteran calls Ollama's HTTP API on `127.0.0.1` (port 11434) with its own system prompt and the same data tags as for any other model, in the same separate process, so cancel and timeout work the same.

- An Ollama that already runs is used as it is. Else the system's `ollama` (PATH, the macOS app, the Windows install), else the one Mehteran installed. Mehteran starts `ollama serve` on 127.0.0.1 when a run or a download needs it and stops it when Mehteran ends, only if Mehteran started it (its log: `<data>/jobs/ollama-serve.log`).
- Install: Ollama 0.40.16, the official archive of the GitHub release (`ollama-darwin.tgz`, `ollama-linux-amd64.tar.zst` / `-arm64`, `ollama-windows-amd64.zip` / `-arm64`), checked against the SHA-256 sums written in `mehteran/ollama.py` (from the release's `sha256sum.txt`, which matches GitHub's own digests). No install script is run. On Linux, unpacking needs Python 3.14 or the `zstd` program.
- Models: the installed ones (name, size, date), a list of recommended ones (size on disk, memory needed, languages, a note; the tags were checked in the Ollama registry), download with progress and cancel (one at a time), delete. Before a download Mehteran warns when the computer has too little memory, and refuses when the disk is too full (unless forced). Models stay in Ollama's own folder (`~/.ollama/models`, or `OLLAMA_MODELS`).
- Models from Hugging Face: Ollama downloads a GGUF model itself, under the name `hf.co/<user>/<repository>:<tag>`; a step then uses it as `ollama/hf.co/<user>/<repository>:<tag>`. Mehteran finds the name (`mehteran/huggingface.py`): for a link or a name it lists the repository's GGUF files with their sizes and an estimate of the memory, and offers one first (Q4_K_M when there is one and the memory is enough); for search words, or for a repository without GGUF files, it lists the most downloaded GGUF repositories. It cannot download a model that asks for permission on its page (no Hugging Face account is used), or one split into several files (Ollama does not support that). What you type goes to huggingface.co, only when you press "Find"; a download also asks it for the size first. Anyone can publish a model there: prefer a publisher you know. `auto:local` takes a model of Ollama's own library first.
- Settings: `<data>/configurations/providers.toml` may set `[providers.ollama]` `model` (the default model) and `options` (`num_ctx`, `temperature`, `top_p`, `seed`). Mehteran sizes the context (`num_ctx`) of each call itself: the prompt plus room for the reply, at least 8192 tokens, at most the model's maximum (from `/api/show`) and what the memory allows (1024 tokens per GB, 4096 to 131072). A `num_ctx` in `options` wins. When the prompt still fills the whole context (`prompt_eval_count` is not below `num_ctx`), the step fails with "the document is too long for this model" instead of answering from a cut text: use a loop step or a model with a larger context.

**Tesseract OCR** reads scanned PDFs and images. A PDF page becomes an image with Poppler's `pdftoppm` (300 dpi), then Tesseract reads it.

- Install: Poppler (and micromamba) through Mehteran's tool installer (`mehteran/common/runtime.py`) when missing; Tesseract 5.5.4 from conda-forge (micromamba checks every package) into `.runtime/tesseract` (about 460 MB: the package brings the language data of 125 languages, among them `tur`, `eng`, `ara`, `fas`); only when a language is still missing, the language data `eng`, `tur`, `ara`, `fas` from `tesseract-ocr/tessdata_fast`, tag 4.1.0, each checked against a SHA-256 sum written in `mehteran/ocr.py`, into `.runtime/tessdata`. An installed Tesseract (for example from Homebrew) is used too, with its own languages. There is no Tesseract model for Ottoman Turkish (`ota` does not exist); use `ara` or `fas` for the Arabic script.
- More languages, offered in the Setup tab and downloaded only when chosen: `deu`, `fra`, `spa`, `ita`, `por`, `nld`, `rus`, `ell`, `aze`, `kmr` (Kurmanji), `urd`, `heb`, `hin`, `chi_sim`, `jpn`, `kor` (tessdata_fast 4.1.0, each checked against its SHA-256 sum; the sums were also checked against the git blob hashes of the tag). The conda-forge Tesseract already brings most of them; only the missing ones are downloaded. Without a choice, `ocr-languages` installs `eng tur ara fas` as before.
- `document.extract` takes `ocr`: `auto` (the default: only the pages of a PDF that have almost no text layer, and images), `always`, `never`; and `ocr_languages` (`tur+eng`; empty: Turkish and English as far as installed). File inputs also take images: `png`, `jpg`, `jpeg`, `tif`, `tiff`. Limits: 500 pages per file, 180 seconds per page; cancel stops the running program. Without Tesseract, a PDF that has a text layer on some pages is read as before; a fully scanned one fails with a message that says what to install.

**Typst** makes the PDF of `document.export` (`formats: [pdf]`). It also draws the diagrams and figures of a document as PNG pictures for Word and PowerPoint, which cannot show an SVG.

- Install: Typst 0.15.1, the official release archive on GitHub (`typst-aarch64-apple-darwin.tar.xz`, `typst-x86_64-apple-darwin.tar.xz`, `typst-x86_64-unknown-linux-musl.tar.xz`, `typst-aarch64-unknown-linux-musl.tar.xz`, `typst-x86_64-pc-windows-msvc.zip`, `typst-aarch64-pc-windows-msvc.zip`; 14–22 MB), into `.runtime/typst`, and the Amiri 1.003 font (SIL Open Font License, 1 MB, from `aliftype/amiri`) into `.runtime/typst/fonts`. Each archive is checked against the SHA-256 sum written in `mehteran/typst.py` (computed from the downloaded files; they match GitHub's own asset digests).
- The Markdown becomes Typst markup: headings, paragraphs (a line break stays a line break, as in the Word and HTML exports), bullet and numbered lists (nested), quotes, code blocks, tables (with their column alignment), rules, bold, italic, strike-through, inline code, `http(s)`/`mailto` links and footnotes (`[^n]` with a `[^n]: text` line). Every piece of text goes into the Typst file as a string literal, so no character of the text can act as Typst markup or code. The page is A4 with page numbers. Fonts: Libertinus Serif (built into Typst; Turkish is covered) and Amiri for the Arabic script; a mostly Arabic paragraph in a left-to-right document is set right to left; `lang` sets the language (an RTL language makes the whole document right to left). Other scripts (Chinese, Japanese, Hebrew...) use the computer's own fonts when it has them. LaTeX math stays as text in the PDF (use Word through Pandoc for equations).
- Without Typst, a workflow with `pdf` fails before it writes anything, with "PDF export needs Typst. Install Typst on the Setup tab."

**Pandoc** (optional) converts documents. Mehteran's own Word exporter stays the default.

- Install: Pandoc 3.14, the official release archive on GitHub (`pandoc-3.14-arm64-macOS.zip`, `-x86_64-macOS.zip`, `-linux-amd64.tar.gz`, `-linux-arm64.tar.gz`, `-windows-x86_64.zip`; 27–44 MB, about 190 MB unpacked; Windows on ARM uses the x64 build), checked against the SHA-256 sums in `mehteran/pandoc.py`, into `.runtime/pandoc`. Pandoc always runs with `--sandbox`: a document cannot make it read other files or fetch anything.
- `document.export`: `formats: [epub]` needs Pandoc. `converter`: `auto` (the default: Mehteran's own Word file; Pandoc's when Pandoc is installed and the text has LaTeX math, `$...$` or `$$...$$`, which becomes real Word equations), `builtin`, `pandoc` (every Word file through Pandoc). A lone `$5` is not math.
- `document.extract` reads `.odt` and `.rtf` through Pandoc (as Markdown; tables become Markdown tables). EPUB and Word input are read as before, without Pandoc.

**Speech to text** (whisper.cpp with ffmpeg) writes down what is said in audio and video files, on this computer.

- Install: the pinned conda-forge packages `whisper.cpp=1.9.3` (about 13 MB download) and, only when the computer has no ffmpeg, `ffmpeg=9.0.2` (about 80–170 MB with its libraries, depending on the system), into `.runtime/speech`; micromamba checks every package. conda-forge builds both for macOS (arm64, x64), Linux (x64, arm64) and Windows x64; there is no build for Windows on ARM. Then the `base` model.
- Models: the multilingual ggml models of the official `ggerganov/whisper.cpp` repository on Hugging Face, at the pinned revision `5359861c`, each checked against the SHA-256 sum in `mehteran/speech.py` (computed from the downloaded files; they match the repository's LFS sums), into `.runtime/whisper-models`: `tiny` (78 MB), `base` (148 MB), `small` (488 MB), `large-v3-turbo-q5_0` (574 MB, the most accurate), `medium` (1.5 GB).
- `document.extract` reads `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv`: ffmpeg makes a 16 kHz mono WAV, whisper.cpp writes the text. Advanced settings: `speech_model` (`auto`: the first installed of base, small, large-v3-turbo-q5_0, medium, tiny; or one of them) and `speech_language` (`auto` detects it; `tr`, `en`, `ar`, `fa`, `ur`, `de`, `fr`, `es`, `it`, `ru`, `az`, `nl`, `pt`, `zh`, `ja`). Cancel stops the running program. Without the tools or a model the step fails with a message that says what to install.

**qpdf** repairs damaged PDFs and removes the encryption of PDFs that open without a password. When `document.extract` cannot read a PDF (pdftotext fails), it lets qpdf write a repaired copy and reads that; without qpdf the first error stands. Install: the pinned conda-forge package `qpdf=12.4.2` (about 6 MB download) into `.runtime/qpdf`.

**graphify** makes the map of a project's code ("Map of your code", see [Projects](projects.md)). It gets a Python environment of its own in `.runtime/code-map` (about 170 MB), from PyPI, at the versions and SHA-256 sums of `mehteran/code_map_lock.txt`; only finished packages are taken, so no install script runs. It needs Python 3.11.5 or newer.

**uv and Node.js** start most MCP servers (`uvx`, `npx`; see [Connections](connections.md)). Only what is missing is installed: uv 0.14.0 from its GitHub release, checked against the SHA-256 sum in `mehteran/programs.py`, into `.runtime/uv`; the latest LTS release of Node.js from nodejs.org, checked against its published sums, into `.runtime/node`. A Node.js older than version 20 counts as missing. Only Mehteran and what it starts use them. The two keep the packages that they download in their usual caches in your home folder.

The conda-forge installs (speech to text, qpdf) need micromamba; when it is missing, Mehteran's tool installer brings it with Poppler first (the confirmation says so).

**Recommended Ollama models** also list a vision model (`qwen2.5vl:7b`, 6.0 GB) and an embedding model (`bge-m3:567m`, 1.2 GB), labelled as such. Mehteran's steps do not send images to a model yet, and an embedding model cannot be a step's model. The embedding model is used for the search in the documents of a project; the vision model is listed for later use.

```bash
./mehter install-local ollama                     install Ollama (pinned version, checked)
./mehter install-local ocr [tur eng ara fas]      install Tesseract OCR and language data
./mehter install-local ocr-languages tur ara jpn  add language data
./mehter install-local typst                      install Typst and the Amiri font
./mehter install-local pandoc                     install Pandoc
./mehter install-local speech [base]              install whisper.cpp (and ffmpeg when missing) and models
./mehter install-local speech-models small tiny   add speech models
./mehter install-local qpdf                       install qpdf
./mehter install-local browser                    install the browser of agent steps (Playwright MCP)
./mehter install-local codex-acp                  let Codex work in the folder of a chat (Codex ACP)
./mehter install-local code-map                   the map of a project's code (graphify)
./mehter install-local programs                   uv and Node.js, which start many MCP servers
./mehter install-local python                     the sandbox for Python code steps
./mehter browser-signin [url]                     open Chrome with the profile of agent steps, to sign in
```

The API of the Setup tab:

| Route | Answer |
|---|---|
| `GET /api/tools` | `{tools: [{id, name, provider, installed, signed_in, sign_in_info, templates, required, configured, billing, job, quota, …}], terminal, all_job, runs, primary}`; `required` is the tool of `primary` and the PDF reader, or (no `primary`) every tool that a template uses and the PDF reader |
| `POST /api/tools/install-missing` | installs the PDF reader and the tool of `primary` (no `primary`: the tools that the templates use); `{message}` |
| `PUT /api/setup/primary` `{primary}` | `claude`, `codex`, `antigravity`, `ollama` or `""`: saves it, puts that tool first in `order` (not `ollama`), starts the install of what is missing (for `ollama` also the Ollama install job); `""` clears the choice. `{primary, message?}`; 400 for another value |
| `GET /api/local-tools` | `{tools: [ollama, ocr, typst, pandoc, speech, qpdf], pull}` (below) |
| `POST /api/needs` `{template \| run, files: {input: [names]}}` or `{tools: [..]}` | `{tools, connections, skills, allow}`: the missing tools of a run, each with its `steps` and install `job`; the connections and skills that its AI steps name and that are missing; the connections that the user did not allow yet |
| `POST /api/needs/allow` `{template \| run, allow: [names]}` | the user allows this workflow to read from its connections |
| `GET /api/step-tools` | `{connections, skills}` that an AI step can name |
| `POST /api/python-packages` `{packages}` | `{ready}`: whether the sandbox has these packages |
| `POST /api/local-tools/(ollama\|ocr\|typst\|pandoc\|speech\|qpdf\|browser\|image\|codex-acp\|code-map\|programs\|python)/install` | starts the install job; `{message}` |
| `POST /api/local-tools/ocr-languages/install` `{languages: [..]}` | adds language data |
| `POST /api/local-tools/speech-models/install` `{models: [..]}` | adds speech models; 400 for an unknown name |
| `POST /api/local-tools/(ollama\|ocr\|ocr-languages\|typst\|pandoc\|speech\|speech-models\|qpdf\|browser\|image\|codex-acp\|code-map\|programs\|python)/cancel` | stops that job; `{cancelled}` |
| `GET /api/ollama/models` | `{running, installed: [{name, size, modified}], recommended: [{name, size, ram, languages, notes: {tr, en}, installed}], memory, disk_free}` (starts Ollama when it is installed) |
| `POST /api/ollama/pull` `{name, force?}` | `{started, warnings}`; 409 with `problems` when the disk is too full or a download runs |
| `GET /api/ollama/pull` | `{name, status, completed, total, percent, done, error, cancelled, started}` |
| `POST /api/ollama/pull/cancel` | `{cancelled}` |
| `POST /api/ollama/delete` `{name}` | `{ok}` |
| `POST /api/huggingface/find` `{query}` | a link or a name: `{model: {repo, gated, files: [{name, file, tag, size, ram}], split}}` (`name`: for `/api/ollama/pull`); search words, or a repository without GGUF files: `{results: [{repo, downloads}], repo}`; 400 for an empty query, 502 when Hugging Face does not answer |

`ollama`: `{id, name, installed, source ("system" | "mehteran" | null), path, version, running, started_by_mehteran, url, pinned_version, size, install_dir, models_dir, disk_free, memory, job}`. `ocr`: `{id, name, installed, source, path, version, pinned_version, pdftoppm, size, languages, available_languages: [{code, size, installed}], job, languages_job}`. `typst`, `pandoc`, `speech`, `qpdf`: `{id, name, installed, source, path, version, pinned_version, size, download_size, install_dir, disk_free, job}`; `typst` adds `arabic_font`; `speech` adds `ffmpeg` (its path or null), `ffmpeg_source`, `ffmpeg_version`, `poppler_first`, `models`, `available_models: [{name, size, installed}]`, `models_job`; `qpdf` adds `poppler_first` (true: micromamba and Poppler come first). A recommended model may have `kind`: `"vision"` or `"embedding"`. A `job` is `null` or `{running, code, log}`, as in `/api/tools`. Sizes are in bytes.
