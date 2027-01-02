# Suggestions

A model in a chat can point to something in Mehteran that does the job better: a ready workflow, a tool that is missing, or a service that you can connect. A card under the reply shows it. Nothing starts until you choose it.

**In the architecture:** Orchestration and Result ([the parts](architecture.md#the-parts)). **Code:** `mehteran/offers.py`, `mehteran/ui/chat.js`. **How to use it:** [Chat](../use/chat.md).

## What a card can offer

| Card | When | Its button |
|---|---|---|
| **A workflow for this job** | A workflow is made for what you ask | **Open the workflow** opens its run form |
| **A tool is missing** | You want to work with a kind of file that cannot be read yet, or need code to run | **Install** |
| **A service to connect** | The message needs a service of the [list of connections](connections.md#services-in-the-list) that is not connected | **Connect** |

The same suggestion comes once in a conversation.

### A workflow

The card shows the workflow's name, its description and what a run needs. **Open the workflow** opens the run form with what the conversation has:

- **Files:** those of your message, or, if it has none, of the closest earlier message with files. They go to the file fields that take their type, required fields first. A file that no field takes is named there.
- **Your message:** it goes into the first required text field. For any other text field, choose it under "Put your message into".
- **Privacy:** a conversation with "Only models on this computer" turns the same choice on in the form. For a workflow that cannot run so, nothing is carried over.

No model is called for this, and no run starts until you choose **Start the run**.

### A missing tool

There are four such tools: text recognition, speech to text, Pandoc, and the sandbox that runs Python code.

When an attached file cannot be read because one of the first three is missing, the failed reply offers that tool, whatever the switch says. No model is asked for this.

**Install** asks first, with the version, the source and the size, as under **Setup**.

## The switch

"Suggest workflows and tools" is in the **+** menu of the message field. The browser keeps one choice for each kind of model:

| Model | At first |
|---|---|
| Claude Code, Codex and the other AI tools | On |
| Models on this computer | Off. A small local model was measured to name no workflow and to write about the line instead |

A team with a plan and a scheduled message get no suggestions.

## How it works

1. With your message, the model gets a list between data tags: the built-in workflows, without the experimental ones, and your own. A workflow with `privacy: local` is named only to a model on this computer.
2. When something fits, the model ends its reply with one line that holds an id.
3. Mehteran takes the line out of the reply and checks the id against its own list.
4. Mehteran writes the card itself. So a file that the model read cannot put text on a card.

Skills, plugins, connections and hooks that you ask for in a chat come as cards too, in another way: see [Adding from a chat](adding.md#adding-from-a-chat).

## Voice typing

Mehteran has no microphone button. Use the dictation of your operating system: it writes into the message field as into any text field.

| System | How |
|---|---|
| macOS | Switch Dictation on in System Settings, Keyboard. Then select the message field and press the microphone key, or the shortcut you chose there |
| Windows 11 | Select the message field and press Windows + H |

The operating system makes the text. So its own privacy settings decide whether the sound leaves the computer. The command-line tools give no voice typing that Mehteran can use: the dictation of Claude Code works only in its own terminal.
