# Chat routes

The page of Mehteran uses these HTTP routes for chats, projects, the memory and the toolbox. They are listed for development. They are not a public interface: they can change with each version.

**In the architecture:** one of the ways in ([the parts](architecture.md#the-parts)). **Code:** `mehteran/chat_routes.py`, `mehteran/web.py`; in the browser `mehteran/ui/chat.js`, `projects.js`, `folders.js`.

## What holds for every route

- The server listens only on `127.0.0.1`. The `Host` of a request must be this address or `localhost`, with the port.
- Each request carries the session key in the header `X-Token`. The page receives the key when it is loaded, and each start of the server makes a new one.
- A body is one JSON object of at most 2 MB. The answer is JSON too.
- `X-Lang` chooses the language of the messages.
- `<id>` is the id that an earlier answer gave. `?` after a field means that it may be left out.

An error has the form `{"error": "…", "problems": […]}`, with one of these codes:

| Code | Meaning |
|---|---|
| 400 | The request is wrong, or it was refused. `error` says why |
| 401 | The server of a connection wants a [sign-in](#sign-in-to-a-service) |
| 403 | The session key or the `Host` is wrong |
| 404 | There is no such route, chat, project or entry |
| 409 | A reply is being written, or something changed since the page saw it |
| 413 | The body or the file is too large |
| 423 | Another chat changes files in the folder, and no copy is possible |
| 424 | A program that starts the server of a connection is missing, and Mehteran can install it |

## Conversations

| Route | Body | What it does |
|---|---|---|
| `GET /api/chat` | | The list, with what each model may do and the connections and skills that are on |
| `POST /api/chat` | [fields](#fields-of-a-conversation) | Makes a conversation |
| `GET /api/chat/<id>` | | `{conversation, messages, running}` |
| `PUT /api/chat/<id>` | [fields](#fields-of-a-conversation) | Changes it |
| `DELETE /api/chat/<id>` | | Deletes it with its files and its scheduled messages |
| `POST /api/chat/search` | `{q}` | `{found: [{id, snippet}]}`: conversations that hold every word |
| `POST /api/chat/<id>/open` | `{path?, line?, editor?}` | Shows the folder or a file in VS Code, with `editor: false` in the file manager |

### Fields of a conversation

| Field | Value |
|---|---|
| `title` | Text |
| `model`, `project` | Only when it is made |
| `access` | `chat`, `read` or `edit` |
| `folder` | The full path. In a project it is the folder of the project |
| `privacy` | `""`, or `local` for "Only models on this computer" |
| `commands` | `""`, `plan`, `manual`, `ask` ("Accept edits") or `auto` |
| `allowed_commands` | The patterns of commands that are always allowed |
| `sandbox` | `true` or `false` |
| `tools_off` | The ids of the connections that it leaves out |

## Messages and replies

| Route | Body | What it does |
|---|---|---|
| `PUT /api/uploads?file=<name>` | The bytes of the file | `{upload, name, size}`. `upload` is the id for `files` |
| `POST /api/chat/<id>/messages` | [a message](#a-message) | Sends it. `{id}`. 409 while a reply is written |
| `POST /api/chat/<id>/state` | `{offset, after}` | The next piece of the [running reply](#the-running-reply) |
| `POST /api/chat/<id>/cancel` | | Stops the reply |
| `POST /api/chat/<id>/steer` | `{token, text}` | Adds plain text to the reply that Claude Code is writing. 409 when `token` is out of date |
| `POST /api/chat/<id>/approve` | `{id, choice}` | Answers a command or a file change that waits. `choice`: `once`, `always` or `deny` |
| `POST /api/chat/<id>/retry` | `{model, text?, last?}` | Answers the last message again |
| `POST /api/chat/<id>/team` | `{action}` | Acts on a [team with a plan](#a-team-with-a-plan) |
| `GET /api/chat/<id>/files/<message id>/<name>` | | A file of a message or a reply |

In a retry, `text` replaces the last message of the user. `last` is the id of the last message that the page showed. When another one is the last now, the retry is refused.

### A message

```json
{
  "text": "Why does the login test fail?",
  "model": "claude/opus",
  "files": [],
  "skills": ["bug-fix"],
  "ask": false,
  "team": false,
  "suggest": true,
  "guide": false,
  "compact": false
}
```

Only `text` or `files` has to be there.

| Field | Meaning |
|---|---|
| `text` | At most 200,000 characters |
| `model` | Without it, the model of the conversation |
| `files` | At most 10 ids of uploads |
| `skills` | At most 3 names |
| `ask: true` | The model leads and may give tasks to other models |
| `team: true` | The first reply is a plan. Not together with `ask` |
| `suggest: true` | The model may make [suggestions](suggestions.md) |
| `guide: true` | The message is a question about Mehteran |
| `compact: true` | The reply is a summary, which stands for the earlier messages from then on |

### The running reply

`POST /api/chat/<id>/state` takes `offset`, the bytes of the reply that the page has, and `after`, the id of the last message that it has.

| Field of the answer | Meaning |
|---|---|
| `running` | `false` when no reply is written |
| `text`, `offset` | The next piece, and the `offset` for the next question |
| `messages` | The messages after `after`. The finished reply is here as soon as `running` is `false` |
| `model`, `started` | Who writes, and since when |
| `activity`, `steps` | The tools used so far, and the last steps |
| `phase` | `checkpoint` while the state of the folder is kept; in a team with a plan `plan`, `tasks` or `answer`; else empty |
| `team` | The tasks of a plan with their status and the lead's `reason` for the model |
| `asks` | The tasks that a leading model gave |
| `approvals` | What waits for an answer. Each has `id`, `kind`, `command`, `cwd`, `tool`, `pattern`, `preview` and `created` |
| `live_input` | The `token` for `steer`. Empty when the reply takes nothing more |
| `hooks`, `handovers`, `apart` | As in the [finished reply](#fields-of-a-reply) |

### Fields of a reply

| Field | Meaning |
|---|---|
| `status` | `ok`, `failed` or `stopped`; `error` says why, `until` when a usage limit ends |
| `files` | Files that the reply made |
| `tools`, `hooks` | The tools it used, and the [hooks](hooks.md) that ran |
| `offers` | What the cards under it offer |
| `asks`, `team` | The tasks of other models with their results |
| `changes` | The changed files, and whether they can be undone |
| `blocked` | `true` when the sandbox may have stopped a command |
| `live_unconfirmed` | Messages of `steer` that Claude Code did not confirm |
| `apart` | `true` when it worked in a copy, because another chat changed files in the folder ([why](parallel-work.md#a-second-chat-in-the-same-folder)) |
| `left` | `[{path, diff}]`: changes that were not put into the folder. Its own version of these files is in `files` |
| `others` | What it was told about other chats, else `null` |
| `handovers` | The changes of model at a usage limit ([Handover](handover.md)) |
| `unsure` | The open step because of which nobody could take over |

The items of `asks` and the tasks of `team` can have `handovers` and `unsure` too.

`others` has this form ([what the chats hear of each other](parallel-work.md#what-the-chats-hear-of-each-other)):

```json
{"files": [{"path": "src/app.py", "kind": "changed"}], "total": 1, "private": false}
```

`kind` is `added`, `changed` or `deleted`. `files` has at most 200 files, and `total` also counts those whose names were not given. `private: true` means that a model outside this computer may not get these names.

### A team with a plan

| `action` | What it does |
|---|---|
| `start` | Runs the plan that waits |
| `dismiss` | Leaves the plan |
| `now` | Ends the tasks that still work. The lead answers from the results so far |
| `answer` | The lead answers again, from the results of a team that was stopped or failed |

## Changes of files

| Route | Body | What it does |
|---|---|---|
| `POST /api/chat/<id>/undo` | `{message, redo?}` | Says what an undo would do: `{files, messages, others, mark}` |
| The same route | `{message, redo?, mark}` | Does it: `{failed}`. 409 when the folder changed since |
| `POST /api/chat/<id>/diff` | `{message, path}` | `{lines}`: the change of one file, `null` when it cannot be shown |

`message` is the id of the message of the user.

## Projects and folders

| Route | Body | What it does |
|---|---|---|
| `GET /api/projects` | | `{root, vscode, projects}` |
| `POST /api/projects` | `{name, folder}` or `{name, root, directory}`, and `purpose?, docs?, access?, privacy?, model?` | Makes a project in a folder that exists, or in a new one |
| `PUT /api/projects/<id>` | see below | Changes it |
| `DELETE /api/projects/<id>` | | Takes it from the list. Its folder and its chats stay |
| `POST /api/projects/<id>/open` | `{path?, line?, editor?}` | As for a conversation |
| `POST /api/folders` | `{path?}` | The folders in it, with `parent` and `places`. `missing` when the nearest folder above is given |
| `POST /api/folders/new` | `{path, name}` | Makes a folder |

`PUT` takes `name`, `access`, `privacy`, `model`, `tools_off`, `commands`, `allowed_commands`, `sandbox`, `shared_chats`, `search_documents` and `code_map`.

## Memory

| Route | Body | What it does |
|---|---|---|
| `GET /api/memory` | | `{facts, auto, auto_local}` |
| `POST /api/memory` | `{text}` | Saves a fact |
| `PUT /api/memory` | `{auto?, auto_local?}` | Sets whether models may save facts |
| `PUT /api/memory/<id>` | `{text?, enabled?}` | Changes a fact |
| `DELETE /api/memory/<id>` | | Deletes a fact |

## Scheduled messages and handover

| Route | Body | What it does |
|---|---|---|
| `GET /api/schedules` | | The schedules of messages and workflows |
| `POST /api/schedules` | `{kind: "prompt", prompt, model, rule, name?, conversation?}` | Schedules a message |
| `PUT /api/schedules/<id>` | `{enabled?, rule?, name?, prompt?, model?}` | Changes it |
| `DELETE /api/schedules/<id>` | | Deletes it |
| `POST /api/schedules/<id>/run` | | Sends it now |
| `GET /api/providers` | | The AI tools and the order of the models. `handover` is the setting of the [handover](handover.md) |
| `PUT /api/providers` | `{handover: true}` | Changes the setting, in `configurations/providers.toml` |

Without `conversation`, a new one is made. It takes `access?`, `folder?`, `privacy?` and `project?`. A `rule` is one of these:

```json
{"days": [0, 4], "time": "09:00"}
{"every_hours": 6}
{"at": "2027-03-01T09:00"}
```

Day 0 is Monday. The times are local.

## The toolbox

### Adding

| Route | Body | What it does |
|---|---|---|
| `POST /api/addon-list` | `{kind?, group?, words?, at?}` | One page of the [list](adding.md): `{items, number, pages, next, problem}` |
| `POST /api/addon-card` | `{id}`, `{source}` or `{what, id}` | The texts of a card; with `what`, something that the user has |
| `POST /api/addon-look` | `{id}`, `{source}` or `{command}` | What the card opens |

`next` is the `at` of the next page. `pages` is 0 when the number is not known.

### Connections

| Route | Body | What it does |
|---|---|---|
| `GET /api/connections` | | `{connections, catalogue}` |
| `POST /api/connections` | `{catalogue, key?}`, `{catalogue, gh: true}` or `{server, name?, key?}` | Opens the server and keeps it when it answers |
| `PUT /api/connections/<id>` | `{enabled?, writes?}` | Switches it, or lets it change things |
| `POST /api/connections/<id>/check` | | Reads its tools again |
| `DELETE /api/connections/<id>` | | Removes it with its key |

### Sign-in to a service

| Route | Body | What it does |
|---|---|---|
| `POST /api/signin` | `{server, name?}`, `{connection}` or `{plugin, server, values}` | `{id, url}`: the page where the user signs in |
| `GET /api/signin/<id>` | | `{state}`: `waiting`, `done` with `result`, or `failed` with `error` |
| `DELETE /api/signin/<id>` | | Ends it |

### Skills

| Route | Body | What it does |
|---|---|---|
| `GET /api/skills` | | The skills, and the places to add from |
| `POST /api/skills` | `{name, description, text}` | Writes a skill |
| `GET /api/skills/<name>` | | One skill with its instructions |
| `PUT /api/skills/<name>` | `{enabled?, always?}` or `{description, text}` | Switches it, or changes one that the user wrote |
| `DELETE /api/skills/<name>` | | Removes it |
| `POST /api/skill-find` | `{source}` | Reads a repository or a folder: `{token, skills, …}`. Nothing is kept yet |
| `POST /api/skill-file` | `{skill, file, token?}` | One file of a skill |
| `POST /api/skill-add` | `{token, names}` | Keeps the chosen skills |

### Plugins

| Route | Body | What it does |
|---|---|---|
| `GET /api/plugins` | | The plugins, and the directories |
| `POST /api/plugin-find` | `{source}` | Reads a plugin or a directory of plugins |
| `POST /api/plugin-pick` | `{token, index}` | Reads one plugin of the directory |
| `POST /api/plugin-file` | `{file, token, skill?}` or `{file, plugin}` | One file of a plugin |
| `POST /api/plugin-add` | `{token, skills}` | Installs it with the chosen skills |
| `POST /api/plugins/<id>/connect` | `{server, values?, key?}` | Connects one of its servers |
| `DELETE /api/plugins/<id>` | | Removes it |

### Hooks

| Route | Body | What it does |
|---|---|---|
| `GET /api/hooks` | | The hooks, the projects, and the ready hooks |
| `POST /api/hooks` | `{name, when, command, files?, feedback?, project?}` | Makes a hook, switched off. `when`: `start`, `changed` or `end` |
| `PUT /api/hooks/<id>` | `{allow: mark}` | Switches it on, when `mark` is that of the hook as it is now |
| The same route | `{allow: ""}`, or new fields | Switches it off, or changes it |
| `DELETE /api/hooks/<id>` | | Removes a hook of the user |

## See also

- [Conversations](chat.md)
- [Projects](projects.md)
- [Security design](security.md)
