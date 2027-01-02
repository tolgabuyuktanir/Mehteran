# Mehteran documentation

[Start a chat](use/chat.md) · [Make a project](use/projects.md) · [Run your first workflow](use/run-a-workflow.md) · [Troubleshoot](help/troubleshooting.md)

The documentation has three parts:

- **Guide**: install Mehteran, connect your AI tools, chat, run your projects, and run and build workflows.
- **Technical**: how Mehteran works inside. It begins with the [architecture](reference/architecture.md) and follows a request from your message to the result.
- **Reference**: every setting, field, command and limit, such as the [web interface](reference/web-interface.md) and the [workflow file](reference/workflow-file.md).

**New in version 0.5.0:** [handover to the next model](reference/handover.md), [several chats in one folder](reference/parallel-work.md), [a library of skills, plugins and hooks](use/toolbox.md#what-comes-with-mehteran), and [the architecture in animated figures](reference/architecture.md). These pages describe the newest version; the [website](https://tolgabuyuktanir.github.io/Mehteran/docs/) has the older ones in its version menu.

## Why Mehteran

**All your AI tools in one place, on your computer.**

You already use Claude, ChatGPT or Gemini, each in its own app. In Mehteran they work together, with the subscriptions that you already have:

- **Chat with every model in one conversation.** Start with Claude Code, ask Codex for a second opinion, and go on with a model on this computer. Each one gets what was said before. → [Chat](use/chat.md)
- **Run your projects.** A project is a folder on your disk with its chats. Its rules, its status and its decisions are plain files that every model reads. The models work in the folder in the mode that you choose, and you can undo each change. → [Projects](use/projects.md)
- **Turn a job that you repeat into a workflow.** Set up the steps once: read the documents, ask a model, check the answer, approve, save a Word file. After that, one click does the job. → [Run a workflow](use/run-a-workflow.md)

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

## How it works

A mehter is the Ottoman military band, and Mehteran leads your AI tools like one: it plays nothing itself, it gives the sign. The AI tools do the work, each in its own way. Mehteran decides which one may play, starts it, watches it and keeps the result.

Whatever you start, a message, a run or a schedule, becomes a **request** and takes the same way: your order and your rules choose the tool, its adapter starts it, and the result comes back with its origin. So a rule on privacy or cost holds everywhere. → [Architecture](reference/architecture.md)

## Overview

Mehteran works with the command-line tools of your existing subscriptions (Claude Code, Codex, Antigravity CLI) or with models on this computer (Ollama, LM Studio, llama.cpp). It keeps no keys and no accounts of its own.

- **Chat**: A conversation with the models. The model can change on every message.
- **Project**: A folder on your disk with its chats. `AGENTS.md` (the rules) and `docs/status.md` (where the work stands) go to every model of the project.
- **Mode**: What a model may do in the folder: only read, plan, change files, or also run commands with your approval.
- **Workflow**: A graph of steps, saved as one YAML file: read a document, ask a model, check the answer, ask a person, save a file. You build it on a canvas or describe it in a sentence.
- **Template**: A ready-made workflow that comes with Mehteran (78 of them). Open one and save it as your own to change it.
- **Run**: One execution of a workflow with your inputs. It keeps a frozen copy of the workflow, every prompt and every result.
- **AI tool**: The program that calls a model: Claude Code, Codex, Antigravity CLI, Gemini CLI, Ollama or a local server.

The interface has four tabs: **Workflows** (the library and the editor), **Runs** (the history and live runs), **Chat** (conversations and projects; see [Chat](use/chat.md)) and **Setup** (the AI tools, the toolbox and local tools).

## All pages

### Get started

- [Quick start](start/quick-start.md)
- [Install: details and other ways](start/install.md)
- [Connect your AI tools](start/connect-ai.md)
- [Subscriptions and the providers' terms](start/provider-terms.md)

### Chat and projects

- [Chat](use/chat.md)
- [Projects](use/projects.md)
- [The toolbox: connections, skills, plugins and hooks](use/toolbox.md)
- [Team](use/team.md)
- [The shared memory](use/memory.md)

### Run workflows

- [Run a workflow](use/run-a-workflow.md)
- [Results and history](use/results.md)
- [Social video series](use/video-series.md)

### Build workflows

- [Build your own workflow](build/build-a-workflow.md)
- [Step types](build/step-types.md)
- [The workflow file](build/workflow-file.md)

### Models and languages

- [Usage limits and switching models](use/usage-limits.md)
- [Local models and tools](use/local-models.md)
- [Your own models (ComfyUI)](use/own-models.md)
- [Your own agents (ACP)](use/own-agents.md)
- [Languages](use/languages.md)

### Help

- [Troubleshooting](help/troubleshooting.md)
- [Where your data is](help/your-data.md)
- [Privacy and security](help/security.md)
- [Command line](help/command-line.md)

### Technical: the way of a request

- [Architecture](reference/architecture.md)
- [Requests and policy](reference/requests-and-policy.md)
- [Choosing a model](reference/choosing-a-model.md)

### Technical: the work

- [How a run works](reference/how-a-run-works.md)
- [Parallel work from the inside](reference/parallel-work.md)
- [Handover at a usage limit](reference/handover.md)

### Technical: context and safety

- [Memory: how it works](reference/memory.md)
- [Security design](reference/security.md)

### Technical: the code

- [Development](reference/development.md)
- [Shared code](reference/shared-code.md)
- [Chat routes](reference/chat-api.md)

### Reference: the app

- [Start and update](reference/launch.md)
- [Web interface](reference/web-interface.md)
- [Command line reference](reference/command-line.md)
- [Languages and translations](reference/languages.md)

### Reference: chat and projects

- [Conversations](reference/chat.md)
- [Projects](reference/projects.md)
- [Team](reference/team.md)
- [Scheduled messages](reference/scheduled-messages.md)
- [Suggestions](reference/suggestions.md)
- [Undo of file changes](reference/undo.md)

### Reference: workflows

- [Workflow file reference](reference/workflow-file.md)
- [Building a workflow in the app](reference/building-workflows.md)
- [Built-in templates](reference/templates.md)
- [The band: a player for each step](reference/the-band.md)
- [Browser agent steps](reference/browser-agent.md)
- [Python code steps](reference/python-steps.md)
- [Connections and skills in AI steps](reference/step-connections.md)
- [Schedules and the background](reference/schedules.md)

### Reference: results and data

- [Reading and editing results](reference/reading-results.md)
- [Run history, batches and sharing](reference/run-history.md)
- [The data folder](reference/data.md)

### Reference: AI tools and models

- [AI tools (providers)](reference/providers.md)
- [Local models and local tools](reference/local-tools.md)
- [Local models with tools](reference/local-models-with-tools.md)
- [Usage, model switching and logs](reference/usage-and-logs.md)
- [Rules for unattended runs](reference/provider-terms.md)

### Reference: the toolbox

- [Adding and finding](reference/adding.md)
- [Connections](reference/connections.md)
- [Skills](reference/skills.md)
- [Plugins](reference/plugins.md)
- [Hooks](reference/hooks.md)
