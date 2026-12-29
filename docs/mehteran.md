# Mehteran: user guide

[Türkçe](mehteran.tr.md) · [Back to the README](../README.md)

Mehteran runs AI workflows on this computer. A workflow is a YAML file: a graph of nodes (read a document, ask a model, merge texts, ask a person, save a report). The models are called through the providers' own command-line tools (Claude Code, Codex, Antigravity CLI, Gemini CLI) or local models. Mehteran keeps no keys and no accounts of its own. Using a subscription this way is subject to the provider's terms: see "Subscriptions and the providers' terms".

The book translation app is no longer part of Mehteran: see "The book translation".

## Start

| | macOS / Linux | Windows |
|---|---|---|
| Web interface (double-click) | `Open Mehteran.command` | `Open Mehteran.bat` |
| Web interface | `./mehter ui` | `mehter ui` |
| Command line | `./mehter <command>` | `mehter <command>` |
| With npm (Node.js 18+): installs into `~/Mehteran` (or `MEHTERAN_DIR`) on the first run | `npx mehteran [<command>]` | `npx mehteran [<command>]` |

The interface opens at `http://127.0.0.1:8766/`. When the code changes while the interface runs (an update), the page says so in a banner: close the terminal window of the server and start it again. Starting `mehter ui` a second time on a busy port says the same when the running one is out of date. It runs while the terminal window stays open. `Open Mehteran.bat` started from inside the zip file (Explorer copies only that file to a temporary folder, so `scripts\mehter.cmd` is missing) prints, in English and Turkish, that the zip file must be unpacked first ("Extract All..."), waits for a key and stops. The launcher (`scripts/mehter.sh`, `scripts/mehter.cmd`) uses Python 3.11 or later and installs a private Python (uv) when the computer has none. Before `ui` it runs `mehter update` (`python -m mehteran update`, see "Updates").

### Updates

`mehter update` (`mehteran/update.py`) brings a git copy of the code folder up to date: `git fetch`, then a fast-forward merge of the branch's upstream. It never asks for a user name or password. Without network or a sign-in, or when the code was changed on this computer (no fast-forward possible), it skips the update with a message; Mehteran then starts as it is. The exit code is always 0. A copy without git (a zip file, the npm package) is not updated.

