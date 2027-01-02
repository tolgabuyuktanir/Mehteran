# Web interface

The web interface is the page that you work with in the browser. Each of its four tabs has one job: **Workflows** starts work with a form, **Runs** shows that work, **Chat** starts work with a message, and **Setup** decides which tools may play.

**In the architecture:** One of the ways in. It turns what you do into a **Request** and shows the **Result** ([the parts](architecture.md#the-parts)). It does no AI work itself. **Code:** `mehteran/web.py`, `mehteran/ui/`. **How to use it:** [Quick start](../start/quick-start.md).

The page and its server run on your computer, at `http://127.0.0.1:8766/`. The command line and the schedules are the other ways in, and all of them use the same engine and the same rules.

## Around the tabs

The first screen is Setup while the tools are not ready. Otherwise it is the tab that you used last. The Mehteran name at the top left goes there too.

| Place | What it holds |
|---|---|
| Top left | The button that closes and opens the side panel. This browser remembers the choice. |
| Top right | The number of runs and chat replies that work now, for example "2 running", each with a stop button (■). It is hidden while nothing works. Beside it is the [language](languages.md) button. |
| Side panel | What belongs to the open tab (the next table) |
| Foot of the side panel | **Remaining** (what is left of the usage of each AI tool, with the reset times), **Guided first run**, **User guide** and the version |
| The version button | The website, GitHub, **Report a problem**, the path of the data folder and the state of the update |

| Tab | Its side panel |
|---|---|
| Workflows | **New workflow**, the search (the key `/` goes to it), **My workflows**, **Templates**, the categories and your favorites |
| Runs | **New run** and the newest 40 runs by day |
| Chat | **New chat**, the search, the projects and the conversations |
| Setup | Its parts, each with its state |

In a window up to 860 pixels wide, and in the visual editor, the side panel opens over the page. Older addresses (`#templates`, `#workflow/…`, `#runs/new/…`) still open the matching screen.

## Workflows

This tab is the library of workflows. Here you find one, read what it does, change it and start it. How to build one is in [Building workflows](building-workflows.md).

### The library

**My workflows** is the first view as soon as you have a workflow, a favorite or a run of your own. It shows the recent runs, favorites, your workflows, your drafts and, below them, some templates to start with. **Templates** shows the group **Start here** and then one group for each category.

- The search ignores case and accents: "sozlesme" finds "Sözleşme".
- A card says what a run gives, for example "Result: Risky clauses report · Word, HTML, Markdown", and what it starts from: "1 document" or "text input". The result comes from the workflow's `outputs`, or else from the formats of its export steps.
- The star makes a favorite. "⋯" opens the visual editor or the instructions. **Open**, or the card itself, opens the page of the workflow.
- **Experimental** marks a template that depends on websites or paid services that change often (`tier: experimental`).

### The box at the top

Describe your task in the box **What would you like to do?** (at most 4000 characters). While you write, the workflows that fit appear below it. When none fits, **Build the workflow** lets a model write a new one. A valid result is saved and its page opens with "Here is what I built". A result with problems opens in the visual editor, which lists them. **Import** beside the title reads a [workflow file](run-history.md).

While the box is empty, one line offers ways to start without writing. **Do not show again** closes the line for every browser.

| Choice | What it opens |
|---|---|
| **Work with a document** | The run form of `document-explainer` |
| **Try with a sample document** (until your first run) | The same form with a short, made-up lease in the file field (`mehteran/ui/sample-tr.md` for Turkish, `sample-en.md` for the other languages) |
| **Write or reply** | The library with six writing workflows |
| **Analyse data or a spreadsheet**, **Education and exams**, **Research and review** | The library with that category |

`GET /api/welcome` answers `{show, choices: [{id, action, category, templates}]}`, and `PUT /api/welcome {"dismissed": true}` closes the line. The server keeps this in `<data>/configurations/library.json` (`welcome_closed`), because the storage of a browser belongs to one address and port.

### The page of a workflow

Each workflow has a page with three sections. Its address is `#workflows/<source>/<id>/<run|steps|runs>`.

| Section | What it shows |
|---|---|
| **Run** | The run form ([below](#the-run-form)) |
| **Instructions** | The steps in plain words. **Instruction to the model** opens the full text, which is in English in the built-in templates; the answer comes in the language that you choose. In your own workflow, **Edit the instruction** changes it in place. |
| **Runs** | The schedules of this workflow, then its runs |

Under the instructions stand **Describe a change**, the visual editor and, folded, the **Workflow diagram** and the **YAML source**. In your own workflow you can edit the YAML there.

"⋯" holds **Open in the visual editor**, **Duplicate**, **Download YAML**, **Share** and, for your own workflows, **Delete**. A built-in template never changes. The editor opens it as your own unsaved copy, and **Duplicate** makes a copy with the first free `<id>-copy` name. The copy keeps the template and version that it came from in `based_on`.

### Describe a change

1. Write in your own words what has to change and press **Prepare the change**. The box names the model that will write it: the automatic choice of your tools.
2. The model writes the workflow again from its current file and your sentence. What you did not ask to change stays: the model of each step, the language and wording of the instructions, and the layout of the drawing.
3. The page shows the steps marked "New" or "Changed" and names the removed ones. Nothing is saved yet. A result that does not pass the check is not offered.
4. You decide. **Save the change** saves your own workflow in place. For a built-in template the button is **Save as my copy**. **Discard** leaves everything as it was.

### The run form

The form is one column; short inputs that follow each other, such as a choice and a language, stand side by side. **Same as last time** fills in the values of your last run; the browser keeps them, without files and without anything that looks like a secret.

| Part | What it does |
|---|---|
| Inputs | One field for each input that the run needs. A file input takes an upload, or a file that you drop on it. It refuses a dropped file of another type, and a second file where only one fits. |
| **Optional** | The inputs with `required: false`. You can leave them as they are. |
| **Options** (folded) | **Model for every step**, the model inputs, **Only models on this computer** and **Also save the results to this folder** |
| **Run on a schedule instead of now** | A time, or **When a file arrives in a folder** ([Schedules](schedules.md)). A workflow that needs a file can only use the folder. |
| **Start the run** | Starts the run and opens it on the Runs tab. One line beside it says what it will call: "Calls: 4 · Claude Code". |
| **Details** | The whole estimate |

Both parts keep the workflow's order (`runFormParts` in `mehteran/ui/app.js`). Some workflows require no file, text or address, because you paste the text or upload it. Then that pair stands in the first part, with "or" between the two fields. Without such a pair, the long texts and files at the start stand there, marked "optional".

Models are chosen for you until you open the options and choose yourself. **Only models on this computer** is fixed on for a workflow with `privacy: local`. It is refused for a workflow with a browser agent, because that step uses Claude Code. When something is missing, a window says what it is before the run starts ([Missing tools](run-history.md)).

### The estimate

**Details** shows the model calls of a run before it starts. The count comes from the workflow and the chosen models (`mehteran/estimate.py`). It reads no file and calls no model.

| Step | Calls in one pass |
|---|---|
| AI step (`ai.cli`), agent step (`ai.agent`), diagram | 1 |
| Condition that asks a model (`operator: ai`) | 1 |
| Check and correct (`ai.refine`) | 2: the text and one check |
| Loop (`ai.map`) | 1 for each part, at most `max_items` parts (50 by default, at most 200) |

- **Upper bound.** "With retries at most" counts every attempt: `retries` + 1, and one more for a step with a fallback model or `auto`. Loops count with all their parts, **Check and correct** with all its checks and a condition with two questions. Calls repeated after a usage limit are not in it.
- **Steps and where the text goes** names the service that receives the text of each step, and the paid services that a step uses instead of a model.
- Each model has a line with its calls and the usage of its tool now.
- A step after a condition runs only when its branch is taken, so the run can need fewer calls.

The estimate gives no percentage of a usage limit, because the tools do not say how much one call takes. The routes are `POST /api/templates/<source>/<id>/estimate {values}` and `/api/runs/<run>/estimate`.

## Runs

This tab shows the work of the workflows: what runs, what waits for you and what came out. The list, names, deleting, batches and sharing are in [Run history](run-history.md).

The page of one run refreshes every 1.5 seconds while the run works. It shows:

- the results, which you can read, compare, edit and export ([Reading and editing results](reading-results.md));
- the drawing of the workflow with the state of each step, and one progress line for each step;
- **Step details** of the chosen step: its outputs, the instruction that the model received and its error;
- the **Live log**, **All files**, the **Event log** and **Inputs used**.

| Button | What it does |
|---|---|
| **Cancel** | Stops the run together with its model calls |
| **Resume** | Goes on with a failed, cancelled, interrupted or queued run. Finished steps stay. |
| **Run again** | Opens the run form with the same values, without the files |
| **Approve**, **Reject** | Answer a step that waits for you, with a comment when you like |
| **Retry**, **Continue with another model** | Repeat a failed step. The page asks first when the text would leave the computer, from a local model to a cloud model. |

What the engine does between these buttons is in [How a run works](how-a-run-works.md).

## Chat

In this tab you write a message and a model answers with its tools, alone or in a folder of yours. A chat starts at once or belongs to a project, and a team can share the work of one message. Read [Chat](chat.md), [Projects](projects.md), [Team](team.md) and [Memory](memory.md).

## Setup

This tab decides which tools may play and under which rules. What you add here works for every model that can use it. The first page is an overview. Its search **What do you want to add?** opens the list **Add**; an address or an install command opens its own window at once. The side panel holds the other parts in three groups, **Models**, **Abilities** and **This computer**, and shows the state of each, for example "5/8" local tools.

| Part (`#setup/…`) | What it holds | Read more |
|---|---|---|
| **AI accounts** (`accounts`) | The AI tools, their sign-in and your own agents | [below](#ai-accounts) |
| **Local models** (`models`) | Ollama and its models | [below](#local-models) |
| **Order and permissions** (`workflows`) | Which model is tried first, and what may be billed | [below](#order-and-permissions) |
| **Connections** (`connections`) | Services and MCP servers | [Connections](connections.md) |
| **Skills** (`skills`) | Instructions for a kind of work | [Skills](skills.md) |
| **Plugins** (`plugins`) | Skills and connections that belong together | [Plugins](plugins.md) |
| **Hooks** (`hooks`) | Commands that run at a moment of a chat | [Hooks](hooks.md) |
| **Local tools** (`tools`) | Small programs for files, speech and code | [below](#local-tools) |
| **Background running** (`background`) | Starts Mehteran when you sign in to the computer | [Schedules](schedules.md) |
| **Image and video services** (`keys`) | Keys of paid services and your ComfyUI models | [below](#image-and-video-services) |
| **Add** (`add`) | One list of everything that can be added | [Adding](adding.md) |

### AI accounts

Each AI tool has a card with two states, installed and signed in, its remaining usage and its last usage limit. The card also names the templates that use the tool. **Test** makes a real call. **Install missing tools** installs what is required, into `<code folder>/.runtime`.

- **Required** marks the tool of the account that you chose. With no account chosen, it marks the tools that the templates use.
- You sign in with your account. Codex and Gemini also take an API key. The badge "API key (billed)" warns you that the calls cost money.
- **Your own agents** lists the agents that you added with a command, with what each one may do. **Add an agent** shows the whole command before it tries it ([Your own agents](../use/own-agents.md)).

### Order and permissions

| Tab | What you decide |
|---|---|
| **Model order** | The models that the automatic choice tries, from top to bottom (↑ ↓ ✕, **Add to the order**). **Fast, strong and local-only choices** is folded below. One line names the current choice and who receives the text. |
| **Settings per tool** | **At once**: how many calls a tool may run at the same time (1 to 8). **Allow an API key (billed)**: a tool that bills an API key is never chosen automatically. |
| **Scheduled and batch runs** | Whether subscriptions and free accounts may work while nobody watches ([Subscriptions and the providers' terms](provider-terms.md)) |
| **Local server (OpenAI-compatible)** | The address of a model server on your own computer |

Under **Model order**, the box **Hand over in a chat also when I chose the model by name** lets the next model take over such a chat at a usage limit ([Handover](handover.md)). **Configuration details** at the end shows the path of the settings file. The fields are in [AI tools](providers.md).

### Local models

The card shows whether Ollama is installed. It installs Ollama after a window has named the version, the source and the folder.

- **Installed models** lists your models, each with a button for a new chat and one to delete it. The mark "tools" means that the model can work in a folder and use connections. An embedding model has no chat.
- **Download from Ollama** recommends models that fit this computer, with their size, memory and languages. The others are folded.
- **Download from Hugging Face** takes a link, a name or search words ([Local tools](local-tools.md)).

One download runs at a time, and you can cancel it. A local model is marked "local" wherever you choose a model.

### Local tools

These programs run on your computer and need no account. The list shows first what is not installed. A window names the version, size, source and folder before an install, and you can cancel the install. Details are in [Local tools](local-tools.md).

| For | Tools |
|---|---|
| Reading files | PDF reader (Poppler, **Required** while it is missing), Tesseract OCR with its languages, speech to text with its models |
| Writing files | Typst (PDF), Pandoc (EPUB, formulas), qpdf |
| Agent steps and pictures | The browser for agent steps, pictures on this computer |
| Models that work with code | Codex in your folders (Codex ACP), the map of your code (graphify), the programs that start more MCP servers (uv, Node.js), Python code (Pyodide with Deno) |

### Image and video services

Here you save the keys of OpenAI, Gemini and ElevenLabs, and the ID of the voice. They serve the image step and the [social video series](../use/video-series.md); these services bill you. **Your own models (ComfyUI)** lists the models that you added and says for each one whether it works on this computer or uses a paid cloud service ([Your own models](../use/own-models.md)).

### Setup's first question

While no account is chosen and no AI tool is signed in, Setup asks **Which AI account do you have?** The answers are Claude, ChatGPT, Google and **No subscription**, which means a free model on this computer. Mehteran puts the tool of your answer first in the model order. Then three steps follow:

1. **Install the tools.** The tool of the account and the PDF reader are installed; for **No subscription**, Ollama and the PDF reader.
2. **Sign in to the tools in use.** A sign-in page opens in the browser, and Setup watches the sign-in for 10 minutes. Without a terminal it shows the command instead. For **No subscription** this step is **Download a model**: a recommended model that needs at most 60 % of the memory, in your interface language when there is one.
3. **Start your first run.** The buttons lead to the workflows or to a new chat.

Then the box says **Setup is complete** and names the account; **Change** asks the question again. The answer is `primary` in `<data>/configurations/providers.toml` (`claude`, `codex`, `antigravity` or `ollama`; `PUT /api/setup/primary`). It does not add Ollama to the model order, because an entry there needs a model. When a tool is already signed in, the question does not appear.

## Help inside the page

- **Guided first run** goes through the app with a sample document: the file, the start, the work, the result, a chat and a question about Mehteran. You press the real buttons, and a card beside each one explains it. It makes a few calls to your AI tool.
  - The library offers it when a tool is ready and there is no run yet. It never starts by itself, and **Not now** closes the offer for good.
  - On another page, and after a failed run, it waits. Escape or × ends it. Without a ready AI tool it opens Setup.
- **Tips** are short notes that appear the first time a run, a chat, the editor or Setup opens. **Got it** closes one, **Show no tips** closes all. This browser remembers them (`mehteran.tips` in its local storage).
- **User guide** opens these pages inside the app, in Turkish for a Turkish interface and in English for every other language.

## Messages above the page

| Message | When it appears | What to do |
|---|---|---|
| The code of Mehteran changed | An update arrived while Mehteran runs. The page looks every 20 seconds. | **Restart** starts the server with the new code and loads the page again. It is refused while a run, a chat reply, a draft or a trial works. |
| The tools are not ready | The AI tool is not installed or not signed in (on the Workflows and Runs tabs) | The message leads to Setup |

## See also

- [Run history, batches and sharing](run-history.md)
- [Reading and editing results](reading-results.md)
- [Start and update](launch.md)
- [Requests and policy](requests-and-policy.md)
