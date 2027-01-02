# Run history, batches and sharing

Mehteran keeps every run with its inputs, its steps and its results on your computer. This page describes the list of runs, how you start many runs at once, where results can go, and how a workflow travels to another person.

**In the architecture:** What is left after **Orchestration** and **Result** ([the parts](architecture.md#the-parts)). **Code:** `mehteran/history.py`, `mehteran/history_routes.py`, `mehteran/store.py`, `mehteran/needs.py`, `mehteran/sharing.py`. **How to use it:** [Results and history](../use/results.md).

## The list

The Runs tab shows the newest 200 runs; **Show older runs** adds the next ones. The search looks in all runs: in the name of the workflow, the name and note of the run, its main input, its id and its status. Case and accents do not matter.

| Row | When |
|---|---|
| The group **Scheduled**, at the top | Runs that a [schedule](schedules.md) started |
| A group with the name of a workflow | Two or more of its runs. A click on the title folds the group, and this browser remembers it. |
| One row for a batch | Runs that were started together, with their progress ("2/5 done") |
| A single row | One run of a workflow, with the name of the workflow |

A row shows the main input of the run: the name of its first file, or else the first 40 characters of its first text or address. A run that works has a stop button (■).

**✎ Rename** on the page of a run gives it a name (at most 120 characters) and a note (at most 2000). The name takes the place of the workflow name. The note stands under the title and in the tooltip of the row. An empty text removes it.

## The page of an ended run

- **A finished run** folds its drawing, steps and log into one line, "4/4 steps · 1 min · show the flow". The results get the room.
- **A failed run** stays open. At the top it says which step stopped it, why, and what to do next. Depending on the cause you can resume, go on with another model, install a missing tool or open Setup to sign in.
- **Run again** uses the workflow as it was saved in that run. You choose the files again. The choice "Only models on this computer" stays.

What resume and retry keep is in [How a run works](how-a-run-works.md).

## Delete and restore

| You want to | Do this | What happens |
|---|---|---|
| Remove one run | **Delete** on the page of an ended run | The run moves to the **Trash**. Its data stays on the disk. |
| Take it back | **Restore** in the **Trash** | The run is in the list again. This works until old runs are deleted. |
| Free disk space | **Delete old runs…** under the search | Ended runs older than 30, 90 or 365 days are deleted for good, also those in the Trash |

The window of **Delete old runs…** first says how many runs and how many bytes will go, and how large the data and the free space are. The records of usage stay, unless you check **Also delete usage records older than the selected period**.

These rules protect you:

- A run that is queued, working or waiting for an approval is not deleted. The same holds for a run whose lock (`executions/<run>/.lock`) another process holds. Stop it first.
- Only paths inside the data folder are removed. A link in a run folder is removed as a link and never followed.

### Limits that you can set

By default Mehteran deletes nothing by itself. You can set limits in `<data>/configurations/engine.toml`:

| Field | Meaning |
|---|---|
| `retain_runs_days` | Deletes ended runs older than this number of days (1 to 3650) |
| `retain_usage_days` | The same for the records of usage |
| `max_run_storage_gib` | No new run starts when the run folders together have reached this size |

A run also does not start when its files are larger than the free disk space.

## Missing tools

When you press **Start the run** or save a schedule, Mehteran looks at the steps and the file names and compares them with what is installed. The workflow file does not have to say anything.

When a local tool is missing, the window **Tools this workflow needs** names it with its size, its source and the steps that need it:

- **Install and start** installs the tools one after the other, then starts the run.
- **Start without them** starts at once.
- **Cancel** stops a running install. Only the PDF reader finishes its own.

The list knows PDF reading, text recognition, speech to text, Pandoc, Typst, FFmpeg, the browser of agent steps, pictures on this computer, and Python with the packages of a step. AI tools are not in it. A missing connection, skill or own model, and a permission that a step needs, come in a window before this one ([Connections and skills in AI steps](step-connections.md)).

Some needs show only during the work, for example that a PDF is a scan. Then that step fails, and the page of the run offers **Install and resume**. Code: `mehteran/needs.py`, `mehteran/ui/needs.js`; `POST /api/needs`, `POST /api/needs/allow`.

## Once for each file

**Run once for each file** stands under an input that takes one file. Choose up to 50 files. Each one becomes its own run with the same other inputs, and the estimate multiplies the calls by the number of files.

- At most 2 runs of a batch work at the same time. The others wait as "queued". Each tool also keeps its own limit **At once** ([AI tools](providers.md)).
- A batch counts as work that nobody watches. Without your permission under **Setup** → **Order and permissions** it uses only local models and tools that bill an API key ([Subscriptions and the providers' terms](provider-terms.md)).
- When Mehteran starts again, it goes on with the queued runs.

`POST /api/runs` with `"batch": {"input": "<file input>", "files": [<upload ids>]}` answers `{batch, ids, id}`.

## Results in a folder of yours

**Also save the results to this folder** copies the results when a run succeeds, also for a batch or a schedule. These are the outputs of the workflow, or else the files that its steps saved.

1. You choose a folder ([Projects](projects.md) describes the picker).
2. The server checks it. It must be an absolute path to an existing folder that Mehteran can write to. System folders (`/`, `/etc`, `/usr`, `/System`, `/Library`, `~/Library`, `C:\Windows`, `Program Files` and others), the folder of Mehteran and its data folder are refused.
3. The first time, a window asks you to confirm the folder. Mehteran then remembers it for this workflow in `<data>/configurations/output_folders.json`.
4. After the run, its page says where the files went, or why they could not be saved.

Nothing is overwritten: a name that exists gets " (2)", " (3)" and so on. A run of a batch puts the name of its file first, for example "invoice-3 - report.docx".

## Share and import a workflow

**⋯** → **Share** on the page of a workflow downloads `<id>.mehteran.yaml`. It holds the workflow, your name if you type one (`author`, at most 80 characters) and the template that it came from (`based_on`). It holds no key and no password.

**Import** reads such a file, a pasted text or an `https` address (**From a web address**, **Fetch**, at most 256 KB). You can also drop a `.yaml` file on the library. Nothing is saved before you have seen the preview:

- the description, the author, the drawing, the inputs and the problems;
- what the workflow needs here: models, local tools, connections, skills, own models and web pages;
- every instruction that it sends to a model.

**Add to my workflows** saves it. When the id is taken, the page asks for a new one. A file that holds a key or a password is refused. More is in [Built-in templates](templates.md).

## The routes

| Route | What it does |
|---|---|
| `GET /api/runs?q=&before=` | The list, 200 runs at a time |
| `PUT /api/runs/<run>/label {label, note}` | Name and note |
| `DELETE /api/runs/<run> {"trash": true}` | Moves the run to the Trash. Without `trash` it deletes the rows and the folder `executions/<run>` for good; with `{"dry_run": true}` it only answers `{size, deletable}`. |
| `GET /api/runs/trash`, `POST /api/runs/<run>/restore` | The Trash |
| `GET /api/storage` | The size of the data and the free space |
| `POST /api/runs/cleanup {days, dry_run, prune_usage}` | Deletes old runs (1 to 3650 days) |
| `GET /api/output-folders/<source>/<id>`, `POST /api/output-folders/check {path}` | The folder of a workflow; the check answers `{path, problem, confirmed}` |
| `POST /api/runs {output_dir, output_confirmed, …}` | Starts a run that also saves to a folder |
| `GET /api/templates/<source>/<id>/share?author=<name>` | The file to share |
| `POST /api/templates/fetch {url}`, `/preview {yaml}`, `/import {yaml, id}` | Import |

## See also

- [Reading and editing results](reading-results.md)
- [The data folder](data.md)
- [Usage, model switching and logs](usage-and-logs.md)
