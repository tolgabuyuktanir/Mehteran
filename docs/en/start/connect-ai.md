# Connect your AI tools

On the first start, the **Setup** tab asks **Which AI account do you have?**: **Claude**, **ChatGPT**, **Google** or **No subscription** (a free model on this computer). Mehteran puts that tool first in the model order and installs what it needs: the tool and the PDF reader (for **No subscription**, Ollama). Then one button signs you in (**Sign in with Claude**, **Sign in with ChatGPT** or **Sign in with Google**): a window and a sign-in page in your browser open, and the page updates by itself. Without a subscription, **Download the recommended model (…)** downloads a model that fits the computer's memory. At the end the page shows **Setup is complete** and "Account: … · **Change**"; **Change** asks the question again.

The part **AI accounts** shows one row per AI tool. A row shows whether the tool is installed and signed in, the account it uses, and how much of its usage limit is left. Only "API key (billed)" is marked as a caution. A tool that is ready shows its name, one status line and **Test**; the rest is under **Details**. A tool that is not ready has an install button and its sign-in buttons (for example **Sign in with Claude**). **Install missing tools** installs the tool of your account and the PDF reader. Under the rows, **Your own agents** adds any other tool that speaks the Agent Client Protocol (see [Your own agents](../use/own-agents.md)).

The first page of the tab starts with a search: find a connection, plugin, skill or local tool, or paste an address or an install command. Under it stand all parts, in three groups: **Models**, **Abilities** and **This computer**. The page shows the state of each part under its name, for example "5 of 8 installed".

- **Order and permissions**: the settings of the automatic model choice, in four parts. **Model order** lists the models in the order that `auto` tries them, with the current automatic choice below; **Fast, strong and local-only choices** shows the other automatic choices. **Settings per tool** has, for each tool, **At once** (the calls it may make at the same time) and **Allow an API key (billed)**. **Scheduled and batch runs** has the permission for subscriptions (see [Subscriptions and the providers' terms](provider-terms.md)). **Local server (OpenAI-compatible)** is the fourth part.
- **Background running**: Mehteran starts by itself when you sign in to the computer, so that scheduled runs start on time.
- **Local tools**: the optional tools of this computer (see [Local models and tools](../use/local-models.md)). The PDF reader comes first and is marked **Required** while it is missing.
- **Local models**: Ollama and its models (see the same section).
- **Image and video services**: the API keys of the image step (OpenAI, Gemini) and of the [Social video series](../use/video-series.md) template. Here you also add [your own ComfyUI models](../use/own-models.md).

| Tool | Billing shown | Text goes to |
|---|---|---|
| Claude Code | Subscription (Claude Pro / Max) | Anthropic |
| Codex CLI | Subscription (a paid ChatGPT plan) | OpenAI |
| Antigravity CLI | Free Google account | Google |
| Gemini CLI | API key (billed). Personal Google accounts can no longer sign in to Gemini CLI; the free Google path is Antigravity CLI. | Google |
| Ollama | Local | This computer |
| Local server (LM Studio, llama.cpp, vLLM) | Local | This computer |

## No surprise bills

Mehteran removes the API key variables (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` and the others) from every model call, so a tool cannot bill an API account by accident. To use an API key on purpose, turn on **Allow an API key (billed)** for that tool under Setup → **Order and permissions** → **Settings per tool**. A key that a tool stores itself (for example a Codex API-key login) is shown on its card as "API key (billed)".

## Automatic model choice

A step's model can be `auto`. When a run starts, Mehteran picks the first tool of your **Model order** that is installed, signed in and not billed by an API key. Without your own order it uses Claude Code, Codex, Antigravity, Ollama. Variants:

- `auto:fast`: the tool's fast model or a low thinking level.
- `auto:strong`: the tool's strong model or a high thinking level.
- `auto:local`: only a model on this computer.

A tool whose usage limit has not reset yet goes to the end of the order. The choice is frozen into the run, so a resumed run uses the same models.

## Calls at once

Each tool has a limit of calls at the same time over all runs (Claude Code and Codex 2, Antigravity 1, Ollama 1). Change it with **At once** under Setup → **Order and permissions** → **Settings per tool**. A single run makes at most 4 model calls at the same time.
