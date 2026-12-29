# Local models and tools

These are optional. Mehteran installs each one only when you ask, under Setup → **Local tools** or on the command line. Each is a pinned version, checked against a SHA-256 sum. A copy that is already on the computer is found and used.

Under **Local tools**, the small tools stand in a list, each titled by what it is for: the PDF reader first (**Required** while it is missing), then Tesseract OCR, Typst, Pandoc, speech to text, qpdf and the browser for agent steps. Under **Details**, the OCR tool lists its installed languages in one line; **Add languages** opens the list of the others. Tools that are not installed come first, then the installed ones. Under **Local models**, the Ollama card has three tabs: **Installed models (N)**, **Download from Ollama** (the recommended models with the size, memory and languages of each; models that are too big for this computer, or not for chatting, are folded under **Other models (N)…**) and **Download from Hugging Face**.

| Tool | What it adds |
|---|---|
| Ollama | Models that run on this computer. Install it, then download recommended models with their size and memory needs. A step uses `ollama/<model>`. |
| Local server | Any OpenAI-compatible server on this computer: LM Studio, llama.cpp's `llama-server`, vLLM. Only `127.0.0.1` / `localhost` addresses are accepted. A step uses `openai-local/<model>`. |
| Tesseract OCR | Reads scanned PDFs and images. |
| Typst | Makes the PDF export (with an Arabic-script font). |
| Pandoc | EPUB export, Word files with real equations, and reading `.odt` / `.rtf`. |
| Speech to text | whisper.cpp with ffmpeg: turns audio and video files into text, on this computer. |
| qpdf | Repairs damaged PDFs before they are read. |
| graphify | Makes a map of a project's code: every model can ask who calls a function and what a change touches. |
| uv, Node.js | Start many MCP servers (`uvx`, `npx`). Mehteran offers them when a connection needs them. |

```bash
./mehter install-local ollama
./mehter install-local ocr tur eng
./mehter install-local typst
./mehter install-local pandoc
./mehter install-local speech base
./mehter install-local qpdf
./mehter install-local code-map
./mehter install-local programs
./mehter install-local python
```

> Mehteran sizes the context of each Ollama call to the prompt. When a document is still too long for the model, the step fails with a clear message instead of answering from a cut text. Use a loop step (`ai.map`) or a model with a larger context.
