# Connect your AI tools

Mehteran leads, your AI tools do the work. It starts the providers' own programs (Claude Code, Codex, Antigravity CLI) with your account, or a model on this computer. This page shows how to connect them, which one Mehteran chooses, and how it avoids surprise bills.

## The first account

On the first start, the **Setup** tab asks **Which AI account do you have?**

1. Choose **Claude**, **ChatGPT**, **Google** or **No subscription** (a free model on this computer).
2. Mehteran puts that tool first in the model order. It installs the tool and the PDF reader; for **No subscription**, Ollama and the PDF reader.
3. Click the sign-in button, for example **Sign in with Claude**. A window and a sign-in page in your browser open; the Setup page updates by itself. Without a subscription, click **Download the recommended model (…)**: it fits the memory of the computer.
4. The page shows **Setup is complete** and "Account: … · **Change**". **Change** asks the question again.

## More than one tool

Open **Setup** → **AI accounts**. Every tool that is ready there can be used in chats, projects and workflows.

- **A tool that is not ready** has an **Install** button or its sign-in button. **Install missing tools** installs what your account needs, with the PDF reader.
- **A tool that is ready** shows its name, the account it uses and how much of its usage limit is left. **Test** makes one short call. The rest is under **Details**.
- **"API key (billed)"** marks a tool whose calls cost money.
- **Your own agents**, under the tools, adds any other tool that speaks the Agent Client Protocol (see [Your own agents](../use/own-agents.md)).

## Who bills, and where your text goes

| Tool | Billing shown | Text goes to |
|---|---|---|
| Claude Code | Subscription (Claude Pro / Max) | Anthropic |
| Codex CLI | Subscription (a paid ChatGPT plan) | OpenAI |
| Antigravity CLI | Free Google account | Google |
| Gemini CLI | API key (billed). Personal Google accounts can no longer sign in to Gemini CLI; the free Google path is Antigravity CLI. | Google |
| Ollama | Local | This computer |
| Local server (LM Studio, llama.cpp, vLLM) | Local | This computer |

Some local servers pass the text on to an internet service, for example LiteLLM with a cloud model. In that case, tick **This server sends the text on to an internet service** where you enter its address. The server then no longer counts as local. Ollama's cloud models do not count as local either.

What the providers' terms say about automatic use is on the page [Subscriptions and the providers' terms](provider-terms.md).

## No surprise bills

Mehteran removes the API key variables (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` and the others) from every model call. So a tool cannot bill an API account by accident.

To use an API key on purpose, turn on **Allow an API key (billed)** for that tool under **Setup** → **Order and permissions** → **Settings per tool**. Then choose the tool by name where you need it: the automatic choice never takes a tool that bills an API key.

A tool can also store a key itself, for example after a Codex sign-in with an API key. Its card then shows "API key (billed)".

## Automatic model choice

A chat or a step can leave the choice of the model to Mehteran. In the lists this is called **Automatic**; in a workflow file it is `auto`. Mehteran goes through your **Model order** from the top and takes the first model that can do the work and may be used:

1. Its tool is installed and signed in.
2. It does not bill an API key.
3. It fits the limits of the request, for example **Only models on this computer**.
4. Its usage limit is not used up. A tool that waits for its reset goes to the end.

You set the order under **Setup** → **Order and permissions** → **Model order**. Without your own order it is: Claude Code, Codex, Antigravity CLI, Ollama, the local server.

| Choice | In a file | What it takes |
|---|---|---|
| **Automatic** | `auto` | The first usable model of the order |
| **Automatic · fast** | `auto:fast` | The tool's fast model, or a low thinking level |
| **Automatic · strong** | `auto:strong` | The tool's strong model, or a high thinking level |
| **Automatic · local only** | `auto:local` | Only a model on this computer |

A run keeps the choice that was made at its start, so a resumed run uses the same models. When a tool reaches its usage limit, the next model of the order can go on. A model that you chose by name is not replaced silently: see [Usage limits and switching models](../use/usage-limits.md).

## Calls at once

Each tool has a limit for calls at the same time, over all chats and runs.

| Tool | At once |
|---|---|
| Claude Code, Codex CLI, Gemini CLI | 2 |
| Antigravity CLI, Ollama, local server | 1 |

Change it with **At once** under **Setup** → **Order and permissions** → **Settings per tool** (1 to 8). A single run makes at most 4 model calls at the same time.

## The parts of Setup

The first page of the tab starts with a search: find a connection, plugin, skill or local tool, or paste an address or an install command. Under it stand all parts, each with its state, for example "5 of 8 installed".

| Group | Part | What it is for |
|---|---|---|
| **Models** | **AI accounts** | The AI tools and your own agents |
| | **Local models** | Ollama and its models ([Local models and tools](../use/local-models.md)) |
| | **Order and permissions** | The model order, the settings per tool, the permission for scheduled and batch runs, a local server |
| **Abilities** | **Connections**, **Skills**, **Plugins**, **Hooks** | What you add once for every model ([The toolbox](../use/toolbox.md)) |
| **This computer** | **Local tools** | The PDF reader (**Required**) and the optional tools |
| | **Background running** | Mehteran starts by itself when you sign in to the computer, so that scheduled runs start on time |
| | **Image and video services** | API keys for the image step and the [Social video series](../use/video-series.md), and [your own ComfyUI models](../use/own-models.md) |
