# Development

For a person who changes Mehteran: where each part of the architecture is in the code, how to test a change, and how the documentation and the website are made.

**In the architecture:** all [parts](architecture.md#the-parts). **Code:** `mehteran/`, `tests/`, `docs/`, `website/`. Before your first change, read [the rules for a change](architecture.md#rules-for-a-change) and [CONTRIBUTING.md](https://github.com/tolgabuyuktanir/Mehteran/blob/main/CONTRIBUTING.md).

## The code, part by part

All code is in `mehteran/`. It uses only the Python standard library. The one exception is PyYAML 6.0.2, which is included in `mehteran/_vendor/yaml/` with its MIT license and used only through its safe loader and dumper (`yamlio.py`).

### The way of a request

| Part | Files |
|---|---|
| Ways in | `web.py` and `chat_routes.py` (HTTP), `cli.py` (command line), `schedules.py` (times and folders) |
| Request | `request.py` |
| Orchestration of a chat | `chat.py` (a turn), `asks.py` and `team.py` (a team), `copies.py` (copies of a folder), `handover.py` |
| Orchestration of a run | `engine.py`, `nodes.py` (the steps), `schema.py` (the workflow file), `store.py` (the state) |
| Resolver | `resolver.py`, `cards.py`, `agents.py` |
| Policy | `policy.py` |
| Adapters | `providers/` (AI tools), `sockets.py` (pictures and video), `connections.py` (MCP servers) |
| Guards | `providers/folder_guard.py`, `providers/command_guard.py` |
| Worker | `worker.py`, `local_agent.py` (the tools of a local model), `tool_server.py` |
| Result | `toolstream.py`, `artifacts.py`, `livelog.py`, `checkpoints.py` (the undo) |

### Beside the way

| Subject | Files |
|---|---|
| What the user adds once | `skills.py`, `plugins.py`, `hooks.py`, `memory.py`, `addons.py`, `catalog.py` |
| Projects | `projects.py`, `project_chats.py`, `doc_search.py`, `code_map.py` |
| Local programs | `localtools.py`, `ollama.py`, `ocr.py`, `typst.py`, `pandoc.py`, `speech.py`, `pycode.py`, `browser.py` |
| Settings and paths | `settings.py`, `paths.py` |
| Code that several parts share | `common/` ([Shared code](shared-code.md)) |
| Maintenance | `update.py` (`mehter update`), `doctor.py` (`mehter doctor`), `evals.py` (`mehter eval`) |
| Texts of the interface | `i18n.py`, `locales/<language>.json` |

### The interface

The interface is in `mehteran/ui/`: plain JavaScript without a build step. Every element is made with DOM calls and text nodes, never from HTML text. So no answer of a model can become markup.

| File | What it shows |
|---|---|
| `app.js` | The tabs, the library, the Run section |
| `chat.js`, `projects.js` | Chats and projects |
| `runs.js`, `history.js`, `live.js` | Runs, their history, what works now |
| `editor.js`, `canvas.js` | The visual editor and its canvas, which a run's page uses too |
| `setup.js`, `addons.js` | Setup |
| `guide.js`, `markdown.js` | The guide, and Markdown as elements |

## Add a step type

Add a `NodeType` to `mehteran/nodes.py` with `register(...)`: a label, a description and config fields with labels. The schema, the engine and the forms of the editor then know it. Give it a player in `mehteran/ui/band.js` ([The band](the-band.md)).

`GET /api/node-types` describes every type for the forms of the editor. Labels, descriptions and help texts are `{tr, en}`.

| Key of a type | What it says |
|---|---|
| `type`, `label`, `description` | The id, the name and one sentence |
| `outputs` | `[{name, kind}]` |
| `outputs_from` | `"formats"` for `document.export`, else null |
| `joins`, `branches` | Whether it joins branches, whether it makes them |
| `takes_retries`, `default_retries` | Whether it can be tried again, and how often |
| `default_timeout`, `timeout_per_call` | The time limit in seconds, and whether it counts for each model call |
| `initial_config` | The settings of a step that the editor adds |
| `config` | The fields of the form |

| Key of a field | What it says |
|---|---|
| `name`, `label`, `help`, `required`, `default` | The field itself |
| `kind` | `template`, `localized`, `int`, `bool`, `choice`, `formats`, `id`, `code` or `names` |
| `widget` | How the form shows it, for example `area` or `provider`; empty for the usual way |
| `basic` | Whether it is shown first, not under the further settings |
| `cards` | The capability for which [your own model](../use/own-models.md) can be chosen |
| `options` | `[{value, label}]` |
| `min`, `max` | Only for `int` |
| `item_fields` | The `{{item.*}}` names that the field takes |

## Tests

```
python3 -m unittest discover tests
ruff check mehteran tests
node --test tests/mehteran_markdown_test.mjs
```

- The tests use fake AI tools such as `tests/mehteran_fake_llm.py`. They set `MEHTERAN_HOME` to a temporary folder and make no network calls.
- The files `tests/mehteran_*_browser.py` test the page in a real browser with Playwright. You start them by hand.
- `mehter eval` runs the evaluation set in `evals/` (`cases.json`, `docs/`) with real models. It uses your limits, so CI does not run it.

`.github/workflows/checks.yml` runs the three commands above for each pull request, and the test of the Python sandbox with the real sandbox:

| System | Python |
|---|---|
| Ubuntu | 3.11 and 3.14 |
| macOS | 3.12 |
| Windows | 3.12 |

## The documentation and the website

The documentation is Markdown in `docs/en/` and `docs/tr/`, with the same file names in both languages. Three places show the same files: GitHub, the website, and the guide inside Mehteran (`GET /api/docs`, `mehteran/ui/guide.js`).

`docs/sidebar.json` holds the groups and the order of the pages, and the `section` of each group: `guide`, `technical` or `reference`.

To add a page:

1. Write the file in both languages.
2. Add a line to `docs/sidebar.json`, and to the list of all pages in `docs/<language>/README.md`.
3. Run `python3 -m unittest tests.test_mehteran_web`. It checks that every page is there in both languages.

### Build the website

The website is in `website/`, made with [Docusaurus](https://docusaurus.io). It needs Node.js 20.19 or later:

```
cd website
npm ci
npm start                        # English, with live changes
npm start -- --locale tr         # Turkish
npm run build                    # both languages into website/build
```

A broken link or heading stops the build. The site loads nothing from other servers.

| What | Where |
|---|---|
| The start page | `website/src/pages/index.js` |
| The start page of the documentation | `website/src/components/DocsHome.js`. GitHub and the guide show `docs/<language>/README.md` in its place |
| The animated request on both start pages | `website/src/components/RequestPlayer.js` |
| The recording of parallel work on the start page | `website/src/components/FolderPlayer.js` |
| The menus of the three sections | `website/scripts/sidebars.mjs`. GitHub and the guide show all groups in one list |
| The footer | `website/src/theme/Footer/` |
| Colors, and styles of the documentation | `website/src/css/custom.css`, `website/src/css/docs.css` |
| Pictures and videos | `docs/assets/`. `website/scripts/assets.mjs` copies them before a build |
| Addresses of the old one-page documentation | `website/static/docs.html` sends them to the new pages |

`.github/workflows/website.yml` builds the site for each pull request that changes it, and publishes it from `main`.

### The animations

What the two animations show is not written by hand. `tests/test_mehteran_website.py` lets the code do it again and compares the result with the data of the page:

- **The request** (`website/src/data/requests.json`): the order of the tools and the reasons for a refusal. The test asks `Engine.choose()` and `policy.check()` for four example requests.
- **Parallel work** (`website/src/data/folder.json`): the files that changed at each step, line by line, with the length and the writer of each line. The test makes the copies with `copies.py`, writes the edits into them in place of the models, and brings them in with `checkpoints.land()`. For the stop, a second process ends itself before the sixth file, and `copies.finish()` completes the plan.

When you change a rule, a message of the policy or the joining, the test fails. Then write the files again:

```
python3 -m tests.test_mehteran_website --write
```

The sentences in the animations are written by hand, in both languages in `RequestPlayer.js` and `FolderPlayer.js`. The test also checks what those of `FolderPlayer.js` say about the result: which file is joined at each landing, which one stays as it is, and how many files are in after the stop.

### Older versions

`website/older-versions.json` names them:

- **`here`**: the site shows the pages under `/docs/<version>/`, with a note that links to the newest version. `npm run build` takes them from the git tag of the version (`website/scripts/versions.mjs`).
- **`github`**: a link to the files of that version on GitHub.

The repository holds no copies of the old pages. So the tags must be on your computer: `git fetch --tags`.

### Figures

`scripts/docs_figures.py` makes the figures of the technical pages. Each figure is one function, with its texts in both languages.

1. Change the function in the script, never an SVG file.
2. Run `python3 scripts/docs_figures.py`. It writes `docs/assets/figures/<name>-<en|tr>.svg`.
3. Run `tests/mehteran_figures_browser.py` (Playwright). It checks that the files are current and that no text leaves its box.

A figure is a plain SVG with its own style and CSS animations. So the same file works on GitHub, on the website and in the guide. It follows the light or dark scheme, and stands still for a reader who asked for less motion.

In a page, a figure is a picture with its caption on the next line, between two `*`. The alternative text says what the figure shows. The text of the page has the same facts, because the search and the models read only the text.

## Left out on purpose

- Registering any command-line tool from the interface. An agent that speaks the Agent Client Protocol can be added ([Your own agents](../use/own-agents.md)).
- Steps that run shell commands.
- An online place to share workflows. Sharing is a file: **Share** and **Import**.

## See also

- [Architecture](architecture.md)
- [Shared code](shared-code.md)
- [Chat routes](chat-api.md)
