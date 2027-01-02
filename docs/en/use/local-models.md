# Local models and tools

A local model runs on your own computer. Your text does not leave the computer, the model needs no account and has no usage limit, and after the download it works offline. Local models stand beside Claude Code, Codex and the others: you choose them in the chat and in a workflow step in the same way.

They are good for summaries, classification and drafts. For long or delicate texts they are weaker than the models of Claude and Codex.

## Install a local model

1. Open **Setup** → **Local models** and install **Ollama**.
2. Open **Download from Ollama**. Each recommended model shows its size, the memory that it needs and its languages.
3. Download a model. Mehteran warns you when your computer has too little memory for it.
4. Choose the model in the chat, or as the model of a workflow step. Its name is `ollama/<model>`.

The Ollama card has three tabs:

| Tab | What it has |
|---|---|
| **Installed models** | The models on this computer |
| **Download from Ollama** | The recommended models. Models that are too big for this computer, or not for chatting, are folded under **Other models**. |
| **Download from Hugging Face** | Other models, by link, name or search words. What you type is sent to huggingface.co. |

A model with the mark **tools** can also work in a folder: it reads and changes files, but runs no commands.

### Use a server that you already have

Mehteran can also use an OpenAI-compatible server on this computer, such as LM Studio, llama.cpp (`llama-server`) or vLLM. Enter its address under **Local server (OpenAI-compatible)**. Only `127.0.0.1` and `localhost` are accepted. A step uses the name `openai-local/<model>`.

### When a document is too long

Mehteran fits the context of each Ollama call to the text. When a document is still too long for the model, the step fails with a clear message. It does not answer from a cut text. Use a loop step (`ai.map`) or a model with a larger context.

## Work only on this computer

Turn on **Only models on this computer** in a chat, or in the options of a run. Mehteran then refuses every other model, also as a replacement at a usage limit, and the chat uses no connections.

Two things look local but are not, and are refused too:

- a cloud model of Ollama;
- a local server that sends the text on to an internet service. Mark it with **This server sends the text on to an internet service**.

## Local tools

Small tools on your computer give Mehteran more abilities. They are optional, except the PDF reader, which stands first with the mark **Required** until it is installed. Install them under **Setup** → **Local tools**: tools that are not installed come first.

| In the list | Tool | What it adds |
|---|---|---|
| **Read scanned PDFs and images** | Tesseract OCR | Reads the text of scans. **Details** lists its languages; **Add languages** has the others. |
| **Save as PDF** | Typst | Makes the PDF export, with a font for Arabic script. |
| **Save EPUB, read .odt and .rtf** | Pandoc | Also makes Word files with real equations. |
| **Speech to text** | whisper.cpp, ffmpeg | Turns audio and video files into text on this computer. |
| **Repair damaged PDFs** | qpdf | Repairs a PDF before it is read. |
| **Browser for agent steps** | Playwright MCP | Lets a workflow step read sites with Google Chrome. |
| **Pictures on this computer** | stable-diffusion.cpp | Draws pictures for the chat and for workflows. Needs 12 GB of memory. |
| **Codex in your folders** | Codex ACP | Lets Codex CLI work in the folder of a chat. |
| **Map of your code** | graphify | Every model can ask who calls a function and what a change touches. |
| **Start more MCP servers** | uv, Node.js | Start servers with `uvx` and `npx`. Mehteran offers them when a connection needs them. |
| **Run Python code** | Pyodide, Deno | Calculates, works on tables and draws charts in a sandbox. |

- **Only when you ask.** Mehteran shows the version, the source and the size first, and installs after you agree.
- **Checked.** Mehteran installs a fixed version and checks the download. Only Node.js comes in its latest long-term version.
- **No second copy.** A tool that is already on the computer is found and used.

## On the command line

```bash
./mehter install-local ollama
./mehter install-local ocr tur eng
./mehter install-local typst
./mehter install-local pandoc
./mehter install-local speech base
./mehter install-local qpdf
./mehter install-local browser
./mehter install-local image
./mehter install-local codex-acp
./mehter install-local code-map
./mehter install-local programs
./mehter install-local python
```

## See also

- [Local models and local tools](../reference/local-tools.md): versions, sizes and limits
- [Local models with tools](../reference/local-models-with-tools.md)
- [Your own models (ComfyUI)](own-models.md)
