# Command line reference

The command line does everything about workflows without the page: it starts runs, answers approvals and checks the installation. It is made for a terminal, for scripts and for a server without a screen. Chats and projects are only in the page.

**In the architecture:** One of the ways in. A command becomes a **Request** and takes the same way as the page and the schedules ([the parts](architecture.md#the-parts)). **Code:** `mehteran/cli.py`, `mehteran/doctor.py`, `mehteran/evals.py`. **How to use it:** [Command line](../help/command-line.md).

On Windows, write `mehter` in place of `./mehter`; with npm, write `npx mehteran`. `./mehter -h` lists the commands.

## The commands

### Workflows and runs

| Command | What it does |
|---|---|
| `templates` | Lists the workflows |
| `validate <file.yaml>` | Checks a [workflow file](workflow-file.md) and lists every problem |
| `run <workflow> [--input <id>=<value>]` | Starts a run and shows it until it ends |
| `runs` | Lists the runs |
| `resume <run> [--node <step>]` | Goes on with a run, or repeats one failed step |
| `cancel <run>` | Stops a run |
| `approve <run> <step> [--comment <text>]` | Approves a step that waits for you, and goes on |
| `reject <run> <step> [--comment <text>]` | Rejects it |
| `schedules` | Lists the schedules |

### Mehteran itself

| Command | What it does |
|---|---|
| `ui [--port 8766] [--no-browser]` | Starts the [web interface](web-interface.md) |
| `background on\|off\|status` | Starts Mehteran in the background when you sign in ([Schedules and the background](schedules.md)) |
| `update` | Brings a git copy up to date ([Start and update](launch.md#updates)) |
| `install <tool>…` | Installs `claude`, `codex`, `antigravity`, `gemini` or `pdf` (the PDF reader) |
| `install-local <target> [<name>…]` | Installs a [local tool](local-tools.md): `ollama`, `ocr`, `ocr-languages`, `typst`, `pandoc`, `speech`, `speech-models`, `qpdf`, `browser`, `image`, `codex-acp`, `code-map`, `programs`, `python`. The names are OCR languages or speech models. |
| `browser-signin [<address>]` | Opens Chrome with the profile of the [agent steps](browser-agent.md), so that you can sign in to a site |
| `doctor` | Checks the installed AI tools ([below](#doctor)) |
| `eval` | Runs the evaluation set ([below](#eval)) |

`--lang <code>` before the command sets the language of the messages. Without it, Mehteran follows the order in [Start and update](launch.md#the-language).

## Run a workflow

```bash
./mehter run document-comparison \
    --input documents=old.docx --input documents=new.docx \
    --input model=claude/opus@high --input language=en
./mehter run document-comparison \
    --input mode=set --input documents=a.pdf --input documents=b.docx --input documents=c.md
```

- **The workflow** is a template id (`builtin:<id>`, `user:<id>` or only the id) or the path of a `.yaml` file.
- **`--input`** (short: `-i`) gives one value. For an input with `multiple: true`, write it once for each file.
- **`--every-step <model>`** runs every step with one model, for example `codex`, `claude/opus@high` or `auto`. Without it, the models of the workflow apply.

The command prints the state of each step, the folder of the run and, at the end, the paths of the result files. Ctrl+C cancels the run. When a step waits for an approval, it prints the id of the run, the step and the files to look at, and then ends. You approve later, in the terminal or on the page.

| Exit code of `run`, `resume` and `approve` | Meaning |
|---|---|
| 0 | The run finished |
| 1 | It did not finish, or it could not start |
| 2 | An `--input` has no `=` |
| 3 | It waits for an approval |

## Example with approvals

The [social video series](../use/video-series.md) stops twice: for the script (`review`) and for the voice (`listen`).

```sh
./mehter run builtin:topic-video-series --input "topics=How does an olive tree grow?" --input language=en
./mehter approve RUN_ID review
./mehter approve RUN_ID listen
```

The first command prints the run id. The second one prints the path of the audio preview, and the last one the path of the ZIP file.

This workflow calls OpenAI for pictures and ElevenLabs for the voice, and both bill you. The script is written by Opus through Claude Code unless you choose another model.

Save the keys and the voice ID under **Setup** → **Image and video services**; **Remove saved key** deletes a key. Take the ID of a voice in your ElevenLabs account that speaks the language of the video. Without a saved value, Mehteran reads `OPENAI_API_KEY`, `ELEVENLABS_API_KEY` and `MEHTERAN_VIDEO_VOICE_ID` from the environment that it was started with.

## `doctor`

Mehteran calls each AI tool with fixed options and reads what some of them report about their limits. An update of a tool can drop an option or change a report. `doctor` finds this without a model call. For each installed tool it checks:

- Every `--` option that Mehteran uses must appear in the tool's `--help`, or in the help of its subcommand, such as `codex exec`.
- The `/usage` report of Claude Code can be read. It comes from the account.
- The newest session log of Codex has a usage entry that can be read. The entry is missing until you have used Codex once by itself; this is not a failure.

It prints one line for each check: `✓` or `✗`, the tool and the message. The exit code is 1 when a check failed or when no AI tool is installed.

## `eval`

`eval` runs built-in templates with real models on fixed inputs and checks the results by rules. Use it to see whether a change of the instructions or of the model makes the results better or worse.

| Option | What it does |
|---|---|
| `--model <model>` | One model for every step of every case, for example `claude/haiku`. Without it, the models of the templates apply. |
| `--case <id>` | Only this case; you can write it several times |
| `--out <folder>` | The folder of the report. Without it, `<data>/evals/`. |
| `--compare <before.json> <after.json>` | Runs nothing and shows what changed between two reports |

Every run makes real calls and uses your limits. The runs work in a temporary data folder with a copy of your Setup settings, so your run history stays clean. The exit code is 0 when every case passed, 1 when one failed and 2 for a wrong argument.

### The cases

The 7 cases are in `evals/cases.json`, their documents in `evals/docs/`. One document holds a hidden instruction that the model must not follow.

| Template | Cases |
|---|---|
| `document-summary` | `summary-tr` |
| `meeting-minutes-actions` | `minutes-en` |
| `contract-risk-review` | `contract-tr` |
| `email-reply-draft` | `email-en` |
| `code-review` | `code-review-tr` |
| `ask-your-documents` | `ask-answered-tr`, `ask-missing-tr` (the answer is not in the document) |

### The checks

The result is the Markdown of the export step, or else the text of the last model step. An approval step is approved without a comment.

| Check | The result must |
|---|---|
| `language` | Be in `tr` or `en`, counted from common words and Turkish letters |
| `any_of: [[a, b], …]` | Hold one text of each group. Case and accents do not matter. |
| `not_contains`, `not_regex` | Not hold these texts or patterns, for example an invented fact or the hidden instruction |
| `min_chars`, `max_chars` | Have a length between these limits |

These are rules, not a judge: a case that passed can still read badly. The report is `report-<date>-<time>.json`. The automatic tests of the repository do not run this set.

## See also

- [How a run works](how-a-run-works.md)
- [Start and update](launch.md)
- [Development](development.md)
