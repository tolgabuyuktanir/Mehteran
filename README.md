<div align="center">

<img src="docs/assets/icon.svg" width="80" alt="Mehteran">

# Mehteran

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/banner-en-dark.png">
  <img src="docs/assets/readme/banner-en.png" width="880" alt="Your AI workflows, on your computer. Read: PDF, Word, web, scans. Ask: Claude, Codex, Gemini, local. Check: a second model. Approve: you decide. Save: Word, PDF, HTML and more. Free and open source, no extra bill, your files stay with you, steps run one after another or in parallel.">
</picture>

🧰 **New: [one toolbox for all your models](docs/en/reference/adding.md).** Add a connection, a skill or a plugin once. Claude Code, Codex, Antigravity CLI and the local models that can call tools all use it.

<a href="https://github.com/tolgabuyuktanir/Mehteran/actions/workflows/checks.yml"><img src="https://github.com/tolgabuyuktanir/Mehteran/actions/workflows/checks.yml/badge.svg" alt="Checks"></a>
<a href="https://www.npmjs.com/package/mehteran"><img src="https://img.shields.io/npm/v/mehteran?color=2151af&label=npm" alt="npm version"></a>
<a href="LICENSE"><img src="https://img.shields.io/github/license/tolgabuyuktanir/Mehteran?color=017272" alt="MIT license"></a>
<img src="https://img.shields.io/badge/runs-on_your_computer-915c08" alt="Runs on your computer">
<img src="https://img.shields.io/badge/languages-18-2151af" alt="18 interface languages">
<a href="https://github.com/tolgabuyuktanir/Mehteran/issues?q=is%3Aopen+label%3A%22good+first+issue%22"><img src="https://img.shields.io/github/issues/tolgabuyuktanir/Mehteran/good%20first%20issue?label=good%20first%20issues&color=57b6b6" alt="Good first issues"></a>

**English** · [Türkçe](README.tr.md)

