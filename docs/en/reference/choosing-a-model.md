# Choosing a model

Mehteran describes every model, agent and capability with a **card**. The **resolver** reads the cards and gives the parts that can do a piece of work, in your order, with a reason for each part that cannot.

**In the architecture:** Resolver ([the parts](architecture.md#the-parts)). **Code:** `mehteran/cards.py`, `mehteran/agents.py`, `mehteran/resolver.py`. **How to use it:** [Usage limits and switching models](../use/usage-limits.md).

## Your choice comes first

| You choose | What happens |
|---|---|
| **A model by name** | Only this model is looked at. When it cannot be used, you read why. No other model takes its place without your word |
| **Automatic** | The first model of your order that can be used does the work |
| **Team** | The lead gets the list of models that can be used. It chooses one for each task and says why |

There are four automatic choices: `auto`, `auto:fast`, `auto:strong` and `auto:local`. What they take from each tool is in [AI tools](providers.md).

The one exception to the first row is a setting of yours: under Setup → Order and permissions you can allow that a chat is [handed over](handover.md) also when you chose the model by name.

## Cards

A card only describes. It starts nothing.

| Field | What it says | Values |
|---|---|---|
| `kind` | What the part is | `agent`, `model`, `capability` |
| `socket` | How it is reached | `builtin`, `acp` for an agent, `comfyui` for pictures and video |
| `runs` | Where the text goes | `local`, `cloud`, `unknown` |
| `cost` | What a call costs | `free`, `subscription`, `paid`, `unknown` |
| `access` | What an agent or model can do in a folder | `chat`, `read`, `edit` |
| `trust` | Whether it was tried | `builtin`, `verified`, `unverified` |
| `reads` | What it takes as input | `text`, `image`, `audio`, `video` |

**What is not known counts as the strictest value.** `runs: unknown` is treated as the cloud, and `cost: unknown` as paid.

The cards of Claude Code, Codex, Antigravity CLI, Gemini CLI and the local models come from their [adapters](providers.md). Nothing about them is written down twice.

## How the order is made

For an automatic choice:

1. Mehteran takes the models of your order. Without an order of yours it is Claude Code, Codex, Antigravity, Ollama, and then a local server with the OpenAI API.
2. Tools that are not installed or not signed in are left out, and so are tools that an API key would bill.
3. The [policy](requests-and-policy.md#what-the-policy-checks) is asked for each one that is left. It answers with nothing, or with a reason.
4. A tool with a usage limit that is known from an earlier call goes to the end. In a chat [handover](handover.md) such a tool is left out altogether.
5. The first model does the work. The others stay as replacements, in this order.

The resolver gives no points and calls no model: the same input always gives the same answer. For a request with `privacy: local`, every automatic choice becomes `auto:local`.

For pictures and video the resolver looks for the capability, such as `image.generate`, and puts parts on this computer before those on the internet.

## Adding a new AI

A new AI needs a card, not new code, when it speaks a socket that Mehteran knows:

| What you add | Socket | How |
|---|---|---|
| An agent | `acp`, the Agent Client Protocol | [Your own agents](../use/own-agents.md) |
| A model for pictures or video | `comfyui` | [Your own models](../use/own-models.md) |
| A text model on this computer | Ollama, or a server with the OpenAI API | [Local models](../use/local-models.md) |

**An agent or a ComfyUI card is tried first.** It starts as `unverified`. The trial makes one small result and finds out what no file can prove:

- For an agent: whether it asks before it changes a file or runs a command. One that did not ask gets no folder.
- For a model: where it runs and what it costs.

When the files of the card or the version of the agent change, the trial no longer counts. A trial shows how a part behaves. It does not prove that the program is safe: an agent runs with your rights.

Nobody can tell where an added agent sends the text. So it works only where you chose it by name: never with `auto`, for a task of a team, or where only this computer is allowed.

## What is stored

| File in the data folder | Holds |
|---|---|
| `configurations/cards/<id>.json` | The card: name, socket, how to reach it. Never a key |
| `configurations/cards/<id>.workflow.json` | For ComfyUI: the workflow that it runs |
| `configurations/card-states.json` | The result of the trial, and whether the card is off |

## See also

- [Requests and policy](requests-and-policy.md): the questions that decide
- [AI tools](providers.md): the adapters and the automatic choice
- [Team](team.md): how the lead gives out tasks
