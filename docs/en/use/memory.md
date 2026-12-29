# The shared memory

You tell Mehteran something about yourself once, and every model knows it: Claude, Codex, a model on this computer. The memory is a short list of facts that Mehteran keeps and gives to each model with your message. You see the whole list, and nothing enters it without you.

Good facts are short and stay true for a long time:

- I write my reports in Turkish.
- I teach physics in a high school.
- Give me code examples in Python.

## Add a fact yourself

1. Open the **Chat** tab and choose **Memory**.
2. Write one fact in one sentence.
3. Click **Add**. The next message to any model takes it along.

In the same list you edit a fact, switch it off for a while, or remove it.

## Save what a model suggests

When you say something lasting about yourself, or ask a model to remember something, it can suggest a fact. You see it under the reply as **Suggested for memory**. Until you choose **Save**, no model receives it. If you do nothing, nothing happens.

- **Let models suggest facts**, in **Memory**, turns the suggestions off and on.
- **Models on this computer may suggest facts too** is off at first, because small models suggest a fact after many replies.

## Who receives the facts

| Where | Receives the memory? |
|---|---|
| Every model in the chat, also in a project | Yes |
| The team: the lead and each task | Yes |
| AI, loop and "check and correct" steps of a workflow | Yes |
| Agent steps (they work in a browser) and conditions | No |

A fact that a model suggested in a chat with **Only models on this computer** stays on this computer: only local models receive it. It is marked **only models on this computer**.

Every other fact that is switched on also goes to the services behind your AI tools. So write no passwords, card numbers or health data into the memory.

## What is memory, and what is not

| You want | Use |
|---|---|
| Every model should know this about me, in every chat | **Memory** |
| The next model should know what we said in this chat | Nothing to do: it gets the earlier messages of the chat |
| Every chat of this project should follow these rules | The project's `AGENTS.md` |
| The model should find something from another chat of the project | Ask for it: a model that can use tools searches the project's other chats |
| The model should answer from my documents | A project with the documents in its folder |

The memory is not a search through your old chats, and it trains no model.

## Questions

**A model does not use a fact.** Check in **Memory** that the fact is switched on. A suggestion counts only after **Save**. A model with a small context may not have room for all facts; the reply then says how many were not sent.

**I removed a fact. Is it forgotten?** From the next message on, no model receives it, and Claude Code and Antigravity CLI start a new session, because the old one would still know it. What you wrote in a chat stays in that chat, and the files of earlier replies and runs keep what was sent then. Delete the chat or the run to remove that too.

**Can I have a memory for one project only?** The memory is the same everywhere. Write what belongs to one project into its `AGENTS.md`.

How it works inside is in the [memory reference](../reference/memory.md).
