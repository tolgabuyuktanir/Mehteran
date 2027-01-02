# Command line

Everything about workflows also works in a terminal. The commands use the same workflows, runs and settings as the page in the browser, and the same rules for models. Chats and projects are only in the page.

On Windows, write `mehter` instead of `./mehter`. With npm, write `npx mehteran`.

## The commands

### Workflows and runs

```bash
./mehter templates                       # list the workflows
./mehter validate my-flow.yaml           # check a workflow file
./mehter run <workflow> --input name=value
./mehter runs                            # the run history
./mehter resume <run> [--node <id>]      # continue a run, or retry one step
./mehter cancel <run>                    # stop a run
./mehter approve <run> <node>            # approve a waiting step
./mehter reject <run> <node>             # reject it
./mehter schedules                       # the scheduled runs
```

### Mehteran itself

```bash
./mehter ui                              # start the interface
./mehter background on|off|status        # start it by itself when you sign in
./mehter update                          # bring a git copy up to date
./mehter doctor                          # check the installed AI tools
./mehter eval                            # run the evaluation set
./mehter --lang tr runs                  # messages in another language
```

`./mehter -h` lists all commands. The details are in the [command line reference](../reference/command-line.md).

## Run a workflow

```bash
./mehter run document-summary --input document=report.pdf --input language=en
./mehter run my-flow.yaml --input model=claude/opus@high
```

- **The workflow** is the id of a template or the path of a `.yaml` file.
- **An input with several files** takes `--input <id>=<file>` once for each file.
- **One model for every step:** add `--every-step codex`.
- **Stop:** Ctrl+C cancels the run.

| Exit code | Meaning |
|---|---|
| 0 | The run finished |
| 2 | An `--input` has no `=` |
| 3 | The run waits for an approval |
| 1 | Anything else |

## Check the AI tools: `mehter doctor`

An update of an AI tool can drop an option that Mehteran uses. `mehter doctor` checks this without a model call:

- **Each installed tool:** every option that Mehteran passes must be in the tool's `--help` (of its subcommand, for example `codex exec`).
- **Claude Code:** its `/usage` report can be read.
- **Codex:** whether it has a usage log. A missing log is not a failure.

It prints one line for each check. The exit code is 1 when a check failed or when no AI tool is installed.

## The evaluation set: `mehter eval`

`mehter eval` runs ready workflows with real models on fixed inputs, and rules check the results. Use it to see whether a change of an instruction or of a model made things better or worse.

```bash
./mehter eval [--model m] [--case id ...] [--out folder]
./mehter eval --compare before.json after.json
```

| Option | What it does |
|---|---|
| `--model` | Sets one model for every step of every case |
| `--case` | Runs only that case; repeat it for more |
| `--out` | The folder of the report. Without it, the report (JSON) goes to `evals/` in the [data folder](your-data.md) |
| `--compare` | Shows what changed between two reports |

- **The cases** are in `evals/cases.json`: 7 cases over 6 core templates (`document-summary`, `meeting-minutes-actions`, `contract-risk-review`, `email-reply-draft`, `code-review`, `ask-your-documents`). One case asks a question that the document does not answer. One document hides an injected instruction.
- **The rules** check the output language, the required facts, forbidden text and the length. They are no judge: a passed case can still read badly.
- **The cost:** the runs make real model calls with the tools of Setup, so they use your usage limits.
- **Your history stays clean:** the runs use a temporary data folder.
