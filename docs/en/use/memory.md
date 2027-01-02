# The shared memory

You tell Mehteran something about yourself once, and every model knows it: Claude, Codex, a model on this computer. The memory is a short list of facts. Mehteran keeps it on your computer and gives it to a model with your message. You see the whole list, and no fact is used without your yes.

Good facts are short and stay true for a long time:

- I write my reports in Turkish.
- I teach physics in a high school.
- Give me code examples in Python.

## Add a fact yourself

1. Open the **Chat** tab and choose **Memory**.
2. Write one fact in one sentence.
3. Click **Add**. The next message to any model takes it along.

In the same list you edit a fact, switch it off for a while, or remove it. The memory holds at most 200 facts, each at most 500 characters long.

## Save what a model suggests

When you say something lasting about yourself, or ask a model to remember something, it can suggest a fact. You see it under the reply as **Suggested for memory**. Until you choose **Save**, no model receives it. If you do nothing, nothing happens.

Two switches in **Memory** control this:

- **Let models suggest facts** turns the suggestions off and on.
- **Models on this computer may suggest facts too** is off at first, because small models suggest a fact after many replies.

## Who receives the facts

| Where | Receives the memory? |
|---|---|
| Every model in the chat, also in a project | Yes |
| The team: the lead and each task | Yes |
| AI, loop and "check and correct" steps of a workflow | Yes |
| Agent steps (they work in a browser) and conditions | No |

### What leaves your computer

A fact that is switched on also goes to the services behind your AI tools. So write no passwords, card numbers or health data into the memory.

A fact that a model suggested in a chat with **Only models on this computer** stays here. Only local models receive it. It is marked **only models on this computer**.

## What is memory, and what is not

| You want | Use |
|---|---|
| Every model should know this about me, in every chat | **Memory** |
| The next model should know what we said in this chat | Nothing to do: it gets the earlier messages of the chat |
| Every chat of this project should follow these rules | The project's `AGENTS.md` |
| The model should find something from another chat of the project | Ask for it: a model that can use tools searches the project's other chats |
| The model should answer from my documents | A [project](projects.md) with the documents in its folder |

The memory does not search your old chats, and it trains no model.

## Questions

**A model does not use a fact.** Check in **Memory** that the fact is switched on. A suggestion counts only after **Save**. A model with a small context may not have room for all facts. The reply then says how many were not sent.

**I removed a fact. Is it forgotten?** From the next message on, no model receives it. Claude Code and Antigravity CLI start a new session, because the old one would still know it. What you wrote in a chat stays there, and the files of earlier replies and runs keep what was sent then. To remove that too, delete the chat or the run.

**Can I have a memory for one project only?** The memory is the same everywhere. Write what belongs to one project into its `AGENTS.md`.

## See also

- [Memory: how it works](../reference/memory.md)
- [Chat](chat.md)
- [Projects](projects.md)
