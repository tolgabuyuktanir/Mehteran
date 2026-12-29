# Mehteran documentation

[Run your first workflow](use/run-a-workflow.md) · [Build a workflow](build/build-a-workflow.md) · [Troubleshoot](help/troubleshooting.md)

Everything you need to install Mehteran, connect your AI tools, run and build workflows. The [full reference](reference/web-interface.md) has every detail, the API and the internals.

## Why Mehteran

**Mehteran runs your AI jobs for you, the same way every time.**

You already use Claude, ChatGPT or Gemini. But each time, you paste the document, write the prompt again, check the answer yourself and copy it into Word. In Mehteran, you set up these steps once, as a workflow. After that: choose your files, click **Start the run**, and get the finished file.

|  | In a chat window | In Mehteran |
|---|---|---|
| **A job that you repeat** | You write the prompt again each time | One click runs the same steps |
| **Many files** | One at a time, by hand | Read in parallel; up to 50 files in one go |
| **Is the answer correct?** | You check it yourself | A separate step checks it against the source; important steps wait for your approval |
| **The result** | Text that you copy | A Word, PDF or HTML file; every run is kept |
| **The instructions** | Lost in an old conversation | Plain text that you can read and change |

- **No extra bill.** Mehteran is free. It uses the AI subscription that you already pay for, or a free model on your computer.
- **Your files stay with you.** No Mehteran account, no Mehteran server. Text goes only to the AI tool that you choose.
- **Ready to use.** 78 workflows for documents, research, exams, business and software. Or describe your own in one sentence.

## Overview

Mehteran runs AI workflows on your computer. A workflow is a series of connected steps: read a document, ask a model, check the answer, ask a person, save a file. Mehteran calls the AI through the command-line tools of your existing subscriptions (Claude Code, Codex, Antigravity CLI) or through models on this computer (Ollama, LM Studio, llama.cpp). It keeps no keys and no accounts of its own.

- **Workflow**: A graph of steps, saved as one YAML file. You build it on a canvas or write it by hand.
- **Step**: One box of the workflow: read a document, ask a model, a condition, a loop, an approval, a merge or an export.
- **Template**: A ready-made workflow that comes with Mehteran (78 of them). Open one and save it as your own to change it.
- **Run**: One execution of a workflow with your inputs. It keeps a frozen copy of the workflow, every prompt and every result.
- **AI tool**: The program that calls a model: Claude Code, Codex, Antigravity CLI, Gemini CLI, Ollama or a local server.

The interface has four tabs: **Workflows** (the library and the editor), **Runs** (the history and live runs), **Chat** (conversations with the models; see [Chat, the memory and scheduled messages](use/chat.md)) and **Setup** (the AI tools and local tools).

## All pages

### Get started

- [Quick start](start/quick-start.md)
- [Install: details and other ways](start/install.md)
- [Connect your AI tools](start/connect-ai.md)
- [Subscriptions and the providers' terms](start/provider-terms.md)

### Use Mehteran

- [Run a workflow](use/run-a-workflow.md)
- [Results and history](use/results.md)
- [Chat](use/chat.md)
- [The shared memory](use/memory.md)
- [Usage limits and switching models](use/usage-limits.md)
- [Local models and tools](use/local-models.md)
- [Social video series](use/video-series.md)
- [Languages](use/languages.md)

### Build workflows

- [Build your own workflow](build/build-a-workflow.md)
- [Step types](build/step-types.md)
- [The workflow file](build/workflow-file.md)

### Help

- [Troubleshooting](help/troubleshooting.md)
- [Where your data is](help/your-data.md)
- [Privacy and security](help/security.md)
- [Command line](help/command-line.md)

### Reference: the app

- [Start and update](reference/launch.md)
- [Web interface](reference/web-interface.md)
- [Building a workflow in the app](reference/building-workflows.md)
- [The band: a player for each step](reference/the-band.md)
- [Reading and editing results](reference/reading-results.md)
- [Run history, batches and sharing](reference/run-history.md)
- [Languages and translations](reference/languages.md)

### Reference: chat

- [Conversations](reference/chat.md)
- [Projects](reference/projects.md)
- [Connections](reference/connections.md)
- [Skills](reference/skills.md)
- [Plugins](reference/plugins.md)
- [Hooks](reference/hooks.md)
- [Adding and finding](reference/adding.md)
- [Memory](reference/memory.md)
- [Team](reference/team.md)
- [Local models with tools](reference/local-models-with-tools.md)
- [Suggestions](reference/suggestions.md)
- [Scheduled messages](reference/scheduled-messages.md)
- [Undo of file changes](reference/undo.md)
- [Chat routes](reference/chat-api.md)

### Reference: AI tools

- [AI tools (providers)](reference/providers.md)
- [Local models and local tools](reference/local-tools.md)
- [Usage, model switching and logs](reference/usage-and-logs.md)
- [Rules for unattended runs](reference/provider-terms.md)

### Reference: workflows

- [Workflow file reference](reference/workflow-file.md)
- [How a run works](reference/how-a-run-works.md)
- [Built-in templates](reference/templates.md)
- [Browser agent steps](reference/browser-agent.md)
- [Connections and skills in AI steps](reference/step-connections.md)
- [Python code steps](reference/python-steps.md)
- [Schedules and the background](reference/schedules.md)

### Reference: system

- [Command line reference](reference/command-line.md)
- [The data folder](reference/data.md)
- [Security design](reference/security.md)
- [Shared code](reference/shared-code.md)
- [Development](reference/development.md)
- [The book translation](reference/book-translation.md)
