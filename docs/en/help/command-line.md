# Command line

```bash
./mehter templates                          # list the templates
./mehter validate my-flow.yaml              # check a workflow file
./mehter run document-summary --input document=report.pdf --input language=en
./mehter run my-flow.yaml --input model=claude/opus@high
./mehter runs                               # the run history
./mehter resume <run> [--node <id>]         # continue a run, or retry one step
./mehter cancel <run>                       # stop a run
./mehter approve <run> <node>               # approve a waiting approval step
./mehter update                             # bring a git copy up to date
./mehter doctor                             # check the installed AI tools (no model call)
./mehter eval [--model m] [--case id ...] [--out folder]   # run the evaluation set
./mehter eval --compare before.json after.json   # compare two evaluation reports
./mehter --lang tr runs                     # messages in another language
```

`run` takes a template id or a path to a `.yaml` file. An input with several files takes `--input <id>=<file>` once per file. Ctrl+C cancels the run. Exit code: 0 finished, 3 waiting for an approval, 1 otherwise. On Windows, use `mehter` instead of `./mehter`.

## Check the AI tools: `mehter doctor`

An update of an AI tool can drop an option that Mehteran uses. `mehter doctor` checks each installed tool without a model call: every option that Mehteran passes must appear in the tool's `--help` (of its subcommand, for example `codex exec`). It also checks that Claude Code's `/usage` report can be read and whether Codex has a usage log. It prints one line per check. The exit code is 1 when a check failed.

## The evaluation set: `mehter eval`

`mehter eval` runs the cases of `evals/cases.json`: 7 cases over 6 core templates (`document-summary`, `meeting-minutes-actions`, `contract-risk-review`, `email-reply-draft`, `code-review`, `ask-your-documents`). One case asks a question that the document does not answer; one document hides an injected instruction. Rules check each result: the output language, the required facts, forbidden text and the length.

- The runs make real model calls with the tools of the Setup tab, so they use your usage limits.
- `--model` sets one model for every step of every case. `--case` runs only that case (repeat it for more).
- The runs use a temporary data folder, so your run history stays clean. The report (JSON) goes to `<data>/evals/`, or to `--out`.
- `--compare` shows what changed between two reports, for example before and after you changed an instruction.
- The checks are rules, not a judge: a passed case can still read badly.