**Give it:** PDF · Word · PowerPoint · Excel · EPUB · web pages · news feeds · scans (OCR) · recordings (speech to text)<br>
**Get back:** Word · PDF · Excel · PowerPoint · HTML · Markdown · EPUB · e-mail draft · JSON · CSV<br>
**Works with:** [Claude Code · Codex · Antigravity CLI · Ollama · LM Studio](#connect-your-ai)

**[Quick start ↓](#quick-start)** · [Watch the 50-second video ▶](https://tolgabuyuktanir.github.io/Mehteran/assets/video/literature-en.mp4) · [Docs](https://tolgabuyuktanir.github.io/Mehteran/docs/) · [What's new ↓](#whats-new)

</div>

## Why Mehteran

**All your AI tools in one place, on your computer.**

You already use Claude, ChatGPT or Gemini, each in its own app. In Mehteran they work together, with the subscriptions that you already have:

- **Chat with every model in one conversation.** Start with Claude Code, ask Codex for a second opinion, and go on with a model on this computer. Each one gets what was said before. → [Chat](docs/en/use/chat.md)
- **Run your projects.** A project is a folder on your disk with its chats. Its rules, its status and its decisions are plain files that every model reads. The models work in the folder in the mode that you choose, and you can undo each change. → [Projects](docs/en/use/projects.md)
- **Turn a job that you repeat into a workflow.** Set up the steps once: read the documents, ask a model, check the answer, approve, save a Word file. After that, one click does the job. → [Run a workflow](docs/en/use/run-a-workflow.md)

|  | Separate AI apps | Mehteran |
|---|---|---|
| **Models** | One app for each provider | Claude Code, Codex, Antigravity CLI and local models in the same conversation |
| **What the model knows** | Each app keeps its own memory | One memory and the project's files, for every model |
| **Tools** | Set up again in each app | Connections, skills, plugins and hooks, added once for every model |
| **A job that you repeat** | You write the prompt again each time | A workflow runs the same steps, up to 50 files in one go, and checks the answer |
| **The result** | Text that you copy | Changed files that you can undo, or a Word, PDF or HTML file |

- **No extra bill.** Mehteran is free. It uses the AI subscription that you already pay for, or a free model on your computer.
- **Your files stay with you.** No Mehteran account, no Mehteran server. Text goes only to the AI tool that you choose.
- **Ready to use.** 78 workflows for documents, research, exams, business and software. Or describe your own in one sentence.

<div align="center">

<img src="docs/assets/readme/hero-en.gif" width="880" alt="A literature synthesis in Mehteran: three short studies and a research question; the papers are read in parallel and Claude writes the synthesis; Codex checks it against the full text of the papers; the report is saved as Word, HTML and Markdown">

</div>

## How a workflow works

A workflow is a few steps. You can read every step, and every AI instruction is plain text that you can change.

| | Step | What it does | Who does it |
|:-:|---|---|---|
| <img src="docs/assets/band/sancaktar.svg" width="48" alt="Standard bearer"> | **Read** | turns a PDF, Word file, web page, scan or recording into text | Mehteran, on this computer |
| <img src="docs/assets/band/zurnaci.svg" width="48" alt="Zurna player"> | **Ask** | sends that text with an instruction, and gets the answer | an AI model that you choose |
| <img src="docs/assets/band/davulcu.svg" width="48" alt="Davul drummer"> | **Loop** | splits a long document into parts and asks about each part, in parallel | Mehteran and the model |
| <img src="docs/assets/band/nakkareci.svg" width="48" alt="Nakkare drummer"> | **Check** | compares the answer with the source and lists what is wrong or missing | a second model (or the same one) |
| <img src="docs/assets/band/cevgenci.svg" width="48" alt="Çevgen bearer"> | **Branch** | takes one path or the other, by a rule or by asking a model | Mehteran or the model |
| <img src="docs/assets/band/mehterbasi.svg" width="48" alt="Mehterbaşı, the conductor"> | **Approve** | waits until you accept the text | you |
| <img src="docs/assets/band/borucu.svg" width="48" alt="Boru trumpeter"> | **Save** | writes Word, PDF, Excel, PowerPoint, HTML, Markdown, EPUB, an e-mail draft, JSON or CSV | Mehteran, on this computer |

A step starts when the steps that it needs have finished. Steps that do not depend on each other run at the same time.

**Mehteran is a band.** *Mehteran* are the musicians of the mehter, the Ottoman military band. Each kind of step has its player, and you see that player on the step in the editor, in the instructions and in a run. [Meet the whole band](docs/en/reference/the-band.md).

### An example: Literature synthesis

You give three papers and a research question. This is the whole workflow:

```mermaid
flowchart LR
  q["❓ Research question"] --> s
  p1["📄 Paper 1"] --> r1["Read"]
  p2["📄 Paper 2"] --> r2["Read"]
  p3["📄 Paper 3"] --> r3["Read"]
  r1 & r2 & r3 --> s["✦ Write the synthesis<br><b>Claude</b>"]
  s --> c["✓ Check the citations<br><b>Codex</b>"]
  r1 & r2 & r3 -.-> c
  s --> m["Combine the report"]
  c --> m
  m --> e["⬇ Save the report<br>Word · HTML · Markdown"]
```

The three papers are read at the same time. Claude writes the synthesis with sources. Codex compares every citation with the papers and lists the corrections. You get one report as Word, HTML and Markdown.

## One app, five ways

- **Chat with every model.** Write in the Chat tab, and change the model on any message. The new model gets what was said before. [Chat](docs/en/use/chat.md)
- **Run a project.** Choose a folder on your disk. The models read its rules and its status, and work in it in the mode that you choose: only read, plan, change files, or also run commands. [Projects](docs/en/use/projects.md)
- **Run a ready workflow.** 78 templates in 10 categories: explain a contract, write meeting minutes, synthesize three papers, make an exam practice set, compare offers, search listing sites. [Quick start ↓](#quick-start)
- **Build your own.** Write in a sentence what you need. Ready workflows that fit show at once; when none does, your installed AI tool builds a new one. Then **Describe a change** in a sentence, and see the new steps, marked "New" and "Changed", before you save. Or draw the steps on a canvas, and test one step on its own.
- **Let it run for you.** Run a workflow once per file, on a schedule, in the background, or from the command line: `./mehter run <workflow> --input name=value`. [Command line ↓](#command-line)

## What you get

- 💳 **No extra bill.** Mehteran uses the AI subscription that you already pay for, or a free model on this computer. It removes API keys from every model call, so a tool cannot bill an API account by accident. Mehteran itself is free.
- 🔒 **Your files stay with you.** The interface runs only on `127.0.0.1`. Runs, results and settings are folders on your disk. A workflow marked "local only" sends no text off the computer.
- ✓ **Answers that are checked.** Many workflows check their own work in a separate step, often with a second model from another company, and important steps wait for your approval.
- 📄 **Real documents in and out.** Results open formatted, with tables and with graphs that Mehteran draws itself. Edit a result, compare two runs, and download it in the format that you need.
- ⏳ **Usage limits do not stop the work.** A step waits for the limit to reset, or continues with the next model of your order. In a chat and in a team, the next model [takes over the work](docs/en/use/usage-limits.md).
- 🔎 **Searches sites for you.** Find home or car listings, or a hotel for your dates, compared in one table with links. A read-only browser does it; it never books or contacts anyone.
- 💬 **Chat with any of your models.** The Chat tab keeps your conversations on this computer. Change the model on any message: the new model gets the earlier messages too. A shared memory gives every model the facts about you that you keep there, and a message can be sent on a schedule. With "Team" on, the model you chose becomes the Mehterbaşı: it starts at once and gives tasks to your other models while it works, also in a project folder. They read and write at the same time, each writer in its own copy of the folder, Mehteran puts the changes together, and one "Undo" takes everything back.
- 📁 **Projects in your own folders.** A project is a folder on your disk with its chats. The models can read and edit its files, search its documents and read its other chats. Each reply lists the files that changed, and "Undo" puts them back. [Projects](docs/en/reference/projects.md)
- 🧰 **One toolbox for all your models.** Search in Setup for [connections](docs/en/reference/connections.md) (MCP servers), [skills](docs/en/reference/skills.md) and [plugins](docs/en/reference/plugins.md), and add each one once. [Hooks](docs/en/reference/hooks.md) run your formatter or your tests by themselves, after you have seen and allowed the command.
- 🧮 **Python for exact work.** Totals, tables and charts come from code, not from a model's guess. The code runs in a sandbox without the internet, in a workflow step and in the chat. [Python code](docs/en/reference/python-steps.md)
- 🗂️ **Every run is kept.** Watch it live, stop and resume it, run it again with the same values.
- 🌍 **Your language.** The interface has 18 languages, and the AI answers in the language that you choose.

<table>
<tr>
<td width="50%"><img src="docs/assets/readme/en-setup.jpg" alt="The Setup tab after sign-in"></td>
<td width="50%"><img src="docs/assets/readme/en-library.jpg" alt="The Workflows tab: a need in the user's own words, the ready workflow that fits it, and the templates"></td>
</tr>
<tr>
<td align="center"><sub>Choose your AI account and sign in with one button…</sub></td>
<td align="center"><sub>…then pick one of 78 workflows, or describe your own.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/assets/readme/en-parallel.jpg" alt="A run diagram: three papers read in parallel feed the synthesis step"></td>
<td width="50%"><img src="docs/assets/readme/en-check.jpg" alt="The attribution check: reliable with corrections, with quotes from the synthesis and the paper"></td>
</tr>
<tr>
<td align="center"><sub>Three papers are read in parallel, and Claude writes the synthesis…</sub></td>
<td align="center"><sub>…then Codex checks every citation against the papers.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/assets/readme/en-run.jpg" alt="A run that waits for approval: the diagram, and the Approve and Reject buttons beside it"></td>
<td width="50%"><img src="docs/assets/readme/en-result.jpg" alt="The result of a run, with a graph"></td>
</tr>
<tr>
<td align="center"><sub>Every step shows live, and you approve before anything is saved…</sub></td>
<td align="center"><sub>…and the result opens formatted, ready as Word, HTML or Markdown.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/assets/readme/en-chat.jpg" alt="The Chat tab: Claude Code answers with a table of promises and deadlines and suggests a fact for the memory; Codex CLI gives a second opinion in the same conversation"></td>
<td width="50%"><img src="docs/assets/readme/en-memory.jpg" alt="The Memory drawer: five saved facts and one fact that a model suggested, waiting for Save"></td>
</tr>
<tr>
<td align="center"><sub>Chat with Claude Code, then ask Codex for a second opinion in the same conversation…</sub></td>
<td align="center"><sub>…and keep the facts about you in one memory that every model gets.</sub></td>
</tr>
</table>

## Quick start

You need a Windows or Mac computer and an internet connection. You do not need to install anything else first. For Linux, see [Other ways to install](#other-ways-to-install).

1. **Download Mehteran.** Click this link: [Download Mehteran (zip file)](https://github.com/tolgabuyuktanir/Mehteran/archive/refs/heads/main.zip). Your browser saves the file `Mehteran-main.zip`, usually in the **Downloads** folder.
2. **Unpack the zip file.**
   - **Windows:** right-click `Mehteran-main.zip`, choose **Extract All…**, then click **Extract**.
   - **Mac:** double-click `Mehteran-main.zip`. If the `Mehteran-main` folder is already there, skip this step.
3. **Start Mehteran.** Open the unpacked `Mehteran-main` folder. If it contains a second `Mehteran-main` folder, open that one.
   - **Windows:** double-click `Open Mehteran.bat`. If "Windows protected your PC" appears, click **More info**, then **Run anyway**.
   - **Mac:** double-click `Open Mehteran.command`. If the Mac says that it cannot open the file, open **System Settings** → **Privacy & Security**, scroll down, click **Open Anyway** for `Open Mehteran.command`, and confirm. On older macOS versions: right-click the file, choose **Open**, then click **Open** again.

   A window with text opens. This is Mehteran's window: keep it open while you use Mehteran. The first start can take a minute or two. Then Mehteran opens in your browser.
4. **Choose your AI account.** Mehteran opens on the **Setup** tab and asks **Which AI account do you have?** Click one choice:
   - **Claude**: a Claude Pro or Max subscription.
   - **ChatGPT**: ChatGPT Plus or Pro.
   - **Google**: a Google account.
   - **No subscription**: a free model that runs on this computer. It is slower and needs enough memory.

   If you are not sure, choose the account that you already pay for. Mehteran then installs what it needs. This takes a few minutes.
5. **Sign in.** When the installation is finished, a sign-in button appears. Click it: **Sign in with Claude**, **Sign in with ChatGPT** or **Sign in with Google**. A window and a sign-in page in your browser open. Sign in there with your account. The Setup page updates by itself.
   - If you chose **No subscription**, click **Download the recommended model** instead. The button also shows the name of the model.
6. **Start your first run.** When you see **Setup is complete**, click **Go to workflows →**. Find the card **Work with a document**.
   - To try a short sample, click **Try with a sample document**.
   - To use your own file, click **Choose a document**, then **Choose a file**, and pick a PDF or Word file (for example a letter or a contract).

   Then click **Start the run**.
7. **Get the result.** Mehteran shows each step while it works. When the run is finished, the explanation appears under **Results**. To save it as a Word file, click **↓ Explanation (Word)**.

> [!TIP]
> To start Mehteran again later, double-click the same file (`Open Mehteran.bat` or `Open Mehteran.command`). Closing Mehteran's window stops Mehteran. To use another AI account, click **Change** on the **Setup** tab.

The [documentation](https://tolgabuyuktanir.github.io/Mehteran/docs/) explains everything else: settings, local models, schedules and the command line.

## Connect your AI

Mehteran uses an AI tool that you already have, and there is no Mehteran account to create. The **Setup** tab asks **Which AI account do you have?**, installs the tool and signs you in.

| You have | Choose on the Setup tab | Where the text goes |
|---|---|---|
| A Claude Pro or Max subscription | **Claude** (Claude Code) | Anthropic |
| A paid ChatGPT plan | **ChatGPT** (Codex CLI) | OpenAI |
| A Google account | **Google** (Antigravity CLI, free) | Google |
| No subscription | **No subscription**: a free model on this computer (Ollama) | Stays on this computer |
| LM Studio, llama.cpp or vLLM | **Local server (OpenAI-compatible)** | Stays on this computer |
| A Gemini API key | **Gemini CLI** (billed by the key) | Google |

Each tool's card on the Setup tab shows how much of its usage limit is left; the bottom of the side panel shows the same on every tab. With `auto` as a step's model, Mehteran picks the first tool of your model order that is installed, signed in and not billed by an API key. A step can also use a different model than the others: for example, Claude writes and Codex checks.

The optional local tools (Ollama, Tesseract OCR, Typst for PDF, Pandoc, whisper.cpp for speech to text, qpdf) are installed only when you ask, as pinned versions checked against SHA-256 sums.

## Subscriptions and the providers' terms

Mehteran starts the providers' own, unmodified command-line tools on your computer, signed in with your own account. It never reads, stores or forwards your sign-in.

**What Mehteran does by default:** scheduled and batch runs use only local models and tools with an API key. A step that would use a subscription or a free account is refused, with the reason, when the schedule is made or the batch starts; with the model `auto`, such tools are skipped. To allow subscriptions for these runs, turn on "Allow subscriptions and free accounts for scheduled and batch runs" under Setup → Order and permissions → Scheduled and batch runs. A run that you start yourself is not affected.

<details>
<summary><b>What the providers' terms say</b></summary>

- Anthropic's [Consumer Terms](https://www.anthropic.com/legal/consumer-terms), section 3.7, prohibit accessing the services "through automated or non-human means, whether through a bot, script, or otherwise". The exceptions are an Anthropic API key and uses that Anthropic explicitly permits.
- Claude Code's [legal page](https://code.claude.com/docs/en/legal-and-compliance) allows "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription". It also says: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code". Developers who build products "should use API key authentication".
- OpenAI documents `codex exec` for "repeatable workflows and pipelines" ([Codex CLI](https://developers.openai.com/codex/cli)). Its article on [Codex with a ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) does not address automation.
- Google's [Gemini CLI terms page](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html) says which terms apply to each sign-in type. It does not address automation.

So it is not clearly settled whether scheduled, batch or background runs on a consumer subscription are allowed. You are responsible for the use of your account. For heavy or unattended use (schedules, batches, the background), the providers recommend an API key: turn on "Allow an API key (billed)" for that tool under Setup → Order and permissions → Settings per tool. A local model (Ollama, LM Studio) has no such terms.

This is not legal advice. Checked on 24 November 2026; terms change.

</details>

## Other ways to install

The [Quick start](#quick-start) uses the zip file of the GitHub page (also on the page: **Code**, then **Download ZIP**). On every system, the launcher uses Python 3.11 or later; when the computer has none, Mehteran installs a private Python (uv) for itself on the first start (a minute or two). The interface opens in the browser at `http://127.0.0.1:8766/` and runs while its terminal window stays open. If the browser does not open by itself, open that address.

<details>
<summary><b>Linux</b></summary>

Unpack the zip file (or `git clone https://github.com/tolgabuyuktanir/Mehteran.git`), then run `./mehter ui` in a terminal in that folder.

</details>

<details>
<summary><b>With git</b></summary>

A copy made with `git clone` (macOS, Windows or Linux) stays up to date: the launcher runs `mehter update` before the interface starts (see [Updates](#updates)).

</details>

<details>
<summary><b>With npm</b></summary>

If Node.js 18 or later is on the computer (Claude Code, Codex and Gemini CLI are installed with it), one command is enough:

```
npx mehteran
```

The first run installs the source bundled with the npm release into `~/Mehteran` and opens the interface. The installer needs `tar`. Next time, run `npx mehteran` again. Every command works the same way: `npx mehteran templates` is `./mehter templates`. To use another folder, set `MEHTERAN_DIR`.

</details>

<details>
<summary><b>If macOS does not start the file</b></summary>

If you see "you do not have appropriate access privileges": open Terminal, type `sh ` (with a space), drag `Open Mehteran.command` into the Terminal window and press Enter.

</details>

## Command line

<details>
<summary><b>Commands, <code>mehter doctor</code> and <code>mehter eval</code></b></summary>

```
./mehter templates                                     list the templates
./mehter run <template or file> --input name=value     run a workflow
./mehter runs                                          the run history
./mehter update                                        bring a git copy up to date
./mehter doctor                                        check the installed AI tools (no model call)
./mehter eval [--model m] [--case id ...] [--out folder]   run the evaluation set
./mehter eval --compare before.json after.json         compare two evaluation reports
```

On Windows, use `mehter` instead of `./mehter`.

`mehter doctor` checks each installed AI tool without a model call. Every option that Mehteran passes must appear in the tool's `--help` (of its subcommand, for example `codex exec`). It also checks that Claude Code's `/usage` report can be read and whether Codex has a usage log. It prints one line per check. The exit code is 1 when a check failed. Run it after a tool update.

`mehter eval` runs the evaluation set in `evals/cases.json`: 7 cases over 6 core templates (`document-summary`, `meeting-minutes-actions`, `contract-risk-review`, `email-reply-draft`, `code-review`, `ask-your-documents`). One case asks a question that the document does not answer; one document hides an injected instruction. The runs make real model calls with the tools of the Setup tab, so they use your usage limits. Rules check each result: the output language, the required facts, forbidden text and the length. `--model` sets one model for every step of every case. The runs use a temporary data folder, so your run history stays clean. The report (JSON) goes to `<data>/evals/`. The checks are rules, not a judge: a passed case can still read badly.

</details>

## Updates

<details>
<summary><b>git, npm and zip copies; where the tools are installed</b></summary>

If you got the application with git (`git clone` or `gh repo clone`), `mehter update` brings it up to date. The launcher runs it each time before the interface starts. It fetches from GitHub and applies only a fast-forward merge. Without internet or a GitHub sign-in, or when the code was changed on this computer, it skips the update with a message, and Mehteran starts as it is.

For a new npm release, install it in a new folder with `MEHTERAN_DIR`; see [Updates](docs/en/start/install.md#updates). Later runs of `npx mehteran` start the existing copy.

If you downloaded a zip file, download the new zip. Mehteran's workflows and runs are kept outside the code folder, so they stay where they are.

Codex, Node.js and the PDF reader go into the application's own folder (`.runtime/`). Claude Code, Antigravity CLI and the private Python (uv) go into your user folder (`~/.local/bin`; Windows: under `%LOCALAPPDATA%`). To remove the application, delete its folder and Mehteran's data folder (see the docs).

</details>

## Run storage

<details>
<summary><b>Trash, cleaning up old runs and automatic maintenance</b></summary>

A deleted run goes to **Trash** on the **Runs** tab. Click **Restore** there to get it back. **Delete old runs…** deletes old runs and their files permanently. It also shows the size of Mehteran's data and the free disk space.

Add these optional settings to `configurations/engine.toml` in the data folder to enable automatic maintenance. Automatic deletion is off by default.

```toml
retain_runs_days = 90
retain_usage_days = 365
max_run_storage_gib = 10
```

Maintenance runs when the interface starts and once a day while it stays open. `retain_runs_days` permanently deletes old finished runs, including those in Trash. `retain_usage_days` clears old usage records. The storage limit is checked before admitting new runs. Active runs can still write output beyond it.

</details>

## The book translation

<details>
<summary><b>For computers that used the old book translation app</b></summary>

The book translation app is no longer part of Mehteran. A computer that used it (a book in `books/`, or a `config.toml` in the code folder) keeps it: when its code is missing, Mehteran puts it back once from the git history, in the same place. `./translate ui` (Windows: `translate ui`), the books, the settings and the instructions keep working. The translation app gets no more updates. A copy installed from npm or a zip file is not changed. New installations do not get the translation app.

</details>

## Documentation

The documentation is the same in three places: on the [website](https://tolgabuyuktanir.github.io/Mehteran/docs/) (with a search), in [docs/en](docs/en/README.md) on GitHub, and in Mehteran itself, where **User guide** at the bottom of the side panel opens it without the internet.

| | |
|---|---|
| **Start** | [Quick start](docs/en/start/quick-start.md) · [Install](docs/en/start/install.md) · [Connect your AI tools](docs/en/start/connect-ai.md) · [The providers' terms](docs/en/start/provider-terms.md) |
| **Chat and projects** | [Chat](docs/en/use/chat.md) · [Projects](docs/en/use/projects.md) · [The toolbox](docs/en/use/toolbox.md) · [Team](docs/en/use/team.md) · [The shared memory](docs/en/use/memory.md) |
| **Run workflows** | [Run a workflow](docs/en/use/run-a-workflow.md) · [Results](docs/en/use/results.md) · [Usage limits](docs/en/use/usage-limits.md) · [Local models](docs/en/use/local-models.md) |
| **Build** | [Build a workflow](docs/en/build/build-a-workflow.md) · [Step types](docs/en/build/step-types.md) · [The workflow file](docs/en/build/workflow-file.md) |
| **Help** | [Troubleshooting](docs/en/help/troubleshooting.md) · [Your data](docs/en/help/your-data.md) · [Security](docs/en/help/security.md) · [Command line](docs/en/help/command-line.md) |
| **Reference** | Every screen, setting, API route and limit: [the web interface](docs/en/reference/web-interface.md) and [the other reference pages](docs/en/README.md) |

## Development

<details>
<summary><b>Code, tests and releases</b></summary>

- Code: `mehteran/`, Python standard library only, with PyYAML vendored in `mehteran/_vendor/` (shared code such as the tool installer, document reading and the Word export is in `mehteran/common/`); the interface is plain JavaScript with no build step.
- Tests: `python3 -m unittest discover tests`. They use a fake AI tool and make no network calls. CI runs them on Ubuntu (Python 3.11 and 3.14), macOS and Windows (Python 3.12).
- The evaluation set (`evals/`, `mehter eval`) makes real model calls. CI does not run it.
- The npm package (`npx mehteran`) is in `npm/`. Its launcher installs the bundled source and starts Mehteran.
- To publish a release, use the following steps.
  1. Set the same new version in `npm/package.json` (`version`) and `mehteran/__init__.py` (`__version__`). The app displays the Python version. Put the version before it in `here` in `website/older-versions.json` and move the older one to `github` (the version menu of the website). Write what is new in `website/src/components/DocsHome.js` and at the top of `docs/en/README.md` and `docs/tr/README.md`. Commit the changes and merge them into `main`.
  2. Tag the release commit as `vX.Y.Z` and push the tag. Publish a GitHub release for that tag with release notes.
  3. With the tagged commit checked out, run `npm pack` in `npm/`. The package includes an archive of `HEAD`. Inspect the tarball, then publish that same file with `npm publish ./mehteran-X.Y.Z.tgz`.
  4. Run `npm view mehteran@X.Y.Z version` to confirm the package is available. npm can take a few minutes to show a newly published version.
- The documentation is Markdown in `docs/en/` and `docs/tr/`, in the order of `docs/sidebar.json`. The website is in `website/` ([Docusaurus](https://docusaurus.io)); it loads nothing from other servers. See [Development](docs/en/reference/development.md#the-documentation-and-the-website).

</details>

## What's new

- **January 2, 2027: version 0.5.0:** the next model takes over at a usage limit, two chats and a team work in one folder at the same time, and skills, plugins and hooks come with Mehteran. [What changed since 0.4.1](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.5.0)
- **January 1, 2027: version 0.4.1:** a safety fix for commands of Antigravity CLI, a card when the sandbox stops a command, and the reason for each model in a team. [What changed since 0.4.0](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.4.1)
- **December 31, 2026: version 0.4.0:** commands in a chat, with your approval; pictures in a chat; your own agents and ComfyUI models; workflows that start when a file arrives. [What changed since 0.3.0](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.4.0)
- **December 31, 2026:** your own tools without code: [any agent that speaks ACP](docs/en/use/own-agents.md) and [ComfyUI models](docs/en/use/own-models.md) for pictures and videos. A model can also draw a [picture in a chat](docs/en/reference/chat.md) on this computer, without a service.
- **December 31, 2026:** chats [run commands](docs/en/use/chat.md): each one waits for your answer, or "Auto" decides as in Claude Code. On macOS a sandbox keeps the commands in the folder and off the network.
- **December 31, 2026:** a workflow starts [when a file arrives in a folder](docs/en/reference/schedules.md), and comes in [from a web address](docs/en/reference/templates.md); a [problem report](docs/en/help/troubleshooting.md) without your keys.
- **December 30, 2026: version 0.3.0:** the Chat tab with a shared memory, projects and a team of models, connections, skills and hooks, Python steps, and results as Excel, PowerPoint and video. [What changed since 0.2.0](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.3.0)
- **December 30, 2026:** go on writing while a model replies: your messages wait in a [queue](docs/en/use/chat.md); a project says what its [memory](docs/en/reference/projects.md) has and helps to fill it.
- **December 29, 2026:** ask the chat [how to use Mehteran](docs/en/use/chat.md): the model answers from the user guide. A guided first run with a sample document, a [product tour](https://tolgabuyuktanir.github.io/Mehteran/#tour) on the website, and a new page about [the shared memory](docs/en/use/memory.md).
- **December 29, 2026:** new documentation: one page for each topic, with a search, on the [website](https://tolgabuyuktanir.github.io/Mehteran/docs/), on GitHub and inside Mehteran.
- **December 29, 2026:** [hooks](docs/en/reference/hooks.md): a command that runs by itself in a chat, such as a formatter or the tests, for every model, after you allowed it.
- **December 29, 2026:** [Python code](docs/en/reference/python-steps.md) in a sandbox, as a workflow step and in the chat; AI steps can use [connections and skills](docs/en/reference/step-connections.md).
- **December 29, 2026:** Setup starts with [one search](docs/en/reference/adding.md) for connections, plugins, skills and local tools, and models can use a map of a project's code.
- **December 28, 2026:** [the team](docs/en/reference/team.md) starts at once, and several models write at the same time, each in its own copy of the folder.
- **December 27, 2026:** [projects](docs/en/reference/projects.md) with undo; Codex, Antigravity CLI and local models work in a folder too.
- **December 22, 2026:** a video step makes a narrated, subtitled MP4 from pictures; an image step draws them with OpenAI, Gemini, a model's own diagram or this computer.
- **December 21, 2026:** results as Excel and PowerPoint, and PowerPoint files as input.
- **December 22, 2026:** the Mehteran band: each kind of step has its own player, from the standard bearer who brings the text to the Mehterbaşı who waits for your approval.
- **December 15, 2026:** a model on this computer gets the JSON Schema as its answer format, in JSON steps and in a team's plan.
- **December 15, 2026:** a condition no longer takes a branch silently when the AI step before it leaves out the line it reads.
- **December 13, 2026:** team mode: the results of finished tasks show while the others work; "Answer now" stops waiting for a slow task; a stopped team can still give its answer from the results it has.
- **December 5, 2026:** "Ask others" in the Chat tab: Claude Code can ask your other models while it writes a reply; the memory fits small local models, and a deleted fact is forgotten at once.
- **December 1, 2026:** team mode in the Chat tab: a lead model plans tasks for your other models, and nothing runs until you start the plan.
- **December 1, 2026:** the memory also reaches the AI steps of your workflows; with "Edit a folder", Claude Code changes files only inside that folder.
- **November 30, 2026:** the Chat tab: conversations that any of your models can continue, a shared memory, and messages sent on a schedule.
- **November 26, 2026:** describe a change to any workflow, and see the new steps before you save; one click from a template card to the visual editor.
- **November 25, 2026:** graphs and figures in results, drawn by Mehteran; hard exam practice sets with graphs; text defaults in the language of the interface (thanks to [@Daytonrad](https://github.com/Daytonrad), [#12](https://github.com/tolgabuyuktanir/Mehteran/pull/12)).
- **November 24, 2026:** version 0.2.0: setup in one question and one sign-in button, the Çini colours, all 18 interface languages complete, `mehter doctor` and `mehter eval`.
- **November 23, 2026:** the remaining usage of each AI tool, on every tab.

<details>
<summary>Detailed updates through December 15, 2026</summary>

For changes after December 15, see the [release notes](https://github.com/tolgabuyuktanir/Mehteran/releases) of version 0.3.0 and later.

- **December 15, 2026: JSON from local models.** A model on this computer (Ollama) now gets the JSON Schema as its answer format (Ollama's `format`): in an AI step with the answer format JSON, and when it is the Mehterbaşı that writes a team's plan. It can then write only JSON of that shape. In a test with qwen2.5 (7B) on the team plan, 1 of 7 answers without the format was broken JSON; with it, 7 of 7 were valid. Mehteran still checks every answer.
- **December 15, 2026: no silent branch.** Four built-in templates (answer key check, AP free-response grading, SAT math solving, request triage) choose a branch from a line that an AI step writes, such as `Disagreements: 2`. When a model left out that line or translated it, the condition took the "no problem" branch and the run ended without a warning. Now such a step has a **The answer must contain** check (`must_match`): without the line the model is asked once more, and then the step fails instead. The "the answer is yes" condition fails on an answer that is neither yes nor no, instead of counting it as no.
- **December 13, 2026: shorter waits in team mode.** While the team works, each finished task shows its result. Once a task has a result, **Answer now** stops the tasks that still run or wait, and the Mehterbaşı answers from the results so far. A team reply that was stopped or failed after some tasks finished offers **Write the answer from these results**: only the Mehterbaşı's answer is called again, and no task runs again. A stopped or timed-out Antigravity call no longer leaves its stored conversation (on Windows a stopped call still does). The tests pass on Windows again, and two processes that open a new data folder at the same time no longer fail.
- **December 5, 2026: ask other models.** With **Ask others** on in the composer, Claude Code can ask your other models up to 4 questions while it writes a reply, for example for a second opinion or a review. The questions and the answers are shown above the reply. The asked model sees only the question: not the conversation, the memory or your files. Ask others works at the level "Chat only", not with Team and not in scheduled messages; every question is a model call of its own. The memory changed too: a tool that continues its own session (Claude Code, Antigravity) starts a new session after you delete, turn off or edit a fact it was given, so it no longer remembers the old fact. The facts take at most a quarter of a model's context, so a full memory no longer crowds out the conversation on a small local model; the reply says how many facts were left out. [Chat](docs/en/reference/chat.md)
- **November 30, 2026: the Chat tab.** A fourth tab holds your conversations with the models. Mehteran keeps each conversation itself, so you can change the model on any message, and the new model gets the earlier messages too. **Memory** holds facts about you that every model you chat with receives; you can add, edit, turn off and delete them, and a model can suggest a fact when you allow it; no model gets it until you save it. The clock in the composer sends a message to the conversation on a schedule: on days at a time, every few hours, or once. A scheduled message follows the same rule as a scheduled run: it uses a subscription only when you allowed that on the Setup tab. With Claude Code and Antigravity CLI, a conversation can also read or edit one folder that you choose; Codex CLI, Gemini CLI and local models chat without access to a folder. A deleted conversation is removed at once: Trash, **Delete old runs…** and the storage limit do not cover conversations. [Chat, the memory and scheduled messages](docs/en/use/chat.md)
- **November 26, 2026: describe a change.** On a workflow's **Instructions** tab, write in a sentence what should change. A model writes the workflow again from its file and your sentence. The new steps show first, marked "New" and "Changed", with the removed steps named; nothing is saved until you choose **Save the change** (your own workflow) or **Save as my copy** (a built-in template, which never changes). A change keeps what you did not ask to change: every step keeps its model, the instructions keep their language and the canvas keeps its layout. The template cards have a **Visual editor** button. A step that waits for a usage limit now writes the reason to its log first.
- **November 25, 2026: figures in results.** A model can describe a graph or a geometric figure as data, and Mehteran draws it, in the page and in the HTML export; the model writes no drawing code. The exam practice set writes hard questions with graphs, solves each one without the answer key and fixes the questions where the two disagree. Text inputs can have a default per language. Thanks to [@Daytonrad](https://github.com/Daytonrad).
- **November 24, 2026: version 0.2.0.** The Setup tab starts with one question, **Which AI account do you have?**, and one sign-in button. New colours, after İznik tiles. All 18 interface languages are complete (16 of them were translated with AI tools; [help review yours](ROADMAP.md)). `mehter doctor` checks the installed AI tools without a model call, and `mehter eval` runs an evaluation set. The tests run on Windows too.
- **November 23, 2026: remaining usage.** Each AI tool's remaining usage shows as a bar with the time to its reset, on the Setup tab and in the header of every tab.
- **November 16, 2026: results on the page.** A run's first result shows formatted on its page, with a download for each file.
- **November 15, 2026: schedules, the background and browser steps.** Scheduled runs, a background service, read-only browser steps that search sites, and `npx mehteran`.

</details>

## Contributing

Mehteran is for people who do not write code, and you can help them without writing code too. **[ROADMAP.md](ROADMAP.md) lists things to do, each with a level and the skills it needs.** Many are small:

| | Who | How you can help |
|---|---|---|
| 🌍 | **You speak a language other than English** | Read the interface in your language and fix what sounds wrong. One fixed word is a good first pull request. |
| 🧩 | **You have a task you repeat** | Build it as a workflow and share it with everyone. |
| 🛠️ | **You write Python or JavaScript** | Updates for zip copies and describing a workflow by voice are waiting. |

To start, write a comment in the item's issue ([all open items](https://github.com/tolgabuyuktanir/Mehteran/issues?q=is%3Aopen+label%3A%22help+wanted%22)). For an idea of your own, open an issue with "I want to help". Questions are always welcome, also in [Discussions](https://github.com/tolgabuyuktanir/Mehteran/discussions). [CONTRIBUTING.md](CONTRIBUTING.md) shows how to run Mehteran from the source and the checks. Report security problems privately, as described in [SECURITY.md](SECURITY.md).

## Contributors

<a href="https://github.com/tolgabuyuktanir" title="@tolgabuyuktanir"><img src="https://github.com/tolgabuyuktanir.png?size=80" width="40" height="40" alt="@tolgabuyuktanir"></a>
<a href="https://github.com/Daytonrad" title="@Daytonrad"><img src="https://github.com/Daytonrad.png?size=80" width="40" height="40" alt="@Daytonrad"></a>

Your picture can be the next one. [Contributing ↑](#contributing)

## Cite

If you use Mehteran in your research or teaching, please cite it as:

```bibtex
@software{buyuktanir_mehteran_2026,
  author  = {Büyüktanır, Tolga},
  title   = {{Mehteran}: AI Workflows on Your Own Computer},
  year    = {2026},
  url     = {https://github.com/tolgabuyuktanir/Mehteran},
  license = {MIT}
}
```

<br>

<div align="center">

**If Mehteran saves you time, ⭐ star it so that others can find it.**

</div>

---

<div align="center">

<sub>Built with [PyYAML](https://pyyaml.org) (included in the code), and, when you install them, [Playwright MCP](https://github.com/microsoft/playwright-mcp), which drives the browser steps, [Poppler](https://poppler.freedesktop.org), which reads a PDF's text, [qpdf](https://qpdf.sourceforge.io), which repairs a damaged PDF, [Tesseract](https://github.com/tesseract-ocr/tesseract), which reads scans, [whisper.cpp](https://github.com/ggml-org/whisper.cpp), which writes down recordings, [Typst](https://typst.app), which makes PDFs, [Pandoc](https://pandoc.org), which makes EPUB files and Word equations, [Ollama](https://ollama.com), which runs local models, [graphify](https://github.com/Graphify-Labs/graphify), which maps a project's code, and [uv](https://github.com/astral-sh/uv), which brings Python when the computer has none. Thanks to their authors.</sub>

[MIT](LICENSE) © 2026 Tolga Büyüktanır · [Website](https://tolgabuyuktanir.github.io/Mehteran/) · [Docs](https://tolgabuyuktanir.github.io/Mehteran/docs/) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Discussions](https://github.com/tolgabuyuktanir/Mehteran/discussions)

<sub>Mehteran is an independent project. It is not affiliated with, endorsed by or sponsored by Anthropic, OpenAI or Google. Claude and Claude Code are trademarks of Anthropic; Codex and ChatGPT are trademarks of OpenAI; Gemini and Antigravity are trademarks of Google. Other names are trademarks of their owners.</sub>

</div>
