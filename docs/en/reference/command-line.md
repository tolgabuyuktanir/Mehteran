# Command line reference

Run the social video workflow with the command below. The web interface, CLI and scheduler use the same workflow engine. The CLI prints the run ID at the script approval, the audio preview path at the voice approval, and the ZIP path at completion.

Save your OpenAI and ElevenLabs API keys under Setup → Image and video services. Paste a new value to replace a key or use Remove saved key. When there is no saved key, Mehteran uses `OPENAI_API_KEY` and `ELEVENLABS_API_KEY` from its startup environment. The default script model is Opus through Claude Code. Enter the voice ID on the same screen to select a voice available in your ElevenLabs account, such as a native Turkish narrator. The `MEHTERAN_VIDEO_VOICE_ID` environment variable is also supported.

```sh
./mehter run builtin:topic-video-series --input "topics=Zeytin ağacı nasıl büyür?" --input language=tr
./mehter approve RUN_ID review
./mehter approve RUN_ID listen
```

```bash
./mehter templates                               list the templates
./mehter validate my-flow.yaml                   check a workflow file; lists every problem
./mehter run document-comparison \
    --input documents=old.docx --input documents=new.docx \
    --input model=claude/opus@high --input language=tr
./mehter run document-comparison \
    --input mode=set --input documents=a.pdf --input documents=b.docx --input documents=c.md
./mehter runs                                    the run history
./mehter resume <run> [--node <id>]              continue a run, or retry one failed node
./mehter cancel <run>                            stop a run
./mehter approve <run> <node> [--comment ...]    approve a waiting approval node (reject: the same)
./mehter schedules                               the scheduled runs
./mehter background on|off|status                start Mehteran in the background at sign-in
./mehter update                                  bring a git copy up to date (see "Updates")
./mehter doctor                                  check that the installed AI tools still take Mehteran's options
./mehter eval [--model m] [--case id ...] [--out folder]   run the evaluation set
./mehter eval --compare before.json after.json   compare two evaluation reports
```

`run` takes a template id (`builtin:<id>`, `user:<id>` or a bare id) or a path to a `.yaml` file. An input with `multiple: true` takes `--input <id>=<file>` once per file. `--every-step <model>` runs every step with one model (`codex`, `claude/opus@high`, `auto`). It shows the status of each node until the run ends. Ctrl+C cancels the run. Exit code: 0 finished, 3 waiting for an approval, 1 otherwise.

Very old installations had a book translation app. It is no longer part of Mehteran. On a computer that used it, each command puts its files back from the git history once, so that it goes on working (`keep_translation` in `mehteran/update.py`).

## `mehter doctor`

`mehteran/doctor.py`. Mehteran calls the tools with fixed options (`mehteran/providers/`) and reads what some of them report about their usage limits (`mehteran/usage.py`). An update of a tool can drop an option or change a report. For each installed command-line tool, without a model call:

- every `--` option of Mehteran's command must appear in the tool's `--help` (of its subcommand when the command starts with one, as `codex exec`);
- Claude Code: its `/usage` report can be read (it answers from the account, without a model call);
- Codex: its newest session log has a usage entry that can be read (missing until Codex was used once interactively; this is not a failure).

It prints one line per check (`✓` or `✗`, the tool, the message). The exit code is 1 when a check failed, and when no AI tool is installed.

## `mehter eval`

`mehteran/evals.py` runs the evaluation set: built-in templates with real models on fixed inputs, checked by rules. The cases are in `evals/cases.json`, their documents in `evals/docs/`. There are 7 cases over 6 core templates: `summary-tr` (`document-summary`), `minutes-en` (`meeting-minutes-actions`), `contract-tr` (`contract-risk-review`), `email-en` (`email-reply-draft`), `code-review-tr` (`code-review`), `ask-answered-tr` and `ask-missing-tr` (`ask-your-documents`; in the second one the answer is not in the document). One document holds a hidden injected instruction.

- Checks of a case: `language` (`tr` or `en`: the result must be in that language, counted from common words and Turkish letters); `any_of: [[a, b], ...]` (each group needs one of its texts in the result; case and accents ignored); `not_contains` / `not_regex` (texts or patterns that must not appear, for example an invented fact or the hidden instruction); `min_chars` / `max_chars`.
- The result is the Markdown of the workflow's export step (else the text of its last model step). An approval step is approved without a comment.
- `--model` sets one model for every step of every case (for example `claude/haiku`; default: the templates' own models). `--case <id>` runs only that case (repeatable). `--out` sets the folder of the report.
- Every run makes real model calls with the tools of the Setup tab: it uses their usage limits. The runs use a temporary data folder with a copy of the Setup tab's settings, so the run history stays clean.
- The report (JSON, `report-<date>-<time>.json`) goes to `<data>/evals/` (or `--out`). `--compare before.json after.json` shows what changed between two reports, for example before and after a change of the instructions.
- The exit code is 0 when every case passed, 1 otherwise, 2 for a wrong argument.
- The checks are rules, not a judge: a passed case can still read badly. CI does not run the evaluation set.
