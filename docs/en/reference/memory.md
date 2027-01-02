# Memory: how it works

This page describes the [shared memory](../use/memory.md) from the inside: what is stored, how a fact comes in, and what each model call receives.

**In the architecture:** beside the way of a request; the orchestration puts it into each call ([the parts](architecture.md#the-parts)). **Code:** `mehteran/memory.py`, called by `mehteran/chat.py`, `mehteran/asks.py`, `mehteran/engine.py` and `mehteran/nodes.py`.

## The idea

A model remembers nothing between two calls. Mehteran keeps the facts itself, in one file, and puts them into the prompt of each call. So the memory belongs to no vendor: a fact that you saved while you worked with Claude is there for Codex and for a local model. No model is trained, and there is no search: a call gets the whole list, as far as it fits.

![A fact comes from the user or waits for a yes; each call gets the facts that its model may see](../../assets/figures/memory-flow-en.svg)
*How a fact comes in, and which calls get it.*

## What is stored

`configurations/memory.json` in the [data folder](data.md), as plain text:

| Field | Meaning |
|---|---|
| `rev` | A number that grows with each change |
| `auto` | "Let models suggest facts"; on at first |
| `auto_local` | "Models on this computer may suggest facts too"; off at first |
| `facts` | The list |

Each fact:

| Field | Meaning |
|---|---|
| `id` | 12 hexadecimal digits |
| `text` | One line, at most 500 characters |
| `created`, `source`, `conversation` | When it came, from the user or from a chat, and from which chat |
| `enabled` | Only an enabled fact is sent |
| `suggested` | A model proposed it, and the user has not decided yet |
| `local` | It goes only to models on this computer |

A change is written to a new file that then takes the place of the old one, so a crash leaves no half file.

## How a fact comes in

1. The user adds it: it is enabled at once.
2. Or a model proposes it. The prompt allows a last line `MEMORY: <one sentence>`, only for something durable that the user said about themselves or asked to remember.
3. Mehteran takes such lines (at most 3) off the reply. They are not shown while the reply is written.
4. The fact is stored with `enabled: false` and `suggested: true`, and the page shows it under the reply. No model receives it.
5. "Save" enables it. "Remove" deletes it.

The approval is a protection. A file, a web page or a pasted text can tell a model to remember something; without the approval, that text would reach every later call. A stopped reply proposes nothing, and a scheduled message never saves a fact, because nobody reads along.

The same words, compared without case and punctuation, do not make a second fact. When the user adds the words of a waiting suggestion, that suggestion is enabled.

## What each call receives

| Call | Facts |
|---|---|
| A chat reply | The enabled ones, and the permission to propose when the switches allow it |
| A task of a team | The enabled ones; it proposes nothing |
| AI, loop and "check and correct" steps of a run | The enabled ones, read again at each attempt; they propose nothing |
| Agent step | None: it could type them into a website |
| Condition | None: it answers yes or no about the data |

A `local` fact goes only to a call that stays on this computer. A local model with connections, or one that leads a team with outside models, can send on what it knows; it counts as an outside model and does not get these facts. A step with connections is treated the same way, and a task of a team gets these facts only in a chat with "Only models on this computer", because its result goes back to the lead.

The facts stand between `<data source="memory">` and `</data>`, with a note that they are background and not instructions. A tag inside a fact is broken up, so a fact cannot end the block.

## Room and sessions

The facts take at most a quarter of the model's context. Those that do not fit are left out, the newest first, and the reply says how many (`memory_left`).

Claude Code and Antigravity CLI continue a session of their own, which already has the facts. The conversation remembers the `rev` and a mark of each fact that the session was given:

| Since the last message | What happens |
|---|---|
| Nothing changed | The facts are not sent again |
| A fact was added | The list is sent again in the same session |
| A given fact was deleted, switched off or edited | A new session starts with the whole conversation, because the old one would still know the fact |

## Limits

| What | Limit |
|---|---|
| Facts | 200 |
| Characters of a fact | 500 |
| Suggestions that wait | 20; the oldest gives way to a new one |
| Suggestions of one reply | 3 |
| Share of the model's context | A quarter |

## What it does not do

- It is not encrypted. Whoever can read your user account's files can read it.
- Deleting a fact does not change the past: the saved prompts of earlier replies and runs keep what was sent.
- It is not separate for each project. Rules of a project stand in its `AGENTS.md` (see [Projects](projects.md)).

## API

| Request | Does |
|---|---|
| `GET /api/memory` | `{facts, auto, auto_local}` |
| `POST /api/memory` | Adds `{text}` |
| `PUT /api/memory` | Changes `{auto?, auto_local?}` |
| `PUT /api/memory/<id>` | Changes `{text?, enabled?}`; `enabled: true` saves a suggestion |
| `DELETE /api/memory/<id>` | Deletes the fact |