The language button (a flag and the language's name) is at the top right: 18 interface languages, see "Languages". On the command line, use `--lang <code>` (`tr`, `en`, `de`, `ar`...) before the command.

## Web interface

The interface has four tabs: Workflows, Runs, Chat, Setup (for Chat see "Chat, the memory and scheduled messages"). Addresses of earlier versions (`#templates`, `#workflow/...`, `#runs/new/...`) still open the matching screen. The first screen is Setup while the tools are not ready, otherwise the tab used last; the Mehteran name at the top left goes there too.

- **Workflows**: the library and the visual editor. The library has two views. "My workflows" (the first view once you have your own workflows, favorites or runs) shows your own workflows, drafts, favorites and the workflows run last. "Templates" shows a "Start here" group (about 20 general templates) and then one group per category. An experimental template (`tier: experimental`) has an "Experimental" badge on its card and a notice on its page. Each card says what a run gives, for example "Result: Risky clauses report · Word, HTML, Markdown" (from the workflow's `outputs`, or, without them, the formats of its export steps), and what it starts from ("1 document" or "text input"); the model calls are in the estimate of the Run section. There is a search that ignores case and accents (also Turkish ones: "sozlesme" finds "Sözleşme") and a filter per category. Each card has a star (favorite), "⋯" ("Open in the visual editor", where a built-in template opens as your own unsaved copy, and "See the instructions") and "Open". "Open", or the card itself, opens the workflow's page (`#workflows/<source>/<id>/<run|steps|runs>`; an `about` address of earlier versions opens `steps`): "← Workflows", the workflow's icon and name, and three sections. **Run** is the run form in place (see below). **Runs** lists this workflow's runs. **Instructions** lists the steps in plain words, numbered; an AI step of a built-in template says in one sentence what it does, and "Instruction to the model" under it opens the instruction (these are in English; the answer comes in the language you choose). A step without such a sentence shows its instruction (three lines, then "more"). On your own workflow, "Edit the instruction" changes it in place and saves it; the sentence goes then, because it may be wrong for the new instruction. Below the steps is **"Describe a change"**: write in your own words what should change and select "Prepare the change". A model (the automatic choice of your installed tools; the box names it) writes the workflow again from its current file and your sentence, with the transcript shown as in "Describe it". The changed steps show first, the new ones marked "New" and the changed ones "Changed", with the removed steps named; nothing is saved yet. "Save the change" saves your own workflow in place; on a built-in template the button is "Save as my copy": the result becomes your own workflow under the first free `<id>-copy` name, with `based_on` set, and the built-in template never changes. "Discard" keeps the workflow as it was. A change keeps what you did not ask to change: every step keeps its model (also a second model that checks the first one), the existing instructions keep their language and wording, and the canvas keeps its layout. A result that does not pass the check is not offered. Below the box: "Open in the visual editor", and, folded, the drawing and the YAML (your workflows have a YAML editor there). Beside the sections are the favorite star and "⋯": "Open in the visual editor" (a built-in template opens as your own unsaved copy), "Duplicate" (a copy of your own under the first free `<id>-copy` name; it records the template and version it came from in `based_on`, and a later update of the built-in template never changes it), "Download YAML", "Share" and "Delete" (your workflows only). "New workflow" (an empty one) and "Import" (a workflow file) are at the bottom of the box "What would you like to do?".
- **Runs**: select a record in the searchable history to open its details. The Runs link returns to the list. Each record shows its flow live (the editor's canvas, read-only, each box coloured by its status), a progress line per node, the results (read them formatted, compare them with another run, edit and export them: see "A run's results" below), and the panel of the selected node: its outputs (read them in the reader or download them), the prompt sent to the model, approve or reject, retry. Everything that runs has a stop button (■) in the list. "Resume" continues a failed, cancelled or interrupted run; "Cancel" stops it; "Run again" opens the Run section of the same workflow.
- **Setup**: its first page is an overview. At the top stands the search for something to add (`addons.js` `drawSetupFind`): words or a group open the list "Add" with the results, and an address or an install command opens its window at once. Under it the other nine parts stand in three groups: "Models" (AI accounts, Local models, Order and permissions), "Abilities" (Connections, Skills, Plugins) and "This computer" (Local tools, Background running, Image and video services). A part opens alone, with a link back to the overview. Each part has its address (`#setup/accounts`, `#setup/models`, `#setup/add`, `#setup/connections`, `#setup/skills`, `#setup/plugins`, `#setup/tools`, `#setup/workflows`, `#setup/background`, `#setup/keys`), and the overview (`#setup`) shows the state of each part under its name, for example "4 ready" or "5 of 8 installed". Until the setup is complete, the overview starts with the question "Which AI account do you have?" and a getting-started box (see "Setup's first question" below). The part **"AI accounts"** shows one row per AI tool (`mehteran.common.tools`, `mehteran.common.runtime`): installed and signed-in status, "Install missing tools" (the PDF reader and the tool of the chosen account; with no account chosen, the tools that the templates use), an install button per tool, the sign-in methods (account, or an API key for Codex and Gemini), "Test" and the last usage limit. Each card names the templates that use the tool. The tools go into `<code folder>/.runtime`. Only "Signed in" and "Installed" are success badges (`badge good`). The account is plain text under them (for example "Claude subscription"; Codex's line is "ChatGPT account" or "API key" in the interface language, not the tool's own English output). Only "API key (billed)" stays a badge, as a caution (see "AI tools of the workflows" below). The path of the configuration file is folded under "Configuration details", at the end of "Order and permissions". Each card is marked "Required" (the tool of the chosen account and the PDF reader; with no account chosen, the tools that a template uses and the PDF reader) or "Optional". A tool that is ready shows only its name, one status line, its remaining usage and "Test"; the rest is under "Details". The other parts:
  - **"Order and permissions"**: the AI tools of the workflows (`app.js` `drawProviders`), in four tabs. (1) "Model order": the models that `auto` tries, in order, with ↑ ↓ ✕ and "Add to the order"; below it one line with the current automatic choice ("Automatic: <tool> · Sent to: <vendor>"), and, folded, "Fast, strong and local-only choices" (the current choice of `auto:fast`, `auto:strong` and `auto:local`, with what they mean). (2) "Settings per tool": a table with one row per tool: "Provider", "Status", "At once" (calls at the same time) and "API key" ("Allow an API key (billed)"). (3) "Scheduled and batch runs": "Allow subscriptions and free accounts for scheduled and batch runs" (see "Subscriptions and the providers' terms"). (4) "Local server (OpenAI-compatible)". The panel shows no remaining usage: that is on the tool cards and in the header chip.
  - **"Local models"**: the Ollama card: status, install after a confirmation that names the version, the source and the folder, the install log with Cancel, and its models in three tabs. The chosen tab stays chosen.
    - "Installed models (N)", each with "Chat" (a new conversation with this model; not for an embedding model) and Delete. "tools" marks a model that can work in a folder and use connections.
    - "Download from Ollama" (chosen while no model is installed): the recommended models that this computer runs well, with size, memory and languages; the models that are too big for it, or not for chatting (embedding models), folded under "Other models (N)"; a link to Ollama's whole library; another model by name.
    - "Download from Hugging Face": a link, a name or search words (see "Models from Hugging Face").
    - One download runs at a time, with Cancel; its progress is shown above the tabs and in the row you clicked. When it ends, "Chat" starts a conversation with the new model.
  - **"Add"**: one list of connections, plugins, skills and local tools, with a search and pages (see "Adding" under "Chat, the memory and scheduled messages").
  - **"Connections"**: services and MCP servers for the chat (see "Connections" under "Chat, the memory and scheduled messages").
  - **"Skills"**: instructions for a kind of work, for every model (see "Skills" under "Chat, the memory and scheduled messages").
  - **"Plugins"**: skills and connections that belong together, for every model (see "Plugins" under "Chat, the memory and scheduled messages").
  - **"Local tools"**: the small tools in a list, in two groups: first those not installed, then the installed ones. Each row is titled by what the tool is for (for example "Read scanned PDFs and images"), with the tool's name and version under it, and "Installed" or an install button; its description and settings are under "Details" once it is installed. The PDF reader (Poppler) is first, marked "Required" while it is missing (it has no account and no limits); then, all optional, Tesseract OCR (install after a confirmation; its installed languages in one line, "Languages: …", and the other languages folded under "Add languages"), Typst, Pandoc, speech to text (with its models), qpdf, "Browser for agent steps" and "Pictures on this computer" (each installed after a confirmation that names the version, the download size, the source and the folder; the install log with Cancel).
  - **"Image and video services"**: the keys of the image step (OpenAI, Gemini) and of the video workflow (see "Social video series").

  Local models are marked "local" wherever a model is chosen. When Mehteran was updated while it runs, a banner says so, and its "Restart" button starts the server again with the new code and reloads the page (refused while a run or a draft is going on; a server started before this button is restarted by hand once).

A run starts in the Run section of the workflow's page ("Open" on a card, "Run" in the editor, "Run again" on a run: the form opens with that run's values, files excepted). The section is one column: "N steps · View the instructions", the description, the inputs (a file input takes an upload), then "Options", folded: the model inputs, "Model for every step" and "Only models on this computer" (the models are chosen automatically; opened, a model input offers the configured tools with lists of their models and thinking levels), "Also save the results to this folder". Below the options: "Run on a schedule instead of now" (a workflow that needs a file shows why it cannot be scheduled). At the end: "Start the run" with one line of what the run calls ("Calls: 4 · Claude Code"), and the whole estimate under "Details". "Start the run" opens the run on the Runs tab.

**The estimate in the Run section.** Under "Details" below "Start the run", the Run section shows the model calls of the run before it starts (`POST /api/templates/<source>/<id>/estimate {values}`; `mehteran/estimate.py`). It counts from the workflow and the chosen models only; it reads no file and calls no model. A step that uses a paid cloud service instead of a model (a picture of OpenAI or Gemini, an ElevenLabs voice) is listed with that service under the steps.

- "Calls": one pass in which every step runs once. An AI step (`ai.cli`) is 1 call. A condition that asks a model (`operator: ai`) is 1 call. A "Check and correct" step (`ai.refine`) is 2 calls: the text and one check. A loop (`ai.map`) makes 1 call per part; the number of parts depends on the text, so the window says "1 per part (at most N parts)", where N is the step's `max_items`.
- "With retries at most": the upper bound. Every step uses all its attempts (`retries` + 1, and one more by another model for a step with a fallback model or an `auto` model), every loop has its largest number of parts, and each `ai` condition asks twice (it asks again when the answer is not a clear yes or no). A wait for a usage limit repeats a call without using an attempt; the bound does not include it.
- One line per model: the tool, the model name, its calls, and the tool's usage now (the same data as the usage hint: what the tool reports, or Mehteran's own count of the last 5 hours). The line changes when you choose another model in the form.
- "Steps after a condition": such a step runs only when its branch is taken, so the run can make fewer calls.
- The tools do not tell how much of a usage limit one call takes. The window therefore shows no percentage per run.

**The choices in the box.** Until you close them, one line in the box "What would you like to do?" offers a start without writing: "Work with a document" opens the Run section of `document-explainer`; "Try with a sample document" (until your first run) opens it with a short made-up lease agreement already in the file field: `mehteran/ui/sample-tr.md` for the Turkish interface, `sample-en.md` for every other language, as the file `sample-lease.md`. "Write or reply" shows the library with six writing workflows only; data, education and research show the library filtered by that category. The line gives way while there is text in the box. While your AI tool is not installed or not signed in, a banner above the box leads to the Setup tab. `GET /api/welcome` answers `{show, choices: [{id, action, category, templates}]}`. The choices stay after the first runs; only "Do not show again" closes them (`PUT /api/welcome {"dismissed": true}`). The server keeps that in `<data>/configurations/library.json` (`welcome_closed`: `dismissed`; the value `used`, which earlier versions wrote after the first run, does not close them), not in the browser: the browser's storage belongs to one address and port, and the choice must hold for every browser and port.

**Setup's first question.** On a copy where no account is chosen and no AI tool is signed in, Setup first asks "Which AI account do you have?" (`setup.js` `choosePrimary`) with four choices: "Claude" (Claude Pro or Max subscription), "ChatGPT" (ChatGPT Plus or Pro), "Google" (a Google account) and "No subscription" (a free model that runs on this computer; slower, needs enough memory). The choice is saved as `primary` (`claude`, `codex`, `antigravity` or `ollama`) in `<data>/configurations/providers.toml` (`PUT /api/setup/primary`). Mehteran then puts that tool first in the model order (not for `ollama`: an Ollama entry needs a model) and starts installing what is missing: that tool and the PDF reader; for "No subscription", the PDF reader and Ollama. The getting-started box (`onboarding`) then has three steps:

1. "Install the tools": the progress of the install, with its log. "Install missing tools" starts it again.
2. For Claude, ChatGPT and Google, "Sign in to the tools in use", with one button for the chosen tool: "Sign in with Claude", "Sign in with ChatGPT" or "Sign in with Google". A window and a sign-in page in the browser open; the page watches the sign-in for 10 minutes and updates by itself (without a terminal, it shows the sign-in command instead). For "No subscription", "Download a model", with "Download the recommended model (<name>)": the last recommended model that is not an embedding model and needs at most 60 % of the computer's memory, in the interface language when one is.
3. "Start your first run", with "Go to workflows →".

When everything is ready, the box shows "Setup is complete", "Account: <name> · Change" and "Go to workflows →". "Change" clears the choice (`primary` `""`) and shows the question again, also when a tool is already signed in (until the page is reloaded). A copy set up before this question existed, with a tool already signed in, is not asked: Setup keeps the earlier rule (every tool that a template uses is needed).

### Building a workflow: starters, "Describe it", warnings, "Test this step"

- **New workflow** asks only for the name. The id is made from the name ("Haftalık İş Raporu" gives `haftalik-is-raporu`; letters are folded as the library search does; a number is added while the id is taken). You can write another id under "Advanced settings" in that window.
- **The empty canvas** offers three starters: "Read a document → AI → Save", "A text I type → AI → Save" and "Describe it, I will build it". A starter adds the steps, their connections and the inputs of the run form (the file or the text, the model, the language of the answer) in one step; "Undo" brings the empty canvas back. Nothing is called a problem before the first step.
- **The model of a step** is one list: the run form's model inputs, the automatic choices, and the tools. Under "Details": the tool's model and thinking level (each from a list), the written value (for a name that is not in the lists) and "Test this model".
- **The palette** lists the step types; folded (an existing workflow on a window narrower than 1680 px), it is one "+ Add step" button that opens it.
- **Adding a step** (a click on the palette) connects it from the selected step, or else from the step added last, when that step gives a text; the new box stands to the right of it. A step dropped on the canvas is connected only from the selected step. A step that takes a model gets the run form's model input (made when there is none). All of that is one step of "Undo".
- **Problems and warnings** name the step by its title and the field by its label; a click opens that field. A problem blocks running. A warning does not: the workflow passes the check but probably does not do what you want. The warnings are: a step with no incoming connection whose instruction uses no field of the run form; a step whose result nobody uses; a workflow with no export step and no result. The Run section shows the warnings too. No built-in template has one (`tests/test_mehteran_drafting.py`).
- **Texts in two languages**: a name, description or label has one field, in the interface language. The text of the other language (Turkish or English) is under "Advanced settings"; until you write one there, it is the same text.
- **"What would you like to do?"**: the box at the top of the Workflows tab, the one place to start. Write what you want to do. While you write, up to three ready workflows that fit show under the text (your own ones too); a click opens the run form. No model is asked for this: the page compares your words with the names and descriptions of the workflows, in Turkish and English. When none fits, or you want your own, select "Build the workflow". The model is the automatic choice of your installed tools; the box names it. The work shows in the box as one line with "Stop", and below it "Transcript of the AI tool", open: the tool's text and tool uses as it works, live from its log ("Waiting for the AI tool's first words…" until the first line comes). It follows the end unless you scroll up, and it can be folded. The model writes the workflow, with the instruction of every AI step (the same calls as below). A draft that passes the check is saved to your workflows at once, and its page opens on the Run section with **"Here is what I built"**: the steps with their instructions ("Edit the instruction" changes one in place), "Change: …" (one sentence, for example "make it shorter": the model writes the workflow again from its current file and the sentence; a result that passes the check replaces it, otherwise it stays as it was), "Looks good" (closes the card) and "Delete". Nothing runs until you start it. A draft that does not pass the check opens in the editor with its problems.
- **"Describe a change" in the visual editor**: with no step selected, the "General" tab of the workflow panel has the same box as the Instructions tab. The model gets the workflow as it is in the editor, with your unsaved edits (at most 60,000 characters of YAML). A change that passes the check replaces the workflow in the editor as one "Undo" step; nothing is saved until you select "Save". The id, the author, `based_on`, the privacy setting and the positions of the steps that stay do not change. If you edit the workflow while the model works, its answer is not applied. A workflow with `privacy: local` is sent only to a local model. When a step used a field of the run form before the change and no step uses it after, a warning names the field: a small model may drop, for example, the text that a step works on. The box on the Instructions tab and "Change: …" show the same warning.
- **"Describe it, I will build it" on the empty canvas**: write what the workflow should do, choose the model, and that model writes a first draft. This is one model call; when the answer does not pass the check, one more call repairs it with the list of problems. The draft opens in the editor as an unsaved workflow with the note "<model> wrote this. Check the instruction of every step, then run it." It is never saved or run by itself. A draft that still does not pass the check opens on the YAML tab with its problems. Every model step of the draft uses a model input of the run form: one for the whole workflow, or one per role when you ask for different models (for example a low-cost one that searches and another one that checks). A model input that no step uses is left out. The draft saves its final text, and also the result of an earlier step when you ask for it (for example the table of a first step as Excel and the report at the end), each in the formats you name (else Markdown and Word). The draft has a `language` input, and is written in the instruction-only style. What you write is sent to the tool of the model you choose, like any step's prompt.
- **"Test this step"** (under the instruction of an AI step, or the question of a condition that asks a model) runs only that step, with your unsaved changes. The texts of the steps before it come from the last run of this workflow in which those steps finished (the panel names that run), or from a sample text that you paste. The panel shows the model, its tool's usage, and then the answer. It is one model call; it counts for the usage page; nothing is saved and the source run does not change.

How it works: `mehteran/drafting.py`. The draft prompt has a summary of the node types made from the registry (`nodes.REGISTRY`, the same data as `GET /api/node-types`), the rules, two example files, and your description between data tags. Both features are jobs of the server (`POST /api/editor/draft`, `POST /api/editor/try`, state and live log with `POST /api/editor/jobs/<id>`, stop with `POST /api/editor/jobs/<id>/cancel`); the model call runs in its own process like a run's step, so "Stop" ends the tool too. `schema.warnings()` makes the warnings.

### The band: a player for each kind of step

Mehteran conducts your AI tools as a mehter, the Ottoman military band, plays together. Each kind of step has its player. The player is on the step in the editor, in the Instructions tab and on a run's page; the panel of a selected step also says the player's name and part. The player of a step that works now moves (not when your system asks for less motion).

| | Player | Step | Why |
|:-:|---|---|---|
| <img src="assets/band/sancaktar.svg" width="56" alt=""> | **Standard bearer (sancaktar)** | Extract document text | Walks in front of the band: the text comes in with this step. |
| <img src="assets/band/zurnaci.svg" width="56" alt=""> | **Zurna player (zurnacı)** | AI step | The zurna plays the melody: the model writes the text. |
| <img src="assets/band/davulcu.svg" width="56" alt=""> | **Davul drummer (davulcu)** | AI for each part (loop) | The same beat again and again: the same instruction for each part. |
| <img src="assets/band/nakkareci.svg" width="56" alt=""> | **Nakkare drummer (nakkareci)** | Check and correct; Validate expense tables | The nakkare is a pair of small drums: one writes, the other checks. |
| <img src="assets/band/zilci.svg" width="56" alt=""> | **Cymbal player (zilci)** | Merge texts | Two cymbals make one sound: several texts become one. |
| <img src="assets/band/cevgenci.svg" width="56" alt=""> | **Çevgen bearer (çevgenci)** | Condition | The staff has an arm on each side: the flow goes one way or the other. |
| <img src="assets/band/mehterbasi.svg" width="56" alt=""> | **Mehterbaşı, the conductor** | Human approval | The band waits for the sign. In an approval, the sign is yours. |
| <img src="assets/band/borucu.svg" width="56" alt=""> | **Boru trumpeter (borucu)** | Export document; Share on X | The trumpet announces: the result leaves the workflow. |
| <img src="assets/band/koscu.svg" width="56" alt=""> | **Kös drummer (köscü)** | Create an image; Create a video; the video series steps | The kös is the largest drum: pictures, voice and video. |
| <img src="assets/band/tugcu.svg" width="56" alt=""> | **Tuğ bearer (tuğcu)** | Browser agent | Goes ahead of the band: the agent goes out to the web sites. |

In the Chat tab, the Mehterbaşı is the model that leads a team. The small instruments there (davul, zurna, boru, kös) mark the tool that wrote a reply, not a kind of step.

Each player is one line in the logo's cobalt, as if the pen never left the paper. The players are drawn in `mehteran/ui/band.js`: `BAND` has the points that the pen passes, `PLAYERS` gives each step type its player. After a change there, run `node scripts/band_svg.js`: it draws the band of the empty pages and the pictures of this table again.

### A run's results: read, compare, edit, export

- **Read**: once a run has ended, its first text result is shown formatted in the results box, with "Open in full" (the reader); above it is one download per file the workflow saved ("↓ Word", "↓ Markdown", …). The other Markdown results have a button each (its name opens the reader, "↓" downloads it); a step's outputs open the same reader. A `.md` result is shown formatted: headings, paragraphs, bold, italic, strikethrough, lists, numbered lists, block quotes, code, GFM pipe tables, links, horizontal rules and figures (below). "Formatted / Plain text" switches the view; the browser remembers the choice. A line break inside a paragraph is kept, as in the exported documents. Each block finds its own direction (`dir="auto"`): an Arabic paragraph reads right to left, an English one left to right, in any interface language; a list, a quote or a table follows the first letter of its text. A link opens only an `http` or `https` address, in a new tab (`rel="noopener noreferrer"`); any other address keeps only its text. Raw HTML in a result stays text. The renderer is `mehteran/ui/markdown.js`: it builds the page with DOM calls and text nodes only (no HTML strings).
- **Figures**: a fenced code block marked `figure` holds one JSON object that Mehteran draws as an SVG figure, in the reader and in the HTML export. A model writes only data, never markup: `{"type": "plot", "alt": "…", "x": [-6, 6], "y": [-4, 8], "grid": 1, "items": [...]}` is a coordinate plane whose items are `{"fn": "0.5(x - 2)^2 - 3"}` (a function of x: numbers, `x`, `+ - * / ^`, parentheses, `sqrt abs sin cos tan exp ln log`, `pi`; parsed by hand, never run as code), `{"line": [[x, y], …], "closed": true, "fill": true}`, `{"points": [[x, y, "A"], …]}`, `{"circle": [x, y, r]}` and `{"text": "8 cm", "at": [x, y]}`; `"axes": false` makes a geometric figure with equal scales. `{"type": "bar", "alt": "…", "bars": [["Mon", 12], …]}` is a bar chart. `alt` (required) is the description for screen readers. Word, PowerPoint, PDF and EPUB put the figure in as a picture (Word and PowerPoint need Typst for it, which draws it as a PNG; without Typst they show the description in italics); the e-mail shows the description. A block that is not a valid figure stays a code block. The rules are in `mehteran/common/figure.py` (the export) and `mehteran/ui/markdown.js` (the reader); `tests/test_mehteran_figure.py` checks that the two draw the same figure. The HTML export also shows answer choices (lines "A) …" to "F) …" in one paragraph) as a grid of boxes. The template **Exam practice set** uses figures.
- **Compare** (a finished run, "⇄ Compare" in the results box): the run's result next to the same result (the same output id) of another finished run of the same workflow (the same template; a run without a template: the same workflow id). Choose the other run, and the result when there are several. The paragraphs that differ are highlighted ("Highlight the paragraphs that differ"; in the formatted view). On a narrow window the two results are one under the other.
- **Edit** ("✎ Edit" in the reader): the text on the left, its formatted preview on the right (on a narrow window the text alone). "Save" writes the edited version next to the run, as `<run>/edited/<node>.<name>.md`; the original output never changes. The reader then offers "Original" and "Edited" (the edited version first) and the time of the last edit. Unsaved changes are not lost by Esc or "Close" without a question. Only a step's Markdown outputs (`nodes/<node>/<name>.md`) can be edited, at most 1 MB.
- **Export** (an edited version, "Export the edited version"): Markdown, Word, HTML, PDF or EPUB, made by the export step's own code (`nodes.export_document`, the code of `document.export`): Word with Mehteran's converter (Pandoc when it is installed and the text has formulas), PDF with Typst, EPUB with Pandoc. The title is the workflow name; the language is the run's first `language` input (else English). The file is saved as `<run>/edited/<node>.<name>.<format>` and downloaded. A format whose tool is missing says what to install ("PDF export needs Typst. Install Typst on the Setup tab.").

The API (with the session key, like every run route; `<output>` is the original output's path in the run folder, for example `nodes/report/text.md`):

- `GET /api/runs/<run>/edits/<output>` → `{path, exists, text, modified, limit}`.
- `PUT /api/runs/<run>/edits/<output>` `{text}` → `{path, exists, size, modified}`. Over 1 MB of UTF-8 text: 413.
- `POST /api/runs/<run>/edits/<output>` `{format}` → `{path, size}`. Unknown format: 400; nothing saved yet: 404; a missing tool: 400 with what to install.
- A path that is not a step's Markdown output, that leaves the run folder, or an `edited` folder that is a link elsewhere: 404. The edited files are files of the run: they are listed in "All files" and downloaded like the others.

### The run history, batches, saving to a folder, sharing

- **The list** (Runs tab): a search field (it finds the workflow name, the run's name and note, its main input, its id and its status; case and accents are ignored) and one group per workflow; a click on a group's title folds it (the browser remembers it). Each row shows the run's main input: the name of its first file, or else the first 40 characters of its first text or address input. A run that you named shows its name instead.
- **Name and note** ("✎ Rename" on a run's page): a name (at most 120 characters) and a note (at most 2000). The name replaces the workflow name in the list and on the page; the note is shown under the title and as the row's tooltip. `PUT /api/runs/<run>/label {label, note}`; an empty text removes it.
- **Delete** ("Delete" on the page of a finished run): the confirmation names the size of the run's folder. The run's rows and its folder `executions/<run>` are deleted; the usage records of its model calls stay. A run that is queued, running or waiting for an approval, or whose lock another process holds (`executions/<run>/.lock`), is not deleted: stop it first. Only paths inside the data folder are removed; a link inside the run folder is removed as a link, never followed. `DELETE /api/runs/<run>` (`{"dry_run": true}`: only `{size, deletable}`).
- **Delete runs older than…** (under the search field): 30, 90 or 365 days. The window first names how many finished runs and how many bytes; working runs are kept. `POST /api/runs/cleanup {days, dry_run}`.
- **A finished run's page**: the diagram, the steps and the live log fold into one line ("4/4 steps · 1 min · show the flow"), so the results have the room. A run that did not succeed stays open (its steps can be retried there). A failed run says at its top which step stopped it, why, and what to do next (resume, continue with another model, or check the sign-in on the Setup tab), and the details of that step are open.
- **Missing tools** (when you press "Start the run", also for a schedule): when a step or a chosen file needs a tool that is not installed, a window names it with its size, its source and the steps that need it. "Install and start" installs the tools one after the other and then starts the run; "Start without them" starts at once; "Cancel" stops a running install (the PDF reader finishes its own). The list is worked out from the steps and the file names, so a workflow file does not have to say anything: PDF reading, text recognition, speech to text, Pandoc, Typst, FFmpeg, the browser of agent steps and pictures on this computer. The AI tools are not part of it. What only the step can find out (a PDF turns out to be scanned) fails that step, and the run's page offers "Install and resume". Code: `mehteran/needs.py`, `mehteran/ui/needs.js`.
- **Once per file** (the Run section, under a single-file input: "Run once for each file"): choose up to 50 files; each becomes one queued run with the same other inputs. The list shows them as one batch row with its progress ("2/5 done"); open it to see the runs. At most 2 runs of a batch work at a time (there is no limit per provider yet); the others wait as "queued". The estimate of the window shows the calls × the number of files. `POST /api/runs` with `"batch": {"input": "<file input>", "files": [<upload ids>]}` answers `{batch, ids, id}`. The queued runs of a batch are started again when the server starts.
- **Also save the results to this folder** (the Run section, also for a batch): choose a folder in the picker (see "Projects" under Chat). The server checks it: an absolute path to an existing, writable folder; not a system folder (`/`, `/etc`, `/usr`, `/System`, `/Library`, `~/Library`, `C:\Windows`, `Program Files`, ...), not Mehteran's own folder and not its data folder. The first time a folder is used, the window asks to confirm it; after that, the folder is remembered for this workflow (`<data>/configurations/output_folders.json`). The results are copied only after the run succeeded: the workflow's outputs (or, without outputs, the files its steps saved). Nothing is overwritten: a name that exists gets " (2)", " (3)", ... A run of a batch puts the name of its file first ("invoice-3 - report.docx"). The run's page says where the files went, or why they could not be saved. `GET /api/output-folders/<source>/<id>`, `POST /api/output-folders/check {path}` → `{path, problem, confirmed}`; `POST /api/runs` takes `output_dir` and `output_confirmed`.
- **Share** ("⋯" on a workflow's page, "Share"): downloads `<id>.mehteran.yaml`: the workflow file with `author` (an optional name you type) and, for a built-in template, `based_on: builtin:<id>@<version>`. `GET /api/templates/<source>/<id>/share?author=<name>`.
- **Import with a preview**: "Import" (paste the YAML or choose a file), or a `.yaml` file dropped on the library, first opens a preview: the description, the author, the diagram, the inputs, what the workflow needs here (each model with its tool and whether it is installed and signed in, the local tools such as Typst or Tesseract, and whether it reads web pages), every instruction it sends to a model, and its problems. "Add to my workflows" imports it; when its id is taken, it asks for a new one. The check refuses credentials as for every import. `POST /api/templates/preview {yaml}`, `POST /api/templates/import {yaml, id}`.
- **The user guide** (the footer's "Guide") is shown formatted, like a Markdown result.

## Languages

One list holds every language: `mehteran/languages.json` (the language registry). An entry has the code, the language's own name, its English name, the country code of its flag and its direction: `{"code": "ar", "native": "العربية", "english": "Arabic", "flag": "sa", "dir": "rtl", "ui": true}`. The Mehteran page and the workflows use this list (`mehteran/languages.py`, `GET /api/languages`).

- **Interface languages** (`"ui": true`): Türkçe, English, العربية, Deutsch, Français, Español, Português, Italiano, Русский, فارسی, اردو, Bahasa Indonesia, Bahasa Melayu, Azərbaycanca, Bosanski, Shqip, 简体中文, 日本語. Choose one with the language button at the top right: a list with flags and a search field (type a name in any language, or the code). The keyboard works: Enter, Space or ↓ opens the list, ↑ ↓ move, Enter chooses, Esc closes. The choice is kept in the browser. Arabic, Persian and Urdu turn the page right to left (`<html dir="rtl">`); the workflow drawing, code and logs stay left to right.
- **Complete and partial languages**: Turkish and English have every text. Another language may have only some of the texts; a text that it lacks is shown in English (the page and the server messages both). Today all 18 languages have every text of the interface and of the server messages; `coverage` shows it. The labels and help texts of the step settings in the editor are Turkish and English only.
- **Flags**: a flag is a country's, a language is not: the flag only helps to find the row, the language's own name is always written beside it. The flags are SVG files of this program (`mehteran/ui/flags/<country>.svg`, from flag-icons 7.2.3, MIT; the license is in that folder), because emoji flags do not show on Windows. Nothing is loaded from the internet.
- **Output language of a workflow**: an input of type `language` offers every language of the registry in the same flag list. A `choice` input whose options are all language codes (and whose id contains `lang`) is shown as the flag list too, with only its options. The Run section starts at the interface language when the workflow offers it; else at the workflow's default.

### Where the texts are

| Texts | Turkish and English | Other languages |
|---|---|---|
| Mehteran's page (`S("key")` in `mehteran/ui/*.js`) | `mehteran/locales/tr.json`, `en.json`: `"ui"` | `mehteran/locales/<code>.json`: `"ui"` |
| Server and command-line messages (`i18n.t("key")`) | the same files: `"messages"` | the same files: `"messages"` |

These are the only two groups of texts (`"ui"` and `"messages"`), each with English as the reference.

- A text added in `mehteran/i18n.py` as `MESSAGES.update({...})` or `UI.update({"key": {"tr": ..., "en": ...}})` still works: it is merged into the loaded texts and does not remove the other languages of that key. `python3 -m mehteran.i18n_tools absorb` moves such blocks into the locale files (run it when nobody else edits `i18n.py`).
- The server reads the locale files when it starts: restart it after a change (the page says so).
- A text keeps the `{name}` placeholders of the English text.

```text
python3 -m mehteran.i18n_tools coverage              how many texts each language has
python3 -m mehteran.i18n_tools missing de            the keys German lacks, with the English text
python3 -m mehteran.i18n_tools missing de --json     the same as {"ui": {...}, "messages": {...}}
python3 -m mehteran.i18n_tools merge de done.json    adds a translated file of that form to the locale files
python3 -m mehteran.i18n_tools validate [de]         complete tr and en, known keys, equal placeholders
```

A new interface language: set `"ui": true` on its entry in `mehteran/languages.json`, then `missing <code> --json`, translate the values, `merge`, `validate`.

## Local models (Ollama) and text recognition (OCR)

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

**graphify** makes the map of a project's code ("Map of your code", see Projects). It gets a Python environment of its own in `.runtime/code-map` (about 170 MB), from PyPI, at the versions and SHA-256 sums of `mehteran/code_map_lock.txt`; only finished packages are taken, so no install script runs. It needs Python 3.11.5 or newer.

**uv and Node.js** start most MCP servers (`uvx`, `npx`; see Connections). Only what is missing is installed: uv 0.14.0 from its GitHub release, checked against the SHA-256 sum in `mehteran/programs.py`, into `.runtime/uv`; the latest LTS release of Node.js from nodejs.org, checked against its published sums, into `.runtime/node`. A Node.js older than version 20 counts as missing. Only Mehteran and what it starts use them. The two keep the packages that they download in their usual caches in your home folder.

The conda-forge installs (speech to text, qpdf) need micromamba; when it is missing, Mehteran's tool installer brings it with Poppler first (the confirmation says so).

**Recommended Ollama models** also list a vision model (`qwen2.5vl:7b`, 6.0 GB) and an embedding model (`bge-m3:567m`, 1.2 GB), labelled as such. Mehteran's steps do not send images to a model yet, and an embedding model cannot be a step's model. The embedding model is used for the search in the documents of a project; the vision model is listed for later use.

```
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

## AI tools of the workflows (providers)

Mehteran calls the AI tools through adapters of its own, one module per tool in `mehteran/providers/`: `claude` (Claude Code), `codex` (Codex CLI; the old name `chatgpt` still works), `antigravity` (Antigravity CLI), `gemini` (Gemini CLI) and `ollama` (local models). Each adapter knows the tool's command and Mehteran's own safe flags, the neutral system prompt, how the answer and a usage limit come out, where the text goes, the billing kind, the context size and the default number of calls at once. A provider given by its command (a `[providers.*]` section of the settings file, see "Where the data is") runs through `mehteran.common.calls.call_command`.

| Tool | Billing shown | Text goes to | Flags Mehteran adds |
|---|---|---|---|
| Claude Code | subscription (API key when `claude auth status` names an `apiKeySource` that Mehteran passes) | Anthropic | `-p --safe-mode --tools "" --no-session-persistence --strict-mcp-config --output-format stream-json --verbose --system-prompt …`; never `--bare` (it would need an API key) |
| Codex CLI | subscription (API key when `codex login status` says so) | OpenAI | `exec --sandbox read-only --ephemeral --ignore-user-config --skip-git-repo-check --color never -o <file>` |
| Antigravity CLI | free account | Google | `--input-format stream-json --output-format stream-json --disable-slash-commands` |
| Gemini CLI | API key (billed): personal Google accounts lost the free CLI sign-in; the free Google path is Antigravity CLI | Google | `-p … -o json --skip-trust` |
| Ollama | local (a `…:cloud` / `…-cloud` model: Ollama Cloud, not local) | this computer | Ollama's HTTP API on 127.0.0.1 |
| Local server (`openai-local`) | local | this computer | `POST <url>/chat/completions` with `stream: true` (LM Studio, llama.cpp's llama-server, vLLM) |

**Local server.** Setup → "Order and permissions" → "Local server (OpenAI-compatible)": the server's address (only `http(s)://127.0.0.1|localhost|[::1]:<port>/…`), a model (or the server's first one from `GET <url>/models`), "Save" and "Test". Mehteran calls it with the standard library (`urllib`), with no proxy and without following a redirect, so Mehteran sends the text to this computer only; the answer streams into the live log. It counts as local (`auto:local`, privacy: local). The server itself can send the text on: a gateway such as LiteLLM may ask a cloud model, and Mehteran cannot see that. For such a server select "This server sends the text on to an internet service" (`forwards = true`): it then does not count as local, a "privacy: local" run refuses it, and `auto` does not choose it. A "privacy: local" run that has already started checks this again before each model call. You can still choose it by name. A step uses it as `openai-local/<model>`; a model name with `/` cannot be written. Settings: `[providers.openai-local] url = "http://127.0.0.1:1234/v1"`, `model = "…"`.

The Claude flags were checked against `claude --help` (2.1.316). The Codex flags come from the Codex CLI reference; `codex exec` was not tried in a real call here, a chat in a folder was (Codex CLI 0.167.0). Antigravity CLI has `--sandbox` and `--mode plan`; Mehteran does not add them: checking that they leave a plain answer unchanged needs a real model call, and plan mode may answer with a plan. Every call runs in an empty temporary folder and asks for no tools.

**A chat in a folder: the Agent Client Protocol (ACP).** In a chat with "Read a folder" or "Edit a folder", and in a project, Mehteran talks to Codex and Antigravity CLI over [ACP](https://agentclientprotocol.com) (`mehteran/providers/acp.py`): JSON-RPC messages on the tool's stdin and stdout. The reply arrives while it is written, and the next message continues the tool's own session. When the tool asks for a permission, Mehteran answers. It allows a file change inside the folder (only with "Edit a folder"), reading inside the folder, and the web (not in a scheduled turn). It allows the tools of your connections, which Mehteran checks itself. It refuses everything else, also commands, and the tool goes on without it. A chat with "Chat only" goes this way too when it has connections: in its own empty folder, with those tools, and without file changes. Codex has no shell there, and its own plugins and MCP servers are off. Antigravity CLI may run a command that it takes for harmless (such as `ls`) in its sandbox; Mehteran refuses the others. Claude Code keeps its own command line.
- Codex needs one more part, Codex ACP 2.18.0: Setup → "Codex in your folders" → Install, or "Install" under the message box of a project. `npm ci --ignore-scripts` installs it from the lock file `mehteran/codex_acp_lock/package-lock.json` (exact versions and sha512 sums) into `.runtime/codex-acp`, about 18 MB. It needs Node.js, and it uses the Codex that you signed in to. Codex runs commands in its own sandbox: they write only in the folder and in your temporary folder (`$TMPDIR`), and have no network.
- A folder can bring settings that start programs (`.codex/config.toml`, `.agents/hooks.json`, `.agents/mcp_config.json`, `.agents/plugins/`). Mehteran does not let the tools load them: Codex gets the folder as "untrusted", also when you trusted it in Codex. Antigravity CLI opens an empty folder of the conversation, and asks Mehteran for each file of your folder.

**Billing guard.** The worker's environment has none of `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CODEX_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`, so a tool cannot bill an API account by accident. "Allow an API key (billed)" for a tool (Setup → "Order and permissions" → "Settings per tool") gives that tool back its own variables. The choice is frozen with each run. A key that a tool stores itself (a Codex API key login, `~/.gemini/.env`) is not an environment variable: the Setup tab then shows "API key (billed)".

**`auto`.** A model may be `auto`, `auto:fast`, `auto:strong` or `auto:local` (the templates' default is `auto`). When a run starts, Mehteran takes the user's model order (Setup: "Model order", with ↑ ↓ and ✕; without one, the installed and signed-in tools in the order Claude Code, Codex, Antigravity, Ollama) and keeps only the tools that are installed, signed in and not billed by an API key. `auto` takes the first one; `auto:fast` its fast model (Claude: `haiku`) or a low thinking level; `auto:strong` its strong model (Claude: `opus`) or a high level; `auto:local` only a model on this computer. A provider with a usage limit that has not reset goes to the end. The choice and the other candidates are frozen into the run (`provider_cfg.auto`). The run form shows "Automatic: <model> · <usage>" and lets you choose a tool instead; a template whose default tool cannot run here starts on `auto`.

**Usage limits across runs.** Before each call, a provider whose last usage limit has not reset (known only from Mehteran's own call records: the `calls` table of all runs) is treated as blocked without a call. An `auto` step then moves to the next model of its candidates; when every one is blocked, it waits until the earliest reset. A step with a fixed model waits as before. A step does not count its own limit this way (it waits for it itself; a resume tries again).

**Calls at once.** Each tool has a limit of calls at once over all runs of one Mehteran program (defaults: Claude Code and Codex 2, Antigravity 1, Ollama 1; Setup → "Order and permissions" → "Settings per tool" → "At once"). It comes on top of the 4 calls per run.

**Privacy: local.** A workflow with `privacy: local` (a top-level key), or a run started with "Only models on this computer", accepts only local models: `auto` becomes `auto:local`, and any other model is refused before the run starts. The run form's estimate lists each step with where its text goes ("Sent to: Anthropic", "Stays on this computer (Ollama)") and marks the steps that privacy: local would refuse.

**Model for every step.** The Run section's "Model for every step" runs every model step of the workflow with one tool (or with "Automatic": the model order), whatever the workflow and its model fields set; the step fallbacks use it too, and the workflow's own model fields are hidden. It is for a person who has only one of the AI tools: a workflow written for Claude runs with Codex alone. The estimate shows the chosen model. Privacy: local still applies. A run that names a tool that is not there says so and points to this choice. API: `every_step` in `POST /api/runs` and in the estimate (`POST /api/templates/<source>/<id>/estimate`); command line: `mehter run <workflow> --every-step codex`.

**Settings file** `<data>/configurations/providers.toml` (written by the Setup tab; no secrets):

```
order = ["claude", "codex/gpt-5.5@high", "ollama/qwen3:8b"]
primary = "claude"
[providers.claude]
api_key = false
concurrency = 2
[providers.ollama]
model = "gemma3:4b"
options = {num_ctx = 8192}
```

`primary` is the account of Setup's first question (`claude`, `codex`, `antigravity`, `ollama`; missing: not chosen). API: `GET /api/providers` → `{providers: [{name, label, vendor, local, adapter, installed, signed_in, billing, default_billing, api_key_allowed, key_dropped, problem, concurrency, in_use, blocked_until, models}], order, order_is_default, auto: {auto|auto:fast|auto:strong|auto:local: {name, vendor, local}|null}}`; `PUT /api/providers {order?: [model], providers?: {name: {api_key?, concurrency?}}}`. `POST /api/runs` and the estimate take `privacy: "local"`. Claude Code's live output: its stream-json events are shown as text in the step's live log, and each call's `rate_limit_event` updates `usage.json`.

## Subscriptions and the providers' terms

Mehteran starts the providers' own, unmodified command-line tools on your computer, signed in with your own account. It never reads, stores or forwards your sign-in.

- Anthropic's [Consumer Terms](https://www.anthropic.com/legal/consumer-terms), section 3.7, prohibit accessing the services "through automated or non-human means, whether through a bot, script, or otherwise". The exceptions are an Anthropic API key and uses that Anthropic explicitly permits.
- Claude Code's [legal page](https://code.claude.com/docs/en/legal-and-compliance) allows "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription". It also says: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code". Developers who build products "should use API key authentication".
- OpenAI documents `codex exec` for "repeatable workflows and pipelines" ([Codex CLI](https://developers.openai.com/codex/cli)). Its article on [Codex with a ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) does not address automation.
- Google's [Gemini CLI terms page](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html) says which terms apply to each sign-in type. It does not address automation.

So it is not clearly settled whether scheduled, batch or background runs on a consumer subscription are allowed. You are responsible for the use of your account. For heavy or unattended use (schedules, batches, the background), the providers recommend an API key: turn on "Allow an API key (billed)" for that tool on the Setup tab (see "Billing guard"). A local model (Ollama, LM Studio) has no such terms.

**What Mehteran does by default:** scheduled and batch runs use only local models and tools with an API key. A step that would use a subscription or a free account is refused, with the reason, when the schedule is made or the batch starts; with the model `auto`, such tools are skipped. To allow subscriptions for these runs, turn on "Allow subscriptions and free accounts for scheduled and batch runs" under Setup → AI tools of the workflows. A run that you start yourself is not affected. The rule is `Engine.unattended_problem`; the setting is `unattended_subscriptions = true` in `<data>/configurations/providers.toml` (`PUT /api/providers {"unattended_subscriptions": bool}`). A provider given by its command has no known billing and is not refused.

This is not legal advice. Checked on 24 November 2026; terms change.

## Usage, switching the model of a step, live logs

**Usage** (`GET /api/usage`). Mehteran counts each of its model calls (table `calls`: provider, model, start, seconds, outcome `ok` / `failed` / `quota` / `aborted`, for a limit until when). Per provider:

```
{generated, providers: [{provider, tool ("claude"|"codex"|"gemini"|"antigravity"|"ollama"|null), configured,
  calls, ok, failed, quota, aborted, seconds, last_call,
  windows: {today|5h|7d: {calls, ok, failed, quota, aborted, seconds}}, models: {<model>: {...the same counts}},
  last_quota: {at, until, message}|null, resets_at (until, while it is in the future)|null,
  tool_reported: {...}|null,
  setup_quota: <the last limit of a Setup model test>|null}]}
```

`tool_reported` is only what a tool itself writes; `null` means unknown:

- Codex: its session logs (`~/.codex/sessions/**/rollout-*.jsonl`, `$CODEX_HOME`) hold its rate limits; the newest entry: `{source: "codex-session-log", observed_at, plan, limit_reached, windows: [{name: "primary"|"secondary", used_percent, window_minutes, resets_at, expired}]}` (primary: the 5-hour window, secondary: the weekly one; `expired`: the window has reset since). Mehteran's own Codex calls are `--ephemeral` and write no session log, so the value comes from the last interactive Codex use. No credentials file is read.
- Claude Code: answers `/usage` in print mode from the account, without a model call. Mehteran asks in the background when its last answer is older than 5 minutes (`GET /api/usage` starts it and says `refreshing: true`), and `POST /api/usage/probe/<provider>` (a Claude provider only) asks now: `{source: "claude-usage-command", observed_at, windows: [{name: "five_hour"|"seven_day"|"seven_day_model", model (the weekly window of one model), utilization (0–1), resets_at}]}`. Each workflow call also updates the value from the `rate_limit_event` of the stream-json output (`source: "claude-rate-limit-event"`). A Claude Code that does not know `/usage` gets one call with the smallest model and a one-word prompt, only on the probe request.
- Gemini CLI, Antigravity CLI, Ollama: no limits reported (`null`).

**Switching the model of a step** (`POST /api/runs/<run>/nodes/<node>/switch` `{provider: "gemini/<model>", review?: true}` → `{ok}`): for an AI step that waits for a usage limit, failed, was cancelled or was interrupted. The provider must be configured. The event log gets "Model switched: old → new" (key `event_switched`). A waiting step stops waiting at once and runs again with the new model; the others are retried. A loop keeps the parts it already has (a part's answer is keyed by its prompt, not by the model). Not switching means waiting, as before. The run keeps the new model (`providers` of the run).

A step may name a fallback model (off unless written): `fallback_provider: gemini/gemini-2.5-pro` (or a `provider` input, `"{{inputs.backup}}"`) next to `retries`. When the step's model reports a usage limit, the step switches to it at once instead of waiting (event key `event_switched_auto`); when the fallback reports a limit too, the step waits. When the step's model fails for good (its last attempt failed or timed out), the fallback tries the step once (`event_switched_failed`); an `auto` step moves to the next tool of the model order in the same way. Finished parts of a loop are kept. Two cases have no other model: an agent step (`ai.agent`), because it may have acted on a site already, and a step that failed before it asked a model. Only AI steps (and conditions that ask a model) take it; the check refuses others and names that are not provider names.

Some failures would come again with the same model: the sign-in is gone, the account has no credit, the text is too long, the tool does not know the model, or the tool is missing. Mehteran does not repeat such a call (`mehteran/failures.py`): the other model takes over at once, or the step fails. The run page then says what to do for that kind of failure. An account without credit is not a usage limit: the step does not wait for a reset.

**Live logs** (`GET /api/runs/<run>/log?node=<node>&offset=<bytes>` → `{text, offset, size, done, status}`): each node writes `nodes/<node>/log.txt` while it works: attempts, each model call (and its answer), a "still working" line every 30 seconds, usage-limit waits, model switches, loop parts. Read it from `offset` 0, then from the returned `offset`; `done` is true when the node has ended and everything was read. At most 64 KB per answer, 2 MB per log; obvious secrets (`sk-…`, `Bearer …`, Google and GitHub keys) are masked. A log is written in the language of the run.

What streams: Ollama's answer streams into the log as the model writes it. The command-line tools (Claude Code, Codex, Gemini CLI, Antigravity) are called through Mehteran's adapters (`mehteran/providers/base.py` `run`); its `on_output` callback gives each line of the tool's stdout as it arrives, and the worker writes it to the log (`mehteran/toolstream.py`). The answer that the call returns is the same as without it. A provider given by its command (`[providers.*]` of the settings file) runs through `mehteran.common.calls.call_command` and shows its answer at the end. A tool shows live only what it prints on stdout while it works:

- Antigravity CLI (`--output-format stream-json`): its JSON events are turned into text: the answer's text as it is written, and an error line from a failed result.
- Claude Code (`--output-format stream-json --verbose`, Mehteran's adapter): the assistant's text as each message arrives, and each tool use as a short line (`· tool: Read`), never the raw JSON. Its `rate_limit_event` is kept for the usage page.
- Codex (`codex exec ... -o <file>`): prints its final message on stdout at the end; its progress goes to stderr, which is not shown live. The answer appears at the end. (In a chat with a folder it arrives as it is written.)
- Gemini CLI (`-o json`): prints one JSON document at the end; nothing is shown live, and the answer appears at the end.

Meanwhile the log shows the call and the heartbeat lines. Streamed text is written in whole lines (a long line up to its last word but one), so that secrets are masked whole; the parts of a loop write whole lines with their label (`part 3: `). When the streamed text already ends with the answer, the answer is not written a second time.

**Activity** (`GET /api/activity` → `{runs: [...], time}`), cheap enough for a header indicator: each running, queued or waiting run `{id, workflow_name, status, started, elapsed, done, total, waiting_quota, nodes: [{id, status, started, elapsed, attempts, waiting_reason, progress}]}` (only the nodes that work or wait).

**In the interface** (`mehteran/ui/live.js`):

- Remaining usage: the interface shows what is left of each window (100 % minus the used share that the tool reports), as a bar with the time to the reset. It is in two places: a chip in the header on every tab ("Remaining · Claude 31% · 5 hours · Codex 7% · Weekly": per tool, the window closest to its limit, with its name, so that a 5-hour and a weekly share are not read as one scale; its list shows every window and has "Refresh"), and each ready AI tool's card in Setup (one bar: the window closest to its limit; every window under "Details"). The part "Order and permissions" has no usage column. The tools report percentages, not token counts. A tool that reports nothing says so; Mehteran then shows its own count of calls.
- Setup: under "Details", each AI tool's card has a "Usage" part: Mehteran's own counts (today, last 5 hours, last 7 days: calls, failures, usage limits, time), the last usage limit with a countdown to its reset, and the remaining usage. A Claude Code card has "Check usage" (`POST /api/usage/probe/<provider>`).
- The run form and the model choice of a step show a short usage hint next to the tool ("5 hours: 54 %"), in a warning colour near a limit.
- The run page: an overall progress bar, elapsed timers, attempts and the waiting reason of each step, and the live log of the selected step (else the step that works now): monospace, it follows the end, pauses when you scroll up ("Paused · jump to the end"), "Copy". A step that waits for a usage limit, failed, was cancelled or was interrupted offers "Keep waiting" (the default) and "Continue with another model" (every configured model, with its usage hint); the step's panel lists its model switches.
- The editor: "Fallback model" in the advanced settings of a step that takes a model (empty: off).
- The header shows what runs now ("2 running", in a warning colour while something waits for a usage limit); a click lists the runs, each a link with a stop button (■). It asks every 4 seconds while something runs, every 20 seconds otherwise, and less often while the window is hidden.
- The library: a star on each card and beside the sections of the workflow's page marks a favorite (kept in `<data>/configurations/library.json`; `PUT /api/templates/<source>/<id>/favorite {on}`; the list's `favorite` flag). "My workflows" starts with "Recent runs": the last 5 runs (the runs of one batch count once), each with its workflow's icon, its name or main input, the workflow and the time, its status (a failed run shows the first line of its error), "Results" (or "Open" while it is not finished) and "Run again" (the run form with the same values); "All runs" opens the Runs tab. While a shown run is not finished, the list is fetched again every 5 seconds, only on the Workflows tab and while the page is visible. Runs are not counted as workflows. "Favorites" come next, with a "★ Favorites" filter. The run form remembers the last values of each workflow in this browser (models, choices, texts; never files or anything named like a key or password): "Same as last time" fills them in. "/" puts the cursor in the search.

## Command line

Run the social video workflow with the command below. The web interface, CLI and scheduler use the same workflow engine. The CLI prints the run ID at the script approval, the audio preview path at the voice approval, and the ZIP path at completion.

Save your OpenAI and ElevenLabs API keys under Setup → Image and video services. Paste a new value to replace a key or use Remove saved key. When there is no saved key, Mehteran uses `OPENAI_API_KEY` and `ELEVENLABS_API_KEY` from its startup environment. The default script model is Opus through Claude Code. Enter the voice ID on the same screen to select a voice available in your ElevenLabs account, such as a native Turkish narrator. The `MEHTERAN_VIDEO_VOICE_ID` environment variable is also supported.

```sh
./mehter run builtin:topic-video-series --input "topics=Zeytin ağacı nasıl büyür?" --input language=tr
./mehter approve RUN_ID review
./mehter approve RUN_ID listen
```


```
./mehter templates                               list the templates
./mehter validate my-flow.yaml                   check a workflow file; lists every problem
./mehter run document-comparison \
    --input documents=old.docx --input documents=new.docx \
    --input model=claude/opus@high --input language=tr
./mehter run document-comparison \
    --input mode=set --input documents=a.pdf --input documents=b.docx --input documents=c.md
./mehter runs                                    the run history
./mehter resume <run> [--node <id>]              continue a run, or retry one failed node
./mehter cancel <run>                            stop a run
./mehter approve <run> <node> [--comment ...]    approve a waiting approval node (reject: the same)
./mehter schedules                               the scheduled runs
./mehter background on|off|status                start Mehteran in the background at sign-in
./mehter update                                  bring a git copy up to date (see "Updates")
./mehter doctor                                  check that the installed AI tools still take Mehteran's options
./mehter eval [--model m] [--case id ...] [--out folder]   run the evaluation set
./mehter eval --compare before.json after.json   compare two evaluation reports
```

`run` takes a template id (`builtin:<id>`, `user:<id>` or a bare id) or a path to a `.yaml` file. An input with `multiple: true` takes `--input <id>=<file>` once per file. `--every-step <model>` runs every step with one model (`codex`, `claude/opus@high`, `auto`). It shows the status of each node until the run ends. Ctrl+C cancels the run. Exit code: 0 finished, 3 waiting for an approval, 1 otherwise.

Every command except `update` first runs the check of the book translation app (see "The book translation"); `update` runs it after the merge.

### `mehter doctor`

`mehteran/doctor.py`. Mehteran calls the tools with fixed options (`mehteran/providers/`) and reads what some of them report about their usage limits (`mehteran/usage.py`). An update of a tool can drop an option or change a report. For each installed command-line tool, without a model call:

- every `--` option of Mehteran's command must appear in the tool's `--help` (of its subcommand when the command starts with one, as `codex exec`);
- Claude Code: its `/usage` report can be read (it answers from the account, without a model call);
- Codex: its newest session log has a usage entry that can be read (missing until Codex was used once interactively; this is not a failure).

It prints one line per check (`✓` or `✗`, the tool, the message). The exit code is 1 when a check failed, and when no AI tool is installed.

### `mehter eval`

`mehteran/evals.py` runs the evaluation set: built-in templates with real models on fixed inputs, checked by rules. The cases are in `evals/cases.json`, their documents in `evals/docs/`. There are 7 cases over 6 core templates: `summary-tr` (`document-summary`), `minutes-en` (`meeting-minutes-actions`), `contract-tr` (`contract-risk-review`), `email-en` (`email-reply-draft`), `code-review-tr` (`code-review`), `ask-answered-tr` and `ask-missing-tr` (`ask-your-documents`; in the second one the answer is not in the document). One document holds a hidden injected instruction.

- Checks of a case: `language` (`tr` or `en`: the result must be in that language, counted from common words and Turkish letters); `any_of: [[a, b], ...]` (each group needs one of its texts in the result; case and accents ignored); `not_contains` / `not_regex` (texts or patterns that must not appear, for example an invented fact or the hidden instruction); `min_chars` / `max_chars`.
- The result is the Markdown of the workflow's export step (else the text of its last model step). An approval step is approved without a comment.
- `--model` sets one model for every step of every case (for example `claude/haiku`; default: the templates' own models). `--case <id>` runs only that case (repeatable). `--out` sets the folder of the report.
- Every run makes real model calls with the tools of the Setup tab: it uses their usage limits. The runs use a temporary data folder with a copy of the Setup tab's settings, so the run history stays clean.
- The report (JSON, `report-<date>-<time>.json`) goes to `<data>/evals/` (or `--out`). `--compare before.json after.json` shows what changed between two reports, for example before and after a change of the instructions.
- The exit code is 0 when every case passed, 1 otherwise, 2 for a wrong argument.
- The checks are rules, not a judge: a passed case can still read badly. CI does not run the evaluation set.

## Built-in templates

78 built-in templates in 10 categories. Each one is described in the Templates view (what it does, its inputs, its flow). A star after a name marks the templates of the "Start here" group (field `tier: core`). The field `tier` takes `core` or `experimental`. Four templates are `tier: experimental`: `topic-video-series` (it needs paid OpenAI and ElevenLabs API keys), `listing-search` and `stay-search` (a browser agent on websites that change) and `research-to-x-post` (sharing on X). The library card shows an "Experimental" badge, and the workflow's page shows a notice. The exam templates (SAT, AP, LGS, YKS) are in `exams`; `education` is general study and teaching.

Some older templates were merged into others. The old ids still work (runs, favorites and `mehter run` accept them): `multi-document-comparison` → `document-comparison`; `chapter-summaries` → `document-summary`; `multi-length-summary` → `document-summary`; `terms-plain-language` → `plain-language-rewrite`; `proofreading-change-list` → `writing-polish`; `abstract-title-improvement` → `writing-polish`; `sat-math-practice-set` → `exam-practice-set`; `sat-reading-writing-practice` → `exam-practice-set`; `lgs-yks-practice` → `exam-practice-set`; `ap-mcq-from-notes` → `ap-question-generator`; `ap-frq-generator` → `ap-question-generator`; `policy-gap-analysis` → `regulatory-compliance-checklist`; `client-follow-up-email` → `email-reply-draft`.

| Category | Templates |
|---|---|
| **Business** (`business`) | `business-plan-critique` (Business plan and pitch critique), `customer-feedback-insights` (Insights from customer reviews*), `expense-anomaly-review` (Invoice and expense anomaly notes), `financial-period-comparison` (Two-period financial comparison), `financial-report-analysis` (Financial report analysis), `job-posting-writer` (Job posting writer), `proposal-from-brief` (Proposal from a client brief*), `receipts-to-expense-table` (Expense table from receipts and invoices*), `request-triage` (Request and complaint triage), `review-reply-drafts` (Replies to customer reviews), `rfp-compliance-matrix` (RFP compliance matrix), `weekly-report-from-notes` (Weekly report from notes) |
| **Data** (`data`) | `data-analysis-plan` (Data analysis plan and interpretation), `dataset-documentation-review` (Dataset documentation review), `spreadsheet-analysis` (Spreadsheet (CSV / Excel) analysis*), `sql-query-writer` (SQL query from a question), `survey-response-themes` (Survey free-text themes) |
| **Documents** (`documents`) | `ask-your-documents` (Ask your documents*), `document-comparison` (Document comparison*), `document-consistency-check` (Document consistency check), `document-explainer` (Explain a document in plain language*), `document-summary` (Document summary*), `meeting-minutes-actions` (Meeting minutes and action items*), `pdf-to-slide-outline` (Slide outline from a long document*), `recording-to-notes` (Notes from a meeting or lecture recording*), `requirements-review` (Requirements document review) |
| **Education** (`education`) | `answer-key-verification` (Answer key verification), `differentiated-worksheet` (Differentiated worksheet), `essay-rubric-grader` (Essay grading with your rubric), `exam-from-lecture-notes` (A/B exam from lecture notes), `flashcards` (Flashcards (Anki)*), `lesson-plan` (Lesson plan), `mistake-explainer` (Missed-question explainer), `parent-letter` (Letter to parents), `question-variants-from-references` (New question variants from reference questions), `report-card-comments` (Report card comments), `scenario-generator` (Scenario, case and word-problem generator), `study-guide-questions` (Study notes and exam questions), `topic-video-series` (Social video series), `weekly-study-plan` (Weekly study plan) |
| **Exams** (`exams`) | `ap-frq-grader` (AP FRQ grading (double scoring)), `ap-question-generator` (AP question generator (multiple choice and free response)), `exam-practice-set` (Exam practice set (SAT, LGS, YKS)), `sat-math-solver` (SAT Math: worked solution with a double check), `sat-practice-scoring` (SAT practice test: scoring and study plan) |
| **Legal** (`legal`) | `contract-risk-review` (Contract risk review*), `nda-review` (NDA review), `regulatory-compliance-checklist` (Regulatory compliance checklist) |
| **Research** (`research`) | `academic-paper-review` (Academic paper review), `grant-proposal-review` (Grant proposal review), `literature-synthesis` (Literature synthesis), `research-question-critique` (Research question and hypothesis critique), `reviewer-response-letter` (Response letter to reviewers), `thesis-chapter-feedback` (Thesis chapter feedback) |
| **Software** (`developers`) | `bug-report-triage` (Bug report triage), `changelog-from-commits` (Changelog from commits), `code-review` (Code review*), `log-or-stacktrace-explainer` (Log and stack trace explainer), `pr-description` (Pull request description), `readme-from-code` (README from code), `test-cases-from-code` (Test cases from code) |
| **Web research** (`web`) | `ai-news-bulletin` (AI news bulletin), `economy-news-bulletin` (Economy news bulletin), `listing-search` (Find home or car listings), `research-to-x-post` (Research and prepare an X post), `stay-search` (Find a place to stay (hotel)) |
| **Writing** (`writing`) | `cv-and-cover-letter` (Tailored CV and cover letter*), `cv-job-fit` (CV and job posting fit), `document-translation-glossary` (Document translation with glossary and consistency check), `email-reply-draft` (Email reply draft*), `official-letter-writer` (Petition and formal letter writer*), `plain-language-rewrite` (Plain-language writing*), `product-description-seo` (Product descriptions and SEO text), `social-media-posts` (Social media posts from an article or report*), `style-guide-review` (Editorial review against a style guide), `tone-audience-adaptation` (Tone and audience adaptation), `translation-quality-review` (Translation quality review), `writing-polish` (Writing polish*) |

## Browser agent steps

A **Browser agent** step (`ai.agent`) lets a model open sites in Google Chrome, read them and, after an approval, fill in forms. It is the only kind of step that gets a tool; the other model steps only receive text and return text.

Setup, once:

1. Install Node.js (nodejs.org) and Google Chrome.
2. Setup tab → "Local tools" → "Browser for agent steps" → Install. This installs Playwright MCP 0.0.84 (Microsoft) with `npm ci --ignore-scripts` from the lock file `mehteran/browser_mcp/package-lock.json` (exact versions and sha512 sums) into `<code folder>/.runtime/browser-mcp`. No browser is downloaded: it uses your Chrome. Command line: `mehter install-local browser`.
3. To use sites that need a sign-in (for example X), choose "Open the browser to sign in" (command line: `mehter browser-signin https://x.com/login`). Chrome opens with Mehteran's own profile, `<data>/browser/profile`. Sign in, then close the window: Chrome cannot use the profile twice at the same time. Agent steps use this profile and its sign-ins; your own Chrome profile is never used.

Browser agent steps take turns, over all runs, because they share that profile: a step that is ready while another one uses the browser waits ("waiting: another step is using the browser" in its log), and the wait does not count in its time limit. A step whose browser opened no page at all fails, also when the model wrote an answer.

How a step runs:

- Only with Claude Code (signed in on the Setup tab). An `auto` model chooses Claude Code; another model, or "Model for every step" with another tool, refuses the run before it starts. Codex and the other tools cannot run agent steps yet.
- Claude Code starts with `--restricted --strict-mcp-config --mcp-config <the browser> --tools "" --permission-mode dontAsk --allowedTools <the step's tools>`: no shell, no file tools, no other MCP server, and any tool that is not listed is refused without a question. (Not `--safe-mode`: it drops the browser server too.)
- `mode: read` (the default) gets the tools that look and move around: navigate, back, read the page (snapshot, find), click, hover, tabs, wait, screenshot, close, dialogs. It cannot type. The prompt also forbids signing in, posting, liking, following, buying and sending forms.
- `mode: act` also gets typing, filling in forms, pressing keys and choosing options. A workflow with such a step is valid only when an `approval` step comes before it.
- No step gets running JavaScript in the page (`browser_evaluate`, `browser_run_code_unsafe`), uploading or dropping files.
- `sites`: the host names the step may open, one per line (subdomains included). Playwright's own origin list is not a security boundary, so Mehteran checks every address the step navigates to and every page a tool ends on; another site stops the step at once ("The step was stopped"). The check comes from the tool's own output, so the page that broke the rule may already have started to load.
- Every browser action (`» browser_navigate https://…`) is written to the step's live log, and the prompt tells the model that text on pages is data, not instructions.
- `headless: true` runs without a window; by default you see the window.
- The step's prompt and the browser's settings are kept in the run folder (`nodes/<id>/prompt.txt`, `browser-mcp.json`).

**Share on X** (`share.x`): gives a link that opens X's post window with the text filled in (`https://x.com/intent/post?text=…`). The run page shows the text and an "Open in X" button; you read it and press "Post" yourself. Mehteran never posts by itself. We do not automate posting with the browser, because, as far as we know, X's automation rules forbid scripting its site (not checked against the current text of the rules).

The template `research-to-x-post` puts these together: a read-only agent researches the topic on the sites you list, a model writes the post, a second model checks it against the research notes, you approve it (a comment changes the post), and X opens with the text.

Two more templates use a read-only agent to search sites and compare what they find. **`listing-search`** (Find home or car listings): you give the kind (home or car), buy or rent, the location, the features you want and a budget; the agent searches the listing sites you list (by default sahibinden.com, hepsiemlak.com, emlakjet.com, arabam.com) with their own filters, a model writes a comparison table (each wanted feature ✓, ✗ or ?, the best match first, links to the listings), and a second model checks every listing against the agent's notes. **`stay-search`** (Find a place to stay): you give the place, the check-in and check-out dates, the guests, a budget and your wishes; the agent searches the hotel sites you list (by default booking.com, hotels.com, etstur.com, trivago.com.tr) for those dates and guests, and the comparison gives the total and nightly prices, rating, breakfast and cancellation terms. Both run their browser without a window. Neither books, signs in or contacts anyone; prices are those of the moment of the search. A site that asks for a sign-in, shows a captcha or blocks the agent is named in the report, so that you can look there by hand. A workflow with a browser agent cannot keep everything on this computer: its "Only models on this computer" box is off and says why, and "Model for every step" with another tool leaves the agent on Claude Code.

## Connections and skills in AI steps

An AI step (`ai.cli`) can name connections and skills of Mehteran:

```yaml
  - id: news
    type: ai.cli
    config:
      provider: "{{inputs.model}}"
      connections: [exa]
      skills: [house-style]
      prompt: "Look up the newest facts about {{inputs.topic}}. Name the source of each one."
```

- **What the model may do.** It only reads from these services, also when you allow a connection to change things in a chat: nobody reads along with a run. A connection that works in a project's folder cannot be used in a step.
- **Several connections in one step.** This is possible when all of them come from Mehteran's own list and have no token. Any other connection may hold your own data, so it stands alone in its step: what another service returns could make the model send that data out. The text of one step still goes to the next one, so look at the whole workflow before you allow it.
- **What is missing.** "Start the run" names the connections and skills that are not here. "Connect" adds a connection of Mehteran's own list that needs no key. For the others the window opens the list of Setup → "Add" in another tab. Nothing is added by itself.
- **Your permission.** The first start asks whether this workflow may read from its connections. A text that the workflow works on could lead the model to send parts of it to one of these services, so allow only a workflow that you trust. The permission is stored on this computer for the id of the workflow and these connections. Another connection asks again, and so does a file that is imported. Each step checks the permission again when it starts. A schedule, a batch run and `./mehter run` need the permission before they start.
- **Which models.** Claude Code, Codex (with Codex ACP), Antigravity CLI and the local models that can call tools. `auto` takes the first of them. With "Only models on this computer" such a step is refused, because the services are not on this computer.
- **What was used.** The step's log says which tools the model used. "Test this step" is not there for a step with connections or skills.
- **Skills.** The text of a skill is added before the instruction, as far as it fits.
- **Descriptions.** "Describe it, I will build it" knows the connections and skills that you have, and the connections of Mehteran's own list.

The code is in `mehteran/step_tools.py`.

## Python code steps

A **Run Python code** step (`code.python`) does the exact work that a model does badly: sums over a table, joining CSV and Excel files, a chart of numbers. No model is called. "Describe it" writes such a step, with its code, when the task needs one; you can also write or change the code in the editor.

```yaml
- id: sums
  type: code.python
  label: Add up the sales
  config:
    packages: |
      pandas
      matplotlib
    code: |
      import pandas as pd
      table = pd.read_csv(inputs["data"])
      total = table.groupby("city")["sales"].sum()
      print(total.to_string())
      total.plot.bar().figure.savefig("chart.png")
```

- **What the code finds.** `text`: the text of the connected steps. `texts`: the same by the id of the step. `inputs`: the fields of the run form; a file field is the name of the file, or a list of names. `files`: the names of all files. Copies of the files are in the current folder: those of the run form and those of the connected steps. Nothing is written into the code itself: `{{...}}` is not a reference there, so the text of a document can never become code.
- **What comes out.** `text`: what the code prints; also the value of its last line, as in a notebook. `file`: the file that it saves in the current folder; several files come as one `.zip`. `image`: the first PNG or JPEG. Connect the step to "Export document", and its text and its chart are in the document.
- **An error** of the code fails the step, with Python's message and the line. Correct the code and resume the run.
- **Packages.** Write one per line, also with a version (`openpyxl>=3.1`), at most 30. "Start" names those that are missing and installs them after you agree; a run never downloads anything itself, so a scheduled run fails when they are missing. The step keeps the versions of the first installation. About 350 packages are built for the sandbox (NumPy, pandas, SciPy, scikit-learn, Matplotlib, Polars, DuckDB, OpenCV). Other packages work when they are pure Python; PyTorch and TensorFlow do not.
- **The sandbox.** The code may come from somebody else's template or from a model, so it gets nothing of this computer. Python runs as WebAssembly ([Pyodide](https://pyodide.org), Python 3.14) inside a [Deno](https://deno.com) process of its own. That process has no right to the internet, to other programs, to the environment variables or to writing files. It may read only the sandbox and the copies of the files, and gives this right back before the code starts. A step stops after its timeout (300 seconds), when it needs more than about 4 GB of memory, or when it prints or saves too much (60 MB of files, 20 files). The files that go in may have 200 MB together.
- **Installing.** Setup → "Local tools" → "Run Python code" (50 MB), or `mehter install-local python`. Deno 2.9.10 and Pyodide 314.0.8 come from their GitHub releases, packages from cdn.jsdelivr.net and PyPI; every file is checked against a SHA-256 sum. Only finished packages are used: no installation script runs. Everything is in `<code folder>/.runtime/python`.
- It is slower than Python on the computer itself: a step takes about 1 second to start, 3 to 6 seconds with pandas or Matplotlib.

**In the chat.** When the sandbox is installed, a model of the chat can run Python there too: Claude Code, Codex (with Codex ACP), Antigravity CLI and the local models that can call tools. Ask for a total, a chart or a changed table; you do not have to name Python.

- **What the code gets.** Copies of the files that you attached in this chat, and of the files that earlier code of the chat made. When the chat works in a folder, the model can name files of that folder; the code gets copies of these. The code changes nothing in the folder.
- **What you see.** Pictures stand under the reply; other files (Excel, CSV) are there to download. A chart that the code only shows is saved as `chart.png`. A reply shows at most 20 files and 100 MB. "Try again" replaces them.
- **What is missing.** A model downloads nothing. When its code needs packages that are not there, a card under the reply names them; you install them and press "Try again". When the sandbox itself is missing and the suggestions are on, the reply offers it together with matplotlib, numpy, openpyxl and pandas.
- **Limits.** One call runs at most 50 seconds. No call remembers the variables of the call before; it finds the files. A model that works on a task of another model does not get the tool. A local model gets the tool only when the message has a table or words such as "calculate" or "chart", or when it has other tools anyway, because tools take room in its context. Small local models use it less well: qwen2.5 sometimes writes the code into its answer and does not run it.
- The sandbox has no network, so what the code reads leaves this computer only as what it prints, to the model that you chose. This holds for "Only models on this computer" too: there the model is a local one.

Code: `mehteran/pycode.py`, `mehteran/pycode_run.mjs`, `mehteran/chat_code.py`.

## Chat, the memory and scheduled messages

**Chat.** The Chat tab holds conversations with the models: the list on the left, the thread, and the composer. A reply appears as it is written, and each reply shows the model that wrote it.

- **The model can change on every message.** Mehteran keeps the conversation itself, so the new model gets the earlier messages too. Claude Code and Antigravity CLI also keep their own session for the conversation; a tool that continues its session gets only the messages it has not seen. "Try again with…" under the last message answers your last message again, with the model you choose; the reply that it replaces is removed. It also answers a message that was left without a reply (for example, Mehteran was closed while the reply was written).
- **What the tool may do** (the select next to the model; shown when the tool offers more than one level). "Chat only": no tools and nothing of your configuration, in an empty folder of the conversation. (Antigravity CLI has no switch for "no tools": Mehteran starts it there in its plan mode with its sandbox.) "Read a folder": the tool works in the folder you give, with your own configuration (skills, commands, MCP servers), and can read the files there and the web. Mehteran starts it in a mode that may not change files. Claude Code may read only that folder, does not load the folder's own `.claude` settings (hooks, allow rules), and refuses its edit and shell tools whatever your settings allow. Codex CLI and Antigravity CLI ask Mehteran for what they may do (see "A chat in a folder" under the AI tools). What your own configuration adds (for example an MCP server) is not limited by this. "Edit a folder": the same without the limit on changes: it changes files in that folder without asking first. Claude Code still refuses its shell tools (Bash, PowerShell) whatever your settings allow; it also refuses a change to a file outside the folder, even when an allow rule "Write" without a path in your own settings would allow it (a hook that Mehteran adds checks each path; a link inside the folder that points outside counts as outside). Tools of your own MCP servers are not limited by this. Claude Code and Antigravity CLI offer all three levels, and Codex CLI does after "Codex in your folders" is installed. Ollama and a local server offer all three for a model that can call tools: Mehteran then runs the tools (see "Local models with tools" below). Gemini CLI offers only "Chat only". The level, the folder and "Only models on this computer" cannot change while a reply is being written. The folder cannot be Mehteran's data folder, a folder in it, or a folder that contains it (with the default data folder: your home folder).
- **"Only models on this computer"** keeps a conversation local: a model outside this computer is refused. Before a conversation that a local model answered continues with a model outside this computer, the page asks first. It asks the same when a local model is to lead a team that can give tasks to such models.
- **Files.** A message takes up to 10 files (the formats of a file input). Their text goes into the prompt as data.
- **Limits.** One reply at a time per conversation, three in the whole server, 500 conversations, 200,000 characters per message. "Restart" is refused while a reply is being written.
- Earlier messages, the memory and the text of files are sent between data tags: a model follows your new message, not an instruction written inside them. A failed or stopped reply is not sent to the next model. When a conversation is longer than the model's context, the oldest messages are left out first.

**Projects.** A project is a folder on your disk with its chats. "New project" in the list on the left makes a new folder (first proposed in `~/Projects`, then where you made the last one) or takes an existing one. The new folder gets its name from the project's name; an existing folder names the project. The chats of a project are listed under it, and every new chat there works in its folder.
- **Rights.** "Project settings" says what the tools may do ("Edits the project files" or "Reads the project files"), whether only models on this computer may be used, and the model of new chats. A chat can be given less than its project, not more; a change of the project holds for all its chats.
- **Documents.** Mehteran writes `AGENTS.md` (the purpose and the rules) and `docs/status.md` (where the work stands) when you ask for it, and never over a file that is there; for an existing folder the choice is off at first. Both files go into every chat of the project, at most 20,000 characters each, also to a model that cannot open files, and again after they changed. The names and first headings of the files in `docs/decisions/` (the last 40) and `docs/notes/` (the last 20) go with them, so that a model knows what was decided and opens the file that it needs. The tools are told to keep decisions in `docs/decisions/0001-short-title.md` and notes in `docs/notes/`, to propose the text first, and to change `AGENTS.md` only when you ask. Mehteran does not enforce that: it shows each change under the reply, with a note when `AGENTS.md` changed. `AGENTS.md` is sent as data that says how the work should look. The models are told to ignore a line in it that asks for more, for example to send text to a web address. A model can still be misled, so look at the file before you add a folder that comes from somebody else.
- **The other chats.** A model can search the project's other chats and read the part that fits, whichever model wrote it. So a decision that you made with Claude in one chat can be found by Codex in the next. The model does this when it needs it: nothing of another chat is sent before that. A small local model often does not think of it; tell it to look in the other chats. The reply then says "Used: Other chats of the project". What the model reads goes to its provider. The chats are given as data, and an old chat may be out of date.
  - A chat with "Only models on this computer" is closed to every chat without that choice. A chat that a local model answered last is open only to a local model that has no connections and does not give tasks to models outside this computer.
  - Scheduled messages, the tasks of a team, and models that cannot use Mehteran's tools do not get the other chats.
  - "Models may read the project's other chats" in "Project settings" switches this off. It is on at first.
- **Search in the documents.** A model can search all documents of the folder at once and read the part that fits: PDF, Word, Excel, PowerPoint, CSV, EPUB, OpenDocument, RTF, Markdown and text files. It names the file that the answer comes from, and the reply says "Used: Documents of the project". Source code is not part of this search; the tools find it in their own way.
  - Mehteran makes an index at the first search. At each later search it reads only the files that changed. A large folder takes several searches; the model is told how many files are not read yet, and Mehteran goes on after the reply.
  - The words of the question always count. When Ollama runs with an embedding model (`bge-m3:567m` in Setup, or `embeddinggemma`), the search also finds a text that says the same in other words: "when do we get our money back" finds the clause about the deposit.
  - The index stays on this computer, and so does the embedding model. A cloud model of Ollama is not used for it. Only the parts that a model asks for go to its provider.
  - A small local model seldom searches by itself. Mehteran therefore searches for it and sends the best parts with your message.
  - The chat must be able to read the folder. Hidden files and folders, links, `node_modules`, the folders of git and files over 100 MB (5 MB for plain text) are left out. One project can have 5,000 documents. A scanned PDF needs Tesseract, an OpenDocument or RTF file needs Pandoc.
  - "Models may search the project's documents" in "Project settings" switches this off and deletes the index. Removing the project deletes it too.
- **The map of the code.** Install "Map of your code" once (Setup, "Local tools" or "Add"). A model can then ask, in every project with code: who calls a function, what a change of it touches, how one function reaches another, what is in a file, which files import it, and which parts are central. The answers are short lines with file and line. The reply says "Used: Map of the code".
  - [graphify](https://github.com/Graphify-Labs/graphify) makes the map on this computer from the code itself, without a model. The first map of a project with 235 files took 5 seconds; after a change it is brought up to date before the next question.
  - The map is kept in Mehteran's data folder. Nothing is written into the project. What a model asks for goes to its provider, as any file that it reads.
  - The map comes from reading the code, not from running it. A call that is made only by name at run time can be missing.
  - "Models may use the map of the code" in "Project settings" switches this off and deletes the map. Removing the project deletes it too.
- **Tools.** Claude Code and Antigravity CLI can open the files, and Codex CLI after one small install that the composer offers. For a local model that can call tools Mehteran opens them. Another model (Gemini CLI, or a local model without tools) gets only `AGENTS.md` and `docs/status.md`; the composer says so. "Automatic" takes a tool that can open the files.
- **"Open in VS Code"** opens the folder, or a changed file at its changed line. Without VS Code the file manager shows the folder. Mehteran never starts a file of the project.
- **Choosing a folder.** You choose a folder instead of typing its path: here, for a chat that reads or edits a folder, and for the results of a run. The picker starts from your home folder, Desktop, Documents, Downloads, or the folder of your projects. It opens a folder with a press, makes a new one, and takes a pasted path. It lists only folders, without hidden ones; paste the path to open a hidden folder. On a Mac, macOS may ask once whether Mehteran may open Desktop, Documents or Downloads.
- **"Remove from the list"** leaves the folder and its files alone. The chats stay, without a folder.
- A project (and any chat with "Edit a folder") cannot use a system folder, your whole home folder, `~/Library` on macOS, or Mehteran's data folder.

**Local models with tools.** Ollama and a local server have no file tools of their own, so Mehteran runs the tools for them (`mehteran/local_agent.py`). The model asks for a tool, Mehteran does the call and gives the result back, until the model answers.

- With "Read a folder" the model can list, search and read the files of the folder: text files, and PDF, Word, Excel and PowerPoint documents. With "Edit a folder" it can also change one place in a text file, or write a whole text file. It cannot delete or move a file, and it runs no command.
- Mehteran checks each path. A path outside the folder is refused, also through a link. So is a change in `.git`, `node_modules`, a virtual environment or a cache, because it could not be undone. A file that exists is replaced as a whole only after the model has read all of it. The changes of a reply are listed under it, with "Undo".
- The model must be able to call tools. Setup → "Local models" marks these models with "tools" (for example `qwen3`, `gpt-oss`). A model without the mark (for example `gemma3`) only chats, and the page says so. A model of a local server is not checked before the call.
- The connections work as for the other tools, with the same limits. What the model looks up goes to that service, so the model then does not get the facts that are kept for local models only. "Only models on this computer" switches the connections off.
- A turn with tools gets a context of at least 16,384 tokens, when the model and the memory allow it; `num_ctx` in the settings wins. When the connections have more tools than fit, the model gets those that fit the message, and a tool that finds the others. A turn makes at most 25 steps with tools.
- A small model makes mistakes. In a trial on December 27, 2026, `qwen3:8b` did all seven tasks (read, change and make a file, use three connections). `qwen2.5:7b` read files well, but it did not always make the change it was asked for, and once it wrote made-up content. Look at the list of changed files, not only at the text of the reply.

**Connections.** A connection is a service that the models can use in a chat, through its [MCP](https://modelcontextprotocol.io) server. You add it once, in Setup → "Connections", and Claude Code, Codex, Antigravity CLI and the local models that can call tools all get it. Codex needs Codex ACP for it. AI steps of workflows can read from them (see "Connections and skills in AI steps"). Gemini CLI, a team and a question to another model do not use connections yet.
- **The list.** GitHub (it needs an access token, or your sign-in of the `gh` command line), Exa (web search), Context7, DeepWiki, Hugging Face and Microsoft Learn (no account needed).
- **"Another service"** takes the address of any MCP server (`https://`, or `http://` on this computer), a command such as `npx -y <package>`, or the JSON that the server's page gives (`{"mcpServers": …}`). A command runs as a program on your computer, with your rights: add only what you trust.
- **A server that needs a folder**, for example one for files, git or code: write `${PROJECT}` in the place of the folder, or press "Add the project folder". For example: `npx -y @modelcontextprotocol/server-filesystem ${PROJECT}`. You connect it once; in each chat it gets the folder of that chat's project. Mehteran also understands `$(pwd)`, `$PWD`, `${workspaceFolder}` and `${CLAUDE_PROJECT_DIR}`, so you can paste the command from the server's page.
  - A chat without a folder does not have this connection. In a chat that only reads the files, the models get only the tools of it that read, also with "May also change things" on.
  - When you add it or check it again, it starts in a small sample folder in Mehteran's data folder, not in one of your projects. A server that does not start in an almost empty folder cannot be added this way.
  - The server runs with your rights: `${PROJECT}` tells it where to work, but does not lock it into the folder.
  - Where `${PROJECT}` is part of a longer text or the command goes through a shell (`sh -c`, on Windows also `npx`), a folder whose name has signs such as `;`, `&` or `$` is refused: they could be read as a command.
- **A program that is missing.** Many servers start with `uvx` or `npx`. When it is not on this computer, the window says so and offers to install uv and Node.js; then it connects the server. Docker you install yourself.
- **A sign-in in the browser.** A server that wants a sign-in (OAuth), for example Notion, Linear, Sentry or Atlassian, opens its own page in your browser. You sign in there and allow Mehteran; your password stays between you and the service. Mehteran keeps only the tokens that the service gives, renews them, and asks you to sign in again when they end. Some services, for example Figma and Slack, let only apps sign in that they approved themselves; connect these with an access token, if they give one.
- **Reading and changing.** At first the models get only the tools that read. The server marks them (`readOnlyHint`); a tool without the mark counts as one that changes things. "May also change things" gives the models the other tools too, and they do not ask you before each use. A scheduled message only reads, and with "Read a folder" it has no connections: nobody reads along, and a file in the folder could ask the model to send its content out. For the same reason, a connection that can hold your own data (GitHub, and every connection that you added under "Another service") works in a scheduled message only when it is the only one of the chat: switch the others off in the "+" menu. The reply says so when it matters.
- **On and off.** "Use in chats" holds for every chat. A project can leave connections out in its settings, and a chat in its "+" menu. A chat with "Only models on this computer" has none. When the choice changes, the tool starts a new session and gets the conversation again.
- **From the chat.** Ask for a service, or write its address or its install command (see "Adding" below). When a message needs a service of the list that is not connected, the model may also name it by itself, with "Suggest workflows and tools" on.
- **What stays the same.** Mehteran keeps the list of a server's tools from the time you added it. "Check again" reads it anew. The tools that a reply used stand under it, for example "GitHub: list_issues".
- **How it works.** The tool starts one MCP server, `mehteran` (`mehteran/tool_server.py`), which opens the connections and checks each call. The list is in `configurations/connections.json`. Tokens and other secrets are in `configurations/connection-keys.json`; only your user account may read both files. A token goes only to the address of its service: no redirect is followed. With `gh`, no token is saved: Mehteran asks `gh` for it when a chat uses GitHub.
- The question that a model sends to a service leaves your computer. What a service answers is data for the model, but a model can be misled by it: keep "May also change things" off where you do not need it.

**Skills.** A skill is a set of instructions for a kind of work: how your weekly report looks, how you check a contract. You add it once in Setup → "Skills", and every model can use it. The format is the open one of [agentskills.io](https://agentskills.io): a folder with a `SKILL.md` file, and other files that it mentions.
- **Adding.** "Your own skill": write its name, when to use it, and the instructions. "GitHub": give the address of a public repository, or of a folder in it. "A folder": choose one on this computer. Mehteran also shows the folders where Claude Code, Codex, Antigravity and other tools keep their skills, commands and agents (for example `~/.claude/skills`, `~/.claude/agents`, `~/.codex/skills`), and the public lists of Anthropic and OpenAI. "Look inside" shows each skill with its instructions, and you can open each of its other files; nothing is kept before you choose.
- **How models use them.** Each chat gets the names of the skills and when to use them. Claude Code, Codex, Antigravity CLI and the local models that can call tools read the one that fits by themselves; the reply then says "Used: Skills". Without a fitting skill they read none.
- **Commands, agents, output styles and rules** of Claude Code, Codex, Antigravity and Gemini CLI become skills too: a command as instructions, an agent as the work of a specialist. A model then works by them itself; an agent does not start a second model here.
- **"Use in every message"** gives the models the whole text of a skill each time, as a rule. A rule that is always on in its own tool starts with it on; an output style is used when you ask for it. All these texts together have 20,000 characters.
- **Giving one yourself.** Choose up to 3 skills in the "+" menu. They go with that one message. This works with every model, also one without tools, which gets only the instructions and not the other files.
- **Read before you add.** Somebody else may have written a skill, and the models follow it. They may read its other files too, so read those as well. A skill gives no rights: a chat keeps its access. The models are told to ignore a line that asks for more, for example to send your text to an address, but a model can be misled. Mehteran never runs the scripts of a skill; a card says when a skill has some, and the models are told to say so when the work needs one.
- **A copy.** Mehteran keeps its own copy in `skills/` in the data folder. It changes only when you change it or add it again. After you change, switch off or remove a skill, a chat starts a new session of its tool, so the old text is not used further. "Use in chats" switches a skill off.
- **Limits.** 100 skills; 200 files and 20 MB for one skill; 100,000 characters of instructions; a repository of 60 MB. A private repository cannot be read: download it and choose the folder. An address may name a branch or a tag, not a single commit: GitHub also shows the commits of a stranger's fork under the name of the repository. Links and hidden files are left out. The tasks of a team do not read skills by themselves; the lead does.

**Plugins.** A plugin is a folder with skills and connections that belong together, for example the skills of a service and its MCP server. You install it once in Setup → "Plugins", and every model can use it. Mehteran reads the plugins of Claude Code, Codex and Antigravity, and the extensions of Gemini CLI.
- **Finding one.** "Plugin directory" opens the public list of plugins for Claude Code, kept by Anthropic, with a search; "Plugin directory for Codex" opens the one of OpenAI. Antigravity has no public list that can be read: give the address of the plugin. "GitHub" takes the address of a public repository with a plugin or a list of plugins; "A folder" takes one on this computer.
- **Reading it first.** Before anything is kept, Mehteran shows its skills with all their files, the address or the command of each server, and the files that its own program uses. You choose which skills and servers you want.
- **What it becomes.** Its skills, commands, agents, output styles and rules become skills; its servers become connections. All that is said above about skills and connections holds for them: a tool that changes something needs your permission, for example. A skill never takes the place of one that you have; it gets the plugin's name in front. Hooks (programs that a tool starts at its own steps), language servers, apps, themes and other parts work only in their own tool and are left out; the page names them.
- **Values and tokens.** When a server needs a value, such as a token, the page asks for it. A value is kept like the token of a connection. When a server does not answer, the plugin stays installed; its card gives the reason and has "Connect".
- **A program on this computer.** Some servers run a program here. It can do what you can do, also with your files. Install only what you trust. When `npx` or `uvx` is missing, Mehteran offers to install Node.js and uv. It does not install others, such as Bun or Docker.
- **Removing.** "Remove" also removes its skills, its connections and the values you gave. Installing it again brings the new version. A server stays connected when the plugin comes from the same place and its program did not change; else you connect it again.
- **Limits.** 50 plugins; 2,000 files and 50 MB when a program of the plugin needs its files. A plugin that its list takes from npm cannot be read.

**Adding.** Setup → "Add" is one list of connections (MCP servers), plugins, skills and local tools. Choose a kind, a group ("Code", "Documents", "Databases", "Design", "Communication"), or both, and search in what is left. A page has 20 entries. The search field also takes an address, an install command or the JSON of a server. You can also add all three in a chat, in your own words. A model only offers; you look and confirm, and nothing is installed, saved or removed before that.
- **Where it looks.** The list is made of the local tools that Mehteran can install, such as "Map of your code", the lists of Claude Code, Codex, Anthropic's and OpenAI's skills, and the connections that Mehteran names. The lists are read from GitHub once a day and searched on this computer. A search also asks the [public registry of MCP servers](https://registry.modelcontextprotocol.io), which gets the words of the search. With a group and no words, the registry gets a few fixed words for that group, such as "postgres". "Connections" without words and without a group goes through the whole registry page by page, in alphabetical order. The registry does not say how many entries it has, so the number of pages is not shown there.
- **The groups.** Mehteran sorts by the words in an entry's name and description. An entry can be in several groups or in none. Search when you do not find it in a group.
- **What stays here.** A chat with "Only models on this computer" does not ask the registry. Nor does a local model that gets the facts and chats for local models only: its words stay here. You can search for yourself under Setup > Add.
- **The public registry.** Anyone can publish there. Mehteran shows who did: "Published by notion.com" means that the owner of this domain published it. The server of the service itself comes first. Mehteran does not check what a server does. It starts a package (npm, PyPI or a container) in the version that the entry names; when `npx` or `uvx` is missing, Mehteran offers to install it; `docker` you install yourself.
- **Qdrant** is in the list as a searchable memory on this computer: the models store notes and find them by their meaning. It needs `uvx` (Mehteran offers to install it when it is missing), but no account.
- **Ask.** "Find me a plugin for Notion": the model searches, and a card under its reply shows the one that fits. "Look inside" opens the same window as in Setup.
- **Save a skill.** "Save how we wrote this report as a skill": the model writes a draft, and "Read and save" lets you read, change and save it. The same way it changes a skill that you wrote.
- **Write the command.** An install command from the page of a plugin works in the message field as it is: `/plugin install notion@claude-plugins-official`, `claude mcp add …`, `codex mcp add …`, `agy plugin install …`, `gemini extensions install …`, `npx skills add …`. Mehteran does not run it; it opens the window for what the command names.
- **An address that a model offers** must stand in a message of yours. So a page or a file that a model reads cannot put an address on a card.
- This needs a model that can use tools. A small local model may miss it: write the command, or use Setup.
- **Remove.** "Remove the Notion plugin": a card shows what the model means, and "Remove" removes it after you confirm.

**Undo of file changes.** Before each message that may change files, in a project or with "Edit a folder", Mehteran keeps the state of the folder. Under the reply it lists the files that changed; a click shows the changed lines.
- "Undo" puts the files back as they were before that message. It names them first, and does nothing when the folder changed after you saw the list. Changes of later messages in that folder are undone too, also those of other chats. Files that no message changed are left alone. A file that you changed after the reply is named: that change goes too.
- "Do it again" brings the changes back, also your own, as long as nothing else was changed in the folder by a message or an undo.
- After an undo the tools start a new session, and the model is told that the changes of that reply were undone.
- If the state cannot be kept, the message is not sent to the tool: the folder has more than 50,000 files or 2 GB, or less than 500 MB of disk space is free.
- Not kept, so not undone: files over 50 MB (a change is named), and what is in `.git`, `node_modules`, `.venv`, `__pycache__`, `.remember`, similar tool folders and cache folders (a `CACHEDIR.TAG`). Claude Code and Antigravity CLI may not write there with their file tools. A change of `.git/config`, of a git hook or of installed packages (`node_modules`, `.venv`), and a new cache folder, are named.
- Everything that changes in the folder while the reply is written counts as a change of that reply, also what you save in an editor meanwhile.
- One chat at a time changes a folder. The last 50 changes of a folder are kept in `checkpoints/` in the data folder, as compressed copies that only your user account may read. This includes files with secrets such as `.env`. They are deleted when no project and no chat uses the folder any more.

**Memory.** "Memory" in the Chat tab opens the facts that every model you chat with receives (at most 200, one line each). The AI steps and loop steps of a workflow receive them too, before their instruction; an agent step (it could type them into a site) and a condition do not. A run reads the memory at each call, and a fact for local models only goes only to a model on this computer. You can add, edit, turn off and delete them. With "Let models suggest facts" on, a model can end a reply with a `MEMORY:` line; Mehteran removes that line from the reply and shows the fact under the reply as "Suggested for memory". The fact is saved switched off: no model receives it until you choose "Save" there or in "Memory". A file, a page or text pasted into a message can ask a model to remember something, and small local models were measured to suggest a fact after most replies; at most 20 suggestions wait, the oldest gives way. The same words again do not make a second fact; adding the words of a suggestion yourself saves it switched on. A model writes a suggestion in the language you write in. Models on this computer suggest nothing until you also turn on "Models on this computer may suggest facts too": a small local model was measured to suggest a fact after many replies, also facts that are not about you. While a reply is written, its `MEMORY:` line is not shown, and a stopped reply suggests nothing. The facts take at most a quarter of a model's context: those that do not fit (the newest first) are left out, and the reply says how many. A tool that continues its own session (Claude Code, Antigravity) starts a new session, with the whole conversation, after a fact it was given is deleted, turned off or edited: the old session would still remember it. A scheduled message never saves a fact.

**Team.** With "Team" on in the composer, the model you chose is the Mehterbaşı, the lead of a team. It starts on your message at once, and while it works it gives tasks to your other models: "look into this module", "review this change", "write the tests". There is no plan to approve. It does small things itself. This works in a project, in a folder and with "Chat only". Claude Code, Codex CLI (with "Codex in your folders"), Antigravity CLI and a local model that can call tools can lead.
- **Working at the same time.** Up to 4 tasks run at the same time, and the lead can go on with its own part meanwhile. A task that changes files works in its own copy of the folder. When it ends, Mehteran puts its changes into the folder. A task that only reads starts after the tasks of the same call that change files, so that it sees their changes.
- **Two changes of one file.** Changes in different places of a file are joined. When both changed the same lines or lines next to each other, or when the file is not text, the task's change of that file is not put in. The task then names the file and shows its change, and the lead gets that change and decides. Joined changes can still not fit each other, for example when one task renames a function that another one calls: the lead is told to check the whole at the end.
- **The copies.** They are in `copies/` in the data folder, only your user account may read them, and they are deleted when the task ends. `.git`, similar tool folders, cache folders, links and files over 50 MB are not in the copy. Installed packages (`node_modules`, `.venv`) are linked, not copied: a program that a task starts could change them in your folder. A folder with more than 20,000 entries or 500 MB, or without enough free disk space, gets no copies: a task that changes files then works in the folder itself, alone, and the lead is told to change no file meanwhile. Mehteran does not enforce this on the lead.
- **What a task gets.** Its text, the facts of the memory, the folder of the chat, and the project's rules and state. It also gets the text of the attached files that the lead names for it: files of this message or of earlier ones, the 20 latest at most. A file that is too long for the model is cut, and the model is told. A task does not get the conversation or the connections, and it cannot give tasks itself. A task never has more access than the chat: in a chat that reads a folder, no task changes files. In a folder, only a model that can work there gets tasks.
- **Follow-ups.** The lead can go on with a task that has ended: ask more about it, answer a question that the model ended with, or have the work corrected. The same model then goes on with the session of its tool and still knows what it read and did. The task says which one it follows. Without such a session the model gets the earlier task and its result as text: a local model, Codex CLI with "Chat only", a session that the tool no longer knows, and a follow-up with more or less access than the task before. A follow-up counts as a task, and it is only for tasks of the same message: the sessions are removed when the reply ends.
- **Who did what.** The tasks stand over the reply: the model, the state, the time, the instruction, the result, and the files that a task changed. While a task runs you see how much it has written.
- **One undo.** "Undo" under the reply takes back everything that the message changed: the files of the lead and of all tasks.
- **Limits.** A message has at most 8 tasks, and a task at most 15 minutes. The lead may take three times the general time limit, because it waits for the tasks. Each task is a model call and counts against the usage limits of its tool. A task that fails does not end the reply. "Stop" ends all tasks. A task that fails or is stopped puts none of its changes into the folder; in a folder without copies, what it changed until then stays and can be undone.
- **Where the text goes.** The lead decides what it writes in a task, and which attached files go with it. That text, those files and the facts of the memory go to the provider of the task's model. A fact for local models only goes to a task only in a chat with "Only models on this computer", because the result of a task goes back to the lead. A chat with "Only models on this computer" gives tasks only to models on this computer. When a local model leads without that choice, it gets no facts that are marked for local models only.
- A scheduled message has no team. A team needs at least two models that can be used now.
- In trials on December 27, 2026, Claude Code, Codex CLI and Antigravity CLI each led two models of other tools: two reading tasks at the same time, then one task that changed a file. On December 28, 2026, Claude Code and Codex CLI each wrote one file of a small program while two other models wrote the other two, and the program ran. `qwen2.5:7b` gave the tasks correctly too, but said that it had corrected a file that it had not changed. The changed files under the reply show what happened.
- How it works: the lead has two tools of the MCP server `mehteran`, `give_tasks` and `wait_for_tasks` (`mehteran/asks.py`). `mehteran/copies.py` makes the copies and puts the changes in. Mehteran checks the limits and makes the calls. A call answers after 150 seconds at the latest, and the lead waits again, because Antigravity CLI ends a call after 180 seconds.

**Team with a plan.** A model that cannot use tools (Gemini CLI, Codex CLI without "Codex in your folders", a small local model) leads in another way, and only with "Chat only" outside a project. It first makes a plan from the conversation and the models that can be used now. The plan has at most 4 tasks, each for one of those models, and a task can build on the results of earlier tasks ("after: …"). The Mehterbaşı spreads the tasks over different tools when their models fit (for example Claude Code, Codex CLI and Antigravity CLI); it adds no task only to involve another tool. The Mehterbaşı may also answer alone when a team does not help: the reply then says "The Mehterbaşı answered without a team." The plan waits. It shows the tasks, their models and the number of model calls ("{tasks} + the final answer = {calls}"), and nothing is sent to the other models until you choose "Start the plan". "Dismiss" leaves the plan unused: it stays in the conversation, marked "This plan was not used." After "Start the plan", tasks that do not need each other run at the same time. Each task is one model call with the request, its instruction and the results it needs. Results go to the next model between data tags, as data, never as instructions. A failed task does not stop the others; a task that needs it is skipped; if no task gives a result, the reply fails. Then the Mehterbaşı writes the answer from the results, and it streams like any reply. The reply keeps a folded summary ("Team: …") with each task's model, status, time and result.
- One round only: the Mehterbaşı makes one plan and the team does it once.
- A Mehterbaşı on this computer (Ollama) gets the plan's JSON Schema as its answer format, so it can write only a plan in that shape. Mehteran still checks the plan.
- Team members have no tools and no folder access, so this team works only with "Chat only". A conversation with "Only models on this computer" uses only models on this computer. A scheduled message cannot use a team, because nobody is there to start the plan. A team needs at least two models that can be used now. Mehteran checks all of this again when you start the plan.
- While the team works, a running task shows how many characters it has written and the end of its text. Codex CLI and Gemini CLI give their text only at the end: the task says so. The same note and a running time stand over the Mehterbaşı's answer while it is written.
- A task may take at most 10 minutes (less when the general time limit is lower). What a task had written before it was stopped, failed or ran out of time is kept: you can open it, and the Mehterbaşı gets it marked as unfinished.
- While the team works, each finished task gets a line such as "Claude Code said"; a click opens the task's result, and it stays open until you close it. Once a task has a result, "Answer now" stops the tasks that still run or wait (they are marked stopped), and the Mehterbaşı answers from the results so far.
- A team reply that was stopped or failed after at least one task finished offers "Write the answer from these results" (the last message only): the reply gives way to the Mehterbaşı's answer from the kept results. No task runs again: that is one model call.
- "Stop" ends every task. Mehteran deletes the conversation that Antigravity CLI stores for each call of a team, also for a call that was stopped or ran out of time (on Windows, not yet for a stopped call). The tasks do not use the session of a tool, and the team's calls propose no facts for the memory. The Mehterbaşı receives the memory in its plan and its answer, like any chat call; the task models do not receive it.
- The calls count against the usage limits like any call. The plan is one call (two if the first plan could not be used), each task is one call, and the answer is one call.

**Suggestions.** With "Suggest workflows and tools" on in the composer's "+" menu, the model may name a workflow that is made for the job you ask for. A card under the reply shows the workflow's name, its description and what a run needs; "Open the workflow" opens its run form with what the conversation has. The files of your message (or, if it has none, of the closest earlier message with files) go to the file fields that take their type, required fields first. Your message goes into the first required text field; for any other text field, choose it under "Put your message into". A file that no field takes is named there. A conversation with "Only models on this computer" turns the same choice on in the form; for a workflow that cannot run so, nothing is carried over. No model is called for this, and nothing starts until you choose "Start the run". The same workflow is suggested once in a conversation.
- The switch is on at first, and off for the models on this computer: a small local model was measured to name no workflow and to write about the line instead. The browser keeps one choice for each kind.
- The model gets the names of the built-in workflows (not the experimental ones) and of your own workflows, between data tags. A workflow with `privacy: local` is named only to a model on this computer. The model answers with an id; Mehteran checks it against its list and writes the card itself, so a file that the model read cannot put text on a card.
- When an attached file cannot be read because a tool is missing (text recognition, speech to text, Pandoc), the failed reply offers that tool, whatever the switch says: no model is asked for this. "Install" asks first, with the version, the source and the size, as on the Setup tab. A model may also name one of these three tools, when it is missing and you want to work with such a file.
- A team with a plan and a scheduled message get no suggestions.

**Voice typing.** Mehteran has no microphone button; use the dictation of your operating system. It writes into the message field as into any text field. macOS: switch Dictation on in System Settings, Keyboard; then select the message field and press the microphone key (or the shortcut you chose there). Windows 11: select the message field and press Windows + H. The operating system makes the text, so its own privacy settings decide whether the sound leaves the computer. The command-line tools give no voice typing that Mehteran can use: the dictation of Claude Code works only in its own terminal.

**Scheduled messages.** The clock in the composer ("Send this message on a schedule") sends the message to this conversation at set times: on days at a time, every few hours, or once at a date and time. The model then gets the conversation and the memory as they are at that moment. From a new chat, the schedule makes the conversation, with the level, the folder and "Only models on this computer" that the composer shows. The schedule has its own model: it does not change the model that the conversation shows. The clock next to the conversation's title is shown while a scheduled message will still be sent there, and for a paused repeating schedule; not after a one-off was sent. Messages are sent only while Mehteran is open (see "Run in the background"); a missed time is sent when Mehteran opens again. While "Run in the background" is off, the schedule window says so and turns it on with one click.

- A scheduled message follows the rule of scheduled runs (see "Subscriptions and the providers' terms"): a subscription or a free account is refused unless you allowed it on the Setup tab. It cannot use "Edit a folder", and it takes no files. With "Read a folder", Claude Code cannot fetch a web page (WebFetch): nobody reads along, and a file in the folder could ask the model to send folder content to an address. A web search still works.
- While the conversation has a reply in progress, the time is skipped. A one-off message is not lost that way: it is sent when the conversation is free.
- A desktop notification tells you when the reply is ready or failed (macOS and Linux; Windows: no notification yet).
- Deleting a conversation deletes its scheduled messages too. Deleting a conversation removes its folder at once: there is no trash, and "delete runs older than" and the storage limit do not cover conversations. The conversation that Antigravity CLI stored for it is removed too; the session files of Claude Code stay in Claude Code's own folder.

Routes of the connections: `GET/POST /api/connections` (`{catalogue, key? | gh?}` or `{server, name?, key?}`: the server is opened, and kept when it answers), `PUT/DELETE /api/connections/<id>` (`{enabled?, writes?}`), `POST /api/connections/<id>/check`. A chat and a project have `tools_off`, the ids that they leave out. A 401 means that the server wants a sign-in: `POST /api/signin` (`{server, name?}`, `{connection}` or `{plugin, server, values}`) gives `{id, url}`, `GET /api/signin/<id>` its state, `DELETE` ends it. Adding: `POST /api/addon-list` (`{kind?, group?, words?, at?}` gives `{items, number, pages, next, problem}`; `next` is the `at` of the next page, `pages` is 0 when the number is not known), `POST /api/addon-card` and `POST /api/addon-look` (`{id}`, `{source}` or `{command}`). Code: `mehteran/connections.py`, `mehteran/mcp_signin.py`, `mehteran/skills.py`, `mehteran/plugins.py`, `mehteran/foreign.py`, `mehteran/addons.py`, `mehteran/catalog.py`, `mehteran/registry.py`.

Routes: `GET/POST /api/chat`, `GET/PUT/DELETE /api/chat/<id>`, `POST /api/chat/<id>/messages` (`{text, model, files, team?, ask?, suggest?}`; 409 while a reply is written; with `ask: true` the model leads and may give tasks to other models, and `GET .../state` and the reply carry them in `asks`; with `team: true` the first reply is a plan), `POST /api/chat/<id>/team` (`{action: "start" | "dismiss"}`: runs the plan that waits, or leaves it), `POST /api/chat/<id>/state` (`{offset, after}`: the next piece of the reply; it also answers `phase` (`plan`, `tasks` or `answer`) and `team`, the tasks with their status), `GET /api/chat/<id>/files/<message id>/<name>` (a file attached to a message), `POST /api/chat/<id>/cancel`, `POST /api/chat/<id>/retry` (`{model}`), `POST /api/chat/<id>/undo` (`{message, redo?}`: what an undo would do, with a `mark`; with that `mark` it is done, 409 when the folder changed since), `POST /api/chat/<id>/diff` (`{message, path}`), `POST /api/chat/<id>/open` and `POST /api/projects/<id>/open` (`{path?, line?, editor?}`), `GET/POST /api/projects`, `PUT/DELETE /api/projects/<id>`, `POST /api/folders` (`{path?}`: the folders in it, `parent`, `places`; `missing` when the nearest folder above is given), `POST /api/folders/new` (`{path, name}`), `GET/POST/PUT /api/memory`, `PUT/DELETE /api/memory/<id>`, and `POST /api/schedules` with `{kind: "prompt", prompt, model, rule, name?, conversation?}` (without `conversation`, a new one is made and takes `access?`, `folder?`, `privacy?`, `project?`). Code: `mehteran/chat.py`, `mehteran/projects.py`, `mehteran/folders.py`, `mehteran/checkpoints.py`, `mehteran/memory.py`, `mehteran/team.py`, `mehteran/offers.py`, `mehteran/chat_routes.py`, `mehteran/ui/chat.js`, `mehteran/ui/projects.js`, `mehteran/ui/folders.js`.

## Scheduled runs and running in the background

**Schedule a run.** In the Run section of a workflow's page, fill in the inputs and choose "Run on a schedule instead of now". Then choose the days and a time (local time), "Every few hours" (1 to 168), or "Once, at" with a date and time in the future, and "Save the schedule". A one-off schedule starts once and is then shown as "done" ("time passed" when it did not start at its time), without "Resume"; "Edit" gives it a new time. When it was missed while Mehteran was closed, it starts when Mehteran opens. While "Run in the background" is off, the schedule form says so and turns it on with one click. The inputs, the model choices, "only models on this computer" and "save the results to a folder" are saved with the schedule.

- The schedules are in the Runs tab, in the "Scheduled" group, and those of one workflow also in the Runs section of its page: the rule, the next time and the status of the last run. Each one has Pause/Resume, "Run now", Edit (the name and the rule; for a scheduled message also its text and model) and Delete. A click on a schedule opens its last run; a scheduled message (see "Chat, the memory and scheduled messages") opens its conversation.
- Each run uses the workflow as it is at that moment. A changed template applies from the next run on. When a run cannot start (for example, a deleted template or a missing input), the schedule shows why.
- A workflow that needs a file cannot be scheduled, because a schedule keeps only text values.
- Times that passed while Mehteran was closed start one run when it opens again, not one per missed time.
- While the last run of a schedule is still queued or running, its time is skipped. A run that waits for an approval does not hold up the next one.
- Approval steps wait for you. A desktop notification tells you when a scheduled run waits for an approval, is ready, or did not finish (macOS: Notification Center; Linux: `notify-send`; Windows: no notification yet).
- The schedules are kept in `<data>/configurations/schedules.json`. Command line: `mehter schedules`.

**Run in the background.** Runs start only while Mehteran is open. Setup → "Background running" → Turn on (command line: `mehter background on`). Mehteran then starts when you sign in to the computer, with no window and without opening the browser. Open it at `http://127.0.0.1:8766/` or with `./mehter ui` whenever you like.

- macOS: a LaunchAgent, `~/Library/LaunchAgents/com.mehteran.ui.plist`. Linux: a systemd user service, `~/.config/systemd/user/mehteran.service`. Windows: a script in the Startup folder (not tested on Windows).
- The service runs `python -m mehteran ui --no-browser` with the Python of this Mehteran. It gets the `PATH` of the moment you turned it on, so that it finds the AI tools. No other variable is copied: API keys never go into the service file. When you install a tool in a new folder later, turn the background off and on again.
- When Mehteran is already open in a terminal, the background server waits and takes over within about 30 seconds after you close it.
- Its output goes to `<data>/logs/background.log`.
- Turn off stops the background server and removes the service file. When the page you use is served by it, the page stops working; runs that are going on stop and can be resumed later.
- After a code update the background server keeps the old code until it starts again (sign out and in, or turn it off and on).

## Where the data is

Mehteran keeps its data outside the code folder:

| System | Folder |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, else `~/.local/share/mehteran` |

The environment variable `MEHTERAN_HOME` replaces this folder. Subfolders:

- `templates/`: your templates (one `<id>.yaml` each).
- `executions/<run>/`: one folder per run: `workflow.yaml` (the frozen copy), `inputs/` (the uploaded files; `inputs/<id>/<n>/` for each file of an input with several), `nodes/<node>/` (the outputs of each node, the prompt of each model call; a loop keeps each part's prompt and answer in `nodes/<node>/parts/`), `edited/` (the edited versions of results and their exports; only when the user edits a result).
- `configurations/connections.json` and `connection-keys.json`: the connections of the chat, and their secrets.
- `configurations/projects.json`: the list of the projects; their files are in their own folders. `checkpoints/<folder>/`: the kept states of a folder that a chat may change (see "Undo of file changes").
- `conversations/<id>/`: one folder per conversation of the Chat tab: `conversation.json`, `messages.jsonl`, `files/<message>/` (attachments, and the files that the code of a reply made), `turns/<message>/` (the prompt, the answer and the live log of each reply) and `work/<tool>/` (the tool's empty working folder).
- `databases/mehteran.sqlite3`: the state of every run and node (SQLite, WAL mode).
- `databases/documents/<project>.sqlite3`: the index of a project's documents. It holds a copy of their texts.
- `databases/code/<project>/`: the map of a project's code.
- `configurations/`: what the Setup tab keeps: `providers.toml` (the account of Setup's first question, the model order, calls at once, "API key (billed)", the Ollama model and options; no secrets), `models.json` (the model lists read from the tools), `quota.json` (the last usage limit that a model test met), `memory.json` (the facts of the Chat tab's memory), `schedules.json` and `usage.json` (what Claude Code last reported about its limits).
- `jobs/`: the logs of the installs started from the Setup tab.
- `evals/`: the reports of `mehter eval`.
- `workflows/`: reserved for later versions; empty now.

The workflows use Mehteran's own adapters (`mehteran/providers/`, see "AI tools of the workflows"). Providers given by their command (`[providers.<name>]` with `command = [...]`) and the `[general]` time limits (`timeout`, `retries`, `quota_wait_minutes`, `quota_max_hours`) come from one TOML settings file (`mehteran/settings.py`):

1. `MEHTERAN_CONFIG`, when it is set;
2. else `<data>/configurations/config.toml`;
3. else the `config.toml` in the code folder, which an older Mehteran with the book translation read (read only, for older installations; when `<data>/configurations/config.toml` exists, that one wins).

Mehteran never writes these files. A section named like an adapter (`claude`, `chatgpt`, `antigravity`, `gemini`) is skipped, except in `MEHTERAN_CONFIG`, where a provider wins over the adapter of the same name (the tests use it for a fake tool). A missing or broken file gives only the adapters and the defaults (`timeout` 1200, `retries` 1, `quota_wait_minutes` 30, `quota_max_hours` 24). Sign-ins are kept by the tools themselves, in their own folders.

## How a run works

- A node starts as soon as all nodes it is connected from have finished. Nodes that do not depend on each other run at the same time (at most 4 per run).
- Each node has a number of retries and a timeout per attempt. A timeout or a cancel stops the model call together with the tool it started.
- A model gets the prompt on stdin, in an empty temporary folder, through Mehteran's adapter of the tool (`mehteran/providers/base.py`), without the API keys that would bill an account. A provider given by its command (the settings file, see "Where the data is") runs through `mehteran.common.calls.call_command`. Mehteran makes one attempt per call; the engine counts the retries.
- Usage limits: when a tool reports a usage or rate limit (the adapter's own report, such as Claude Code's `rate_limit_event`, or the limit messages that `mehteran.common.calls.is_quota_message` knows), the node does not fail. An `auto` step moves to the next model of the order first, and a limit seen earlier by another run is known without a call (see "AI tools of the workflows"). It shows "waiting for the usage limit" (`waiting_quota`), the event log says until when, and it tries again when the limit resets: the time the tool names, else `quota_wait_minutes` of the settings file (`[general]`; default 30). A wait is not counted as a failed attempt. When the waiting would last longer than `quota_max_hours` in total, the node fails. Cancel ends the wait at once.
- At most 4 model calls run at the same time per run, also those of loop parts.
- Conditions: a `condition` node outputs only the port of the branch it takes (`true` or `false`). The nodes connected to the other port are skipped, and so is everything that depends only on them. A join (`text.merge`, `document.export`) runs when at least one of its connections comes from a branch that was taken; the output of a skipped branch is an empty text there. Any other node runs only when all its connections were taken. A skipped branch does not fail the run; a failed node still skips everything after it and fails the run.
- Loops: an `ai.map` node splits a text into parts and asks the model once per part, in parallel. Each answer is stored with a hash of its prompt without the memory: a retry or a resumed run asks only for the parts that have no answer yet. The node's timeout applies to each model call, not to the whole node; the retries apply to the node (finished parts are kept between attempts).
- Check and correct: an `ai.refine` node has one model write the text and a second one (`review_provider`) check it against the instruction, its data and your `criteria` (the first model gets them too). When the check finds problems, the first model corrects the text, and the check runs again. The step ends when a check finds no problem, or after `max_checks` checks (2 or 3). With 3 checks it makes at most 6 model calls, without retries and repeated questions. A correction that nobody checks is never made: the text that comes out is the text that the last check read. The problems that this check still found are the output `issues`, and the run page shows a notice with them; the step itself succeeds. When the last check found no problem, there is no `issues` output, and `{{nodes.<id>.issues}}` is empty: a condition with the operator `empty` can send such a text to a person.
  - The check must answer with a verdict in JSON. Another answer is asked for once more; a second one fails the attempt. A text never counts as checked without a verdict.
  - Each answer is kept, so a retry, a resumed run or a switched model goes on from the last finished call. A usage limit of one model replaces, or waits for, only that model.
  - The second model gets the instruction, the data and the text. The choice "Only models on this computer" and the limits of scheduled runs apply to both models. The memory follows the rule of each model: a fact for local models only does not go to a second model outside this computer, but the text that a local model wrote with it does.
- The run stores a frozen copy of the workflow, the resolved model names (`claude/opus@high`) and the tool settings. Resume and retry use these copies, not the current template.
- Resume: the nodes that finished are kept; only the others run. A run whose program ended (closed terminal, crash) shows as "interrupted" and can be resumed.
- An approval node stops its branch until a person approves or rejects it. No program needs to stay open meanwhile; the approval can come from the interface or the command line, also after a restart.
- Only one program drives a run at a time (a lock file in the run folder).
- Keep awake: from the first run on, Mehteran asks the system not to sleep (`mehteran.common.system.keep_awake`: `caffeinate` on macOS, the execution state on Windows, `systemd-inhibit` on Linux). This holds until Mehteran ends, so a run that waits for a usage limit keeps the computer awake too.
- Resume at start (opt-in): with `resume_interrupted = true` in `<data>/configurations/engine.toml`, `mehter ui` resumes the runs that were running or waiting for a usage limit when the previous program ended (not cancelled, failed or finished ones, and not a run that another program drives). They continue with their frozen settings. Off by default.
- Empty input: a `document.export` step with an empty text fails ("the text to save is empty") and writes no file. An `ai.cli` step that receives data (a connection, a `{{nodes.*}}` reference or a file input) but all of it is empty fails before the model is called. A step with no data at all is an instruction only ("write a haiku") and runs as written; the editor's `schema.warnings()` warn about it.
- A loop part that reports a usage limit stops the parts that have not started; after the wait (or a switch) the loop asks only for the parts without an answer. Part headings ("Part 1") use the language of the run's output: the workflow's `language` input when it has one, else the language of the run.
- A failed step's `error` is the full text of the tool; `error_summary` (in `GET /api/runs/<run>`, per node) is its last meaningful line, not a traceback frame. The run view shows the summary and keeps the full text under "Details".
- Messages in any language: Mehteran stores its own messages (the event log, the errors of nodes and runs) with their message key and values, and shows them in the language of whoever reads them (the interface language, the command line's `--lang`). An event in `GET /api/runs/<run>` is `{time, node_id, kind, message, text, key, params}`: `message` and `text` are the same text in the request's language; `key` and `params` are the stored message (a nested message is `{"$key": ..., "params": {...}}`), or `null` for older runs and for text that a tool wrote, which is shown as it was stored. A node (and a run in the run list) has `error` in the request's language, plus `error_key` and `error_params` in the same form. The database gets the new columns by itself; old rows keep their text.

## Workflow file reference (schema_version 1)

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

`description` of a node (optional; a text or `{tr, en}`): what the step does, in one sentence. The Instructions section and the editor show it above the instruction. The engine ignores it. An edit in place, in the editor's field or by "Describe a change" that changes the instruction removes it, unless "Describe a change" also wrote a new one.

`layout` is written by the visual editor: for each node, the position of its box in canvas pixels. Only node ids of the workflow, each with exactly `x` and `y`, whole numbers from −100000 to 100000. The engine ignores it. Without it, the editor places the boxes automatically in flow order; a flow that would be too small to read in one line goes in several rows, one under the other. The editor opens with the whole flow in sight; on a narrow screen it starts at the first step.

Input types: `file` (an upload; `formats` limits the types: `pdf`, `docx`, `pptx` (the text, tables and speaker notes of each slide), `epub`, `md`, `txt`, `csv`, `tsv`, `xlsx`, images `png`, `jpg`, `jpeg`, `tif`, `tiff` (read by OCR), `odt`, `rtf` (read by Pandoc), and audio and video `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv` (speech to text); `multiple: true` takes 1 to 20 files, at most 500 MB together), `text` (`multiline`), `choice` (`options`: texts or `{value, label}`), `provider` (a tool, optionally with model and thinking level), `language` (a language code of the registry; see "The output language"), `url` (a web page or a news feed that `document.extract` reads: see below; `multiple: true` takes up to 30 addresses, one per line, and skips empty lines and lines that start with `#`). Inputs are required unless `required: false`.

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
| `video.make` | `script` (the narration; empty: the connected texts), `voice` (`local`: this computer's voice, macOS `say` or eSpeak NG; `elevenlabs`; `none`), `shape` (`wide` 1280×720, `tall` 720×1280, `square` 1080×1080), `lang` (the narration's language code; empty: the workflow's `language` input, else the interface's), `subtitles` (draw them into the video; default yes) | `video` (`video.mp4`), `subtitles` (`video.srt`) | 0 / 1800 s |

- `image.generate`: one picture per step. OpenAI and Gemini are cloud services: they need the key saved under Setup → Image and video services (or `OPENAI_API_KEY`, `GEMINI_API_KEY` in the startup environment), each picture is billed by the service, and a run that accepts only models on this computer refuses them. `local` draws on this computer with stable-diffusion.cpp and Z-Image Turbo (the Setup tab's "Pictures on this computer": a pinned GitHub build of `sd-cli` and three Apache 2.0 model files from Hugging Face, about 6.7 GB, each checked against its SHA-256 sum; `mehter install-local image`): free, allowed when only local models may run, about a minute per picture on a Mac with Apple silicon; the Linux and Windows builds use the processor and are much slower. A diagram costs one model call; its SVG is cleaned before it is saved: only shapes, text, gradients and styles stay (no script, no event handler, no link or image from outside the drawing). The run page shows the picture under Results (an SVG is served with a sandbox) with a download button.
- Pictures in a document: connect an image step to a `document.export` step, and its picture goes into the document where its connection stands: the connections into an export step are put together in the order they are listed (a text, the picture, a second text). The step's title is the caption; a diagram's description (`<desc>`) is its alt text. Word and HTML put the picture in the text (HTML as a `data:` URL, so the page is one file); PDF puts it in a numbered figure; PowerPoint gives it a slide of its own with the title of its heading; EPUB and a Word file made by Pandoc get it as a `data:` URL (Pandoc runs in its sandbox); Markdown and the e-mail show its caption in italics. An SVG needs Typst in Word and PowerPoint (above). A written `source` places a picture itself with a line `![Caption]({{nodes.<id>.image}})`. Only the files of the connected image steps are read: an image line with any other file or address stays text (`mehteran/pictures.py`).
- `video.make`: one MP4 from the pictures of the connected image steps and a narration (`mehteran/movie.py`). Each picture is a scene, in the order of its connection; the narration's paragraphs are shared out over the scenes in order (one paragraph for each picture when the counts match; with no picture, each paragraph is a scene on a dark ground). A heading belongs to the paragraph after it, and a rule (`---`) is not read. A picture whose shape is close to the video's fills the frame; another one is shown whole (a drawing on white). The voice reads each scene; `none` gives each scene the time its text takes to read. The subtitles are the scene's sentences in parts of at most 84 characters, timed by their share of the scene's narration; they are drawn into the video (unless `subtitles` is off) and always written as `video.srt` (and `video.vtt` for the run page's player). Typst draws the frames and FFmpeg makes the MP4 (H.264 and AAC, or MPEG-4 when this FFmpeg has no H.264 encoder): Typst is installed on the Setup tab; FFmpeg comes with Speech to text or from the computer. ElevenLabs needs its key under Setup → Image and video services (`ELEVENLABS_API_KEY`) and is refused when only local models may run; it is asked only after the frames are drawn, and a new attempt reuses the scenes it has already spoken. Limits: 40 scenes, 20000 characters of narration, 2500 characters in one scene. The run page plays the video under Results, also when the workflow's `outputs` do not name it (the file is served in parts, HTTP `Range`), with its subtitles as a track the player can show.
- `output: json` (an AI step): the prompt asks for JSON only, with the schema when `json_schema` is given (a JSON Schema object; the check refuses text that is not one). The answer is read as JSON (also from a ```` ```json ```` fence); when it is not JSON or does not match the schema (`type`, `enum`, `const`, `required`, `properties`, `additionalProperties: false`, `items`, `minItems`, `maxItems`, `minLength`, `maxLength`, `minimum`, `maximum`), the model is asked once more with the error. A second wrong answer fails the attempt with the error. A model on this computer (Ollama) gets the schema, or plain JSON without one, as its answer format (Ollama's `format`), so it can write only such JSON; the check above still runs, because Ollama may not support every keyword. The run's reader shows the result pretty-printed. The estimate counts 2 calls per attempt for such a step.
- `must_match` (an AI step with a text answer): a regular expression (Python syntax, any case) that the answer must contain, for example the line `Disagreements: N` that a condition reads. When the answer does not contain it, the model is asked once more with the pattern; a second such answer fails the attempt. A condition therefore never takes a branch because the line is missing or was translated. The check refuses a pattern that does not compile (when it has no placeholder). The estimate counts 2 calls per attempt for such a step.
- `eml`: an e-mail draft that a mail program opens to edit and send (`X-Unsent: 1`): the title as the subject, the text as plain text and as HTML, no sender, no recipient. Mehteran never sends mail.
- `json`, `csv`: when the text is JSON (also in a ```` ```json ```` fence) or has a Markdown table. `json`: the JSON, or the first table as a list of objects. `csv`: the first table, or JSON that is a list of objects or of lists; UTF-8 with a byte order mark for Excel; a cell that starts with `=`, `+`, `-` or `@` (and is not a number) gets a `'` so that a spreadsheet does not run it as a formula. Text with neither fails the step before anything is written. The edited version of a result exports to these formats too.

### The output language (for template authors)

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

### Instruction-only steps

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

## Security

- The interface listens only on `127.0.0.1`. Requests must be addressed to `127.0.0.1:<port>` or `localhost:<port>`.
- Each start creates a new session key; every API request must carry it (compared in constant time).
- Size limits: 2 MB for a JSON request, 300 MB for an upload, 20 files and 500 MB together for an input with several files. An uploaded file name is reduced to a safe base name.
- An .xlsx file is read with a guarded XML reader (`mehteran/common/documents.py`): no entity declarations, no part that unpacks to more than 100 MB.
- Every file access is resolved inside the data folder; a path that leaves it is refused. Word and HTML results are only downloaded, never shown inside the interface. A Markdown result is shown formatted from DOM elements and text nodes; its raw HTML stays text and its links open only `http`/`https` addresses in a new tab without the opener.
- Answers carry `X-Content-Type-Options: nosniff`, `Cache-Control: no-store` and a strict Content-Security-Policy (no inline scripts or styles, no frames). No other page may frame Mehteran.
- An AI step with connections only reads from them, and a run starts only after you allowed them for this workflow (see "Connections and skills in AI steps").
- Python code of a `code.python` step runs in a sandbox without the internet, other programs and your files (see "Python code steps").
- A `url` input reads only public addresses (see "Web pages" above): the guard checks every resolved address and every redirect, uses no proxy, and limits time and size.
- Saving results to a folder writes only into a folder that the user typed and confirmed, never into a system folder or Mehteran's folders, and never over an existing file. Deleting a run removes only its folder inside the data folder, and never while a process drives the run.

## Shared code (`mehteran/common/`)

Mehteran's own code does not depend on the book translation app. The code that its parts share is in `mehteran/common/` (Python standard library only):

| Module | Used for |
|---|---|
| `mehteran.common.system` | process groups, stopping a process tree, the run lock, keeping the computer awake |
| `mehteran.common.runtime` | installing a tool into `.runtime` (`install_tool`; `mehter install`, started by the Setup tab), the PDF reader (Poppler) and micromamba |
| `mehteran.common.tools` | finding the installed tools; their status, sign-in and model lists (Setup tab) |
| `mehteran.common.documents` | the text of PDF, Word, EPUB, Markdown and text files (`read_blocks`); the parts of a loop split by length (`segment`, `split_long`); reading .xlsx safely (`_parse_xml`, `_zip_read`) |
| `mehteran.common.export` | Word and HTML reports (`to_docx`, `to_html`, `inlines`; `mehteran/tables.py` adds the tables) |
| `mehteran.common.calls` | the usage-limit messages of the tools (`is_quota_message`, `quota_wait_seconds`, `QuotaError`), `parse_json`, `stream_json_answer`, and one call of a provider given by its command (`call_command`) |
| `mehteran.common.core` | paths and file helpers of these modules |

## The book translation

The book translation app (`pipeline/`, `./translate`) was part of this repository. It is no longer part of Mehteran: no tab, card, run list, activity entry or API route of Mehteran shows it. An old `#translation` address opens the Workflows tab.

A computer that used it keeps it (`mehteran/update.py`, `keep_translation`):

- "Used" means: `books/` in the code folder holds a book (a folder), or the code folder has its `config.toml`.
- When its code is missing (`pipeline/core.py`), Mehteran puts the translation app's files back from the git history into the same place, once: `pipeline/`, `translate`, `translate.cmd`, `scripts/start.sh`, `scripts/start.cmd`, `Open Interface.command`, `Open Interface.bat`, `config.default.toml`, `prompts/defaults/`, `docs/guide.md`, `docs/guide.tr.md`. `mehter update` does it after the merge; every other `mehter` command does it at its start.
- `./translate ui` (Windows: `translate ui`), the books, the settings and the instructions keep working as before. The user's own files (`books/`, `config.toml`, `prompts/*.md`, `prompts/custom/`, `glossary/`) were never in git, so no update touched them.
- The restored paths are in `.gitignore`, so later updates leave them alone. The translation app gets no more updates.
- A copy without git history (installed from npm or a zip file) is not changed. A new installation does not get the translation app.

## Not in this slice

Deliberately left out: plugins and a plugin registry, registering any command-line tool from the interface, shell or Python code nodes, and an online place to share workflows (sharing is a file: "Share" and "Import").

## Development

- Tests: `python3 -m unittest discover tests` (the Mehteran tests are `tests/test_mehteran_*.py`; they use the fake tool `tests/mehteran_fake_llm.py`, set `MEHTERAN_HOME` to a temporary folder and make no network calls). CI (`.github/workflows/checks.yml`) runs `ruff check mehteran tests`, the Markdown renderer test (`node --test tests/mehteran_markdown_test.mjs`) and the unit tests on Ubuntu (Python 3.11 and 3.14), macOS and Windows (Python 3.12). CI does not run `mehter eval`: it makes real model calls.
- Code: `mehteran/` (stdlib only). The parts that matter here: `mehteran/common/` (shared code, see "Shared code"), `mehteran/update.py` (`mehter update` and keeping the book translation), `mehteran/doctor.py` (`mehter doctor`), `mehteran/evals.py` (`mehter eval`), `mehteran/settings.py` (the providers and the settings file), `mehteran/providers/` (the adapters). The evaluation set is in `evals/` (`cases.json`, `docs/`). YAML: PyYAML 6.0.2, pure Python, vendored in `mehteran/_vendor/yaml/` (MIT license there), used only through the safe loader and safe dumper.
- A new node type: add a `NodeType` to `mehteran/nodes.py` (`register(...)`) with a label, a description and labelled config fields. The schema and the engine pick it up. `GET /api/node-types` describes every type for the editor's forms: `[{type, label, description, outputs: [{name, kind}], outputs_from ("formats" for document.export, else null), joins, branches, takes_retries, default_retries, default_timeout, timeout_per_call, config: [{name, kind (template | localized | int | bool | choice | formats | id), widget ("area", "provider" or ""), required, default, label, help, options: [{value, label}], min, max (int only), item_fields (fields that take {{item.*}})}]}]`; labels and help are `{tr, en}`.
- Interface: `mehteran/ui/` (vanilla JavaScript, no build step): `app.js` (tabs, the library, the Run section, Runs, Setup), `editor.js` (the visual editor), `canvas.js` (the canvas, also used by the run monitor). Every element is made with DOM calls and text nodes, never from HTML text.
