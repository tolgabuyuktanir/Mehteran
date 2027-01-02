# Parallel work from the inside

This page describes how several models and chats work without losing each other's changes: who may write to a folder, how changes come together, what the undo records, and how calls wait for a tool. What you see of it is in [Team](team.md) and [Undo of file changes](undo.md). The decision behind it, in Turkish, is [0006](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0006-parallel-changes.md).

The start page of the website [plays a recording of it](https://tolgabuyuktanir.github.io/Mehteran/#parallel): five writers in one folder, and a stop in the middle. A test lets the code on this page do both again and compares the result.

**In the architecture:** Orchestration, the copies of a folder, the log of the undo and the places ([the parts](architecture.md#the-parts)).

| Part | Code |
|---|---|
| The folder or a copy for a chat, the queue of the page | `mehteran/chat.py` (`_apart`, `_put_in`, `retry`), `mehteran/ui/chat.js` (`chatFolderTry`, `chatRetryWaits`) |
| The copies, joining the changes | `mehteran/copies.py` |
| The log of the undo, the lock of a folder | `mehteran/checkpoints.py` |
| Telling a chat what other chats changed | `mehteran/chat.py` (`_others`, `_tell`, `_may_name`), `mehteran/checkpoints.py` (`others`), `mehteran/providers/folder_news.py` |
| Places for calls | `mehteran/chat.py` (`_task_place`), `mehteran/providers/__init__.py` (`slot`) |
| The list of models for the lead | `mehteran/team.py` (`roster`), `mehteran/asks.py` |

## Who may write

- **The first chat works in the folder itself. A second chat in the same folder works in a copy.** Its changes come into the folder when its reply ends. See [A second chat in the same folder](#a-second-chat-in-the-same-folder).
- **In one chat, the lead writes in the folder itself.** Each task that changes files works in a copy, so up to 4 tasks and the lead write at the same time. When the folder is too large for copies (more than 20,000 files or 500 MB) or the disk has too little free space, only one model changes files at a time, directly in the folder.
- **The tools of the models are not stopped by a lock.** Mehteran cannot make a command-line tool wait before it saves a file. So the rules below find out afterwards who changed what, and compare a file again right before they replace it.

## A second chat in the same folder

![Chat A works in the folder; chat B starts later, works in a copy, and its changes are joined into the folder at the end](../../assets/figures/second-chat-en.svg)
*Two chats in one folder, over time.*

1. When the message is sent, Mehteran looks whether another turn changes files in this folder. When there is none, the chat works in the folder as always.
2. Else Mehteran makes a copy, starts the tool there, and tells the model so. The page shows a line above the reply.
3. The tool, its commands, your hooks and the tasks for other models all work in the copy.
4. When the reply ends, the changes come into the folder in one landing, with an undo entry of their own. This also holds for a reply that failed or was stopped, as the changes of a chat in the folder stay too.
5. A change of lines that changed in the folder too is not put in. The reply names the file, shows the change, and keeps its own version of the file under the reply (more than 50 files as one archive). The model gets this with the next message, so you can ask it to make the change again.

### How the copy is made

| What | How |
|---|---|
| Place of the copy | `chat-copies-…` beside the data folder, for your user account only. Not in the data folder: it holds your keys, so no command may use it. Not in the temporary folder of the system: the sandboxes let every command write there, also into the copy of another chat. |
| The session of the tool | The copy of a chat always has the same path, so the session goes on from copy to copy. Between the copy and the folder a new session starts with the whole conversation. |
| git | The copy has no `.git`. An empty file named `.git` beside the copied folder keeps git from finding a repository above it. The model is told to do the rest, and to say that you can ask for the commit when the other chat has ended. |
| Installed packages | `node_modules` and `.venv` are links to those of the folder. Without the sandbox, a command such as `npm install` changes them in the folder itself. |
| Links | A link in the folder is not in the copy, and a link that the model makes does not come in. |

### When the message waits

In these cases the server answers 423. The page keeps the message in the queue and tries again every 3 seconds:

- the other chat works in a folder inside this one, or in one that holds it: such folders have an undo log and a lock of their own;
- the mode is "Manual": you look at each change in the folder itself;
- the folder is too large for a copy (more than 20,000 files or 500 MB), there is too little free space, or the place of the copies can be used by other accounts;
- an undo works in the folder.

An undo is refused while any chat works in the folder, also in a copy.

### When Mehteran ends meanwhile

When Mehteran is stopped or crashes while the second chat still writes, its copy stays on the disk. The next start brings the changes in by the same rules (`_recover()` in `chat.py`): the chat gets a stopped reply that names them, with their undo.

`turns/<id>/copy.json` in the folder of the chat says where the copy is. Before the copy is removed, the file changes to "the work is in the folder"; otherwise a half-removed copy would look as if the chat had deleted files. It goes when the reply is saved.

When the files that could not come in cannot be saved either, for example because the disk is full, the copy stays and the next start tries again.

## What the chats hear of each other

A model keeps in mind what it read earlier. When another chat changes a file meanwhile, this knowledge is old, and the model could work on with it without noticing. So Mehteran tells it which files other chats changed. The chats do not write to each other: each note comes from Mehteran, from the log of the undo.

### With the next message

Before a model in a folder gets a message, Mehteran looks in the log for the entries of other chats that closed after the last message that this chat had an answer to. Undos and redos count too. The model gets a list such as `changed: src/app.py`, and is told to read a file again before it relies on it. The reply shows **Changes of other chats** among its tools.

- The list is joined over all entries: a file that is back to what it was is not in it.
- It names at most 40 files and gives the number of the others.
- The first message of a chat gets no note: the model has read nothing yet.
- When another chat is still working in the folder, Mehteran looks at the folder first. So what that chat has saved so far is in the list too.
- A reply that failed, and the reply of a team, do not count as an answer. So the next message names the files again. In case of doubt a file is named twice, never left out.
- The list is stored with the reply (`others`). When a new session starts with the whole conversation, it is there again.

![Chat A reads a price, chat B changes it, Mehteran tells A with its next tool call, and A reads the file again](../../assets/figures/news-en.svg)
*Chat A hears in the middle of its reply that a file which it knows has changed.*

### While a reply is written

When the changes of a second chat come in, the chat that works in the folder itself hears it with the result of its next tool call:

| Model | How |
|---|---|
| Claude Code | A `PostToolUse` hook runs `folder_news.py`. It takes the waiting note from `turns/<id>/news` and gives it to the model as additional context. |
| Local models | Mehteran runs their tools itself and adds the note to the result of the call. |
| Codex, Antigravity CLI, agents that you added | Not during the reply; with the next message. |

For Claude Code the hook starts a small program after each tool call, also when no other chat is there. Each note is given once, also when several tool calls end together: the process that renames the file of the note has it. A helper that Claude Code starts does not take it.

When the model makes no further tool call, the next message names the files. A chat in a copy hears nothing during its reply, because its copy does not change; joining at the end takes care of the files.

### What a note never has

A note never has the title or the text of the other chat, its model, or the content of a file. File names are given as data, between data tags and without line breaks, so that a name cannot pose as an instruction.

A model outside this computer gets only the number of the files ("and 2 more"), not their names, when:

- the other chat is limited to local models, or a local model worked on that turn;
- the other chat was deleted, because then nobody knows what it was;
- a local model heard the names earlier in this conversation, and the outside model goes on with it.

A local model that has connections, or that gives tasks to outside models, could send the names on. So it counts as an outside model here, as with the [memory](memory.md#what-each-call-receives).

### What it does not cover


- changes that you make yourself, or another program;
- what the chat in the folder saves after the copy of a second chat was made: the second chat hears of it with its next message;
- chats in a folder inside this one, or in one that holds it: they have a log of their own;
- tasks of a lead: their result names their files to the lead already.

## The queue of the page

The queue is kept in the page, one for each chat; it is lost when the page is loaded again.

1. A message, a **Try again** or an **Edit** that gets a 423 goes into the queue. A retry goes before all messages, because it is about what was said before them. A chat has at most one waiting retry; a new one takes its place.
2. An entry leaves the queue only after the server took it, and the page looks for that entry, not for its position: another one may have come in front meanwhile.
3. A retry carries `last`, the id of the last message that the page showed. When the chat has another last message by then (a scheduled message, a second window), the server refuses the retry and changes nothing. So an old edit never replaces a newer text.
4. When the user tries again and the server takes it at once, a retry that still waited is removed. Otherwise it would throw the new answer away.

An error other than 423 or 409 stops the entry. The queue then shows the reason and a **Retry** button.

## How the changes of a copy come in

![Changes in different lines are joined; changes of the same line leave the folder as it is and go to the reply](../../assets/figures/three-way-en.svg)
*The two cases, with a price list as the example.*

`copies.py` keeps two copies of the folder for a task or a second chat: one that it changes, and one that stays as it was. At the end it looks at each file that was changed:

| The file in the folder | What happens |
|---|---|
| is as the copy got it | The file of the task takes its place |
| was changed too, in other lines | Both changes are joined line by line |
| was changed in the same or neighbouring lines, is no text, or was deleted by one side | Nothing is put in; the lead, or you in a second chat, get the change as a diff |

Each file is written to a temporary file first and then moved into place. Right before that it is read again; when it changed in between, the step is repeated, at most three times. New file rights (`chmod`) come in too, except on Windows.

Between the last look and the move, a very short moment, a tool could still save the same file, and that save would be lost. Only a lock that every tool respects could rule this out.

### When the process is killed in the middle

![A killed process leaves some files written; the next start reads the plan and writes the rest](../../assets/figures/crash-en.svg)
*The plan is written before the first file, so a stop at any moment can be completed.*

Some files are then in and others are not. So `land()` first writes down what it is going to do (`landing.json`, with the contents in the store of the undo). The next start of Mehteran finishes it: `finish()` in `checkpoints.py`.

A file that you changed after the stop is joined in the same way, or stays as it is. A plan whose entry is already closed is not done again: the stop came after the last step.

In a trial with 300 files and 30 kills at random moments, all 30 left the folder half changed, and the next start completed all 30. This was not tried with a power cut: the files are not forced to the disk.

## The log of the undo

`checkpoints.py` keeps an index (every file with its hash) and a log of entries. An entry holds, for each file, the state before and after.

![While a change comes in, each file gets up to three steps; each step belongs to the chat that made it](../../assets/figures/three-steps-en.svg)
*The steps of one file while the changes of chat B come in.*

### Entries

- `begin()` opens an entry, `end()` closes it. Both look at the folder; what changed since the last look goes to the open entry that began last.
- **Entries may be open at the same time.** The entry of the lead stays open while tasks come in. At each look, what it has so far becomes a closed part with the field `of`, the id of the open entry. So the log is always in the order of the changes.
- **`land()` brings the changes of a copy in.** It holds the lock of the folder from the first look to the last. Right before a file is written, `copies.py` reports what it found there and what it writes. So each file gets up to three steps, in this order:

  1. from the last look to what was found: belongs to the turn that works in the folder;
  2. from what was found to what was written: belongs to the change that comes in;
  3. from what was written to the next look: belongs to the turn again.

  This is why an edit that the lead saves in the same file, in the same moment, is not counted as the task's and does not go back with it. File rights (`chmod`) follow the same rule, except on Windows. Contents that were read in a try that wrote nothing are deleted at the end of the landing.
### When something goes wrong

- **A failed landing** keeps what it wrote until then, under its own message.
- **After a crash** the entry is still open. `begin()` knows the open entries of its own process; any other one was left by a process that ended, and is closed with what changed since. Here the three steps are not known: everything goes to the entry that began last.
- **The limit** is the last 50 turns or tasks of a folder. The parts of one count once and stay or go together, so a long turn does not lose its beginning.

### What an undo takes back

1. The message itself, and the later messages of the same chat.
2. A message of another chat that changed one of these files later. It goes back as a whole, and its files count for this rule too.
3. Nothing else. Installed packages do not join messages, because they are not put back.

For each file the target is the state before the first of the chosen entries that touched it. The undo looks at files, not at lines: two chats that changed different lines of one file go back together when the earlier one is undone. The list before the undo says how many messages are affected. It cannot see a dependency without a common file, for example a program of one chat that uses a file that the other one added.

### Locks

- One lock for each folder, for everything that writes the log. Inside it nothing waits for the lock of the chats or for a model, so the two cannot block each other.
- The locks are in the memory of the process. Two Mehteran processes on one data folder are not protected from each other.
- A folder inside another one has a log and a lock of its own. That is why a chat waits while another one works in such a folder.

## Places for calls

![Before, two leads could wait for each other's place for ever; now a task takes a place beside the leads that wait](../../assets/figures/places-en.svg)
*The case that blocked both leads, and the rule that ends it.*

Each tool has a limit for calls at once, over all chats and runs (`concurrency`: 1 for Antigravity CLI and for local models, 2 for the others; you can change it).

A lead holds its place the whole time, also while it waits for its tasks. That could block for ever: a lead in Claude Code needs Codex, a lead in Codex needs Claude Code, and both hold what the other one needs. Before this rule only the time limit of the task (15 minutes) ended it.

1. A task for the lead's own tool has a place of its own beside the lead.
2. A task for another tool takes a free place, and waits when there is none.
3. When all places are held by leads that have a task waiting or working, the task takes a place beside them: one less than the limit of the tool, and at least one.

A task gives no tasks, so it never waits for another one while it holds a place. Each place therefore becomes free again. The price is that a tool can have more calls at once than its limit, but the leads among them only wait. A lead without a task is not counted: it will end or give a task.

A tool that has reached its usage limit is refused at once, before the task waits for a place. The task then goes to another model when it may, and that one waits for a place of its own tool ([Handover](handover.md#in-a-team)). A task that finds no place in its time fails with "… is busy with other calls", and the lead goes on without it.

## Which models the lead can choose

- The list has the models of each tool that is installed, signed in and not at its usage limit, at most 6 for a tool. They come from the tool's own list (Setup) and from Mehteran's list. Your default model of a tool (`model` in `providers.toml`) is always the first.
- The bare name of a tool (`codex`) stands there only while none of its models is known. Before, it stood beside them, and in a test the lead took it in 15 of 17 tasks for Antigravity CLI. Nobody could then say which model had worked.
- `opus` and `sonnet` are short names of Claude Code for the newest version. Claude Code names the real model at the start of each call. Mehteran stores it with the task (`ran`) and shows it, for example `claude-opus-5-6`. The other tools get their full model name from Mehteran already.

## How it is tested

These tests use fake tools:

| File | What it tries |
|---|---|
| `tests/test_mehteran_projects.py` (`CheckpointTests`) | Overlapping entries, both sides in one file, a failed landing, a crash, 40 landings from 8 threads while another one writes |
| The same file (`ProjectChatTests`) | A second chat in a copy, the same lines, a failed reply, a failed landing, when it waits, a process that ends before the reply, the notes about other chats |
| `tests/test_mehteran_copies.py` | A process that ends at each of five moments of a landing |
| `tests/test_mehteran_chat_providers.py` | The hook with eight calls at the same time |
| `tests/test_mehteran_asks.py` | Two leads that need each other's tool, the places, tasks that write at the same time |
| `tests/mehteran_projects_browser.py` | The queue with a retry and an edit, a reply from a copy |

Two trials used real chats with Claude Code (Haiku) on macOS, with commands in the sandbox:

1. Two chats changed the same file at the same time. Both changes came in.
2. A chat read a price and waited. The hook told it that another chat had changed the file. It read the file again and used the new price.

Codex, Antigravity CLI, Windows and Linux were not tried.
