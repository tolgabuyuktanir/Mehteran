# Run a workflow

A workflow does a job in steps that are set once: read a document, ask a model, check the answer, save a file. You fill in the inputs and start it. Each step is played by the model that fits it, and you see every step while it works.

## Start a run

1. Open the **Workflows** tab, find a workflow and click **Open**.
2. Fill in the inputs: choose the file or drag it onto its field, type the text, choose the output language. What the run needs stands first; you can leave the fields under **Optional** as they are. **Same as last time** fills in the values of your last run, but never files or anything like a password.
3. To change the models, open **Options**. Otherwise they are chosen automatically, in your order.
4. Read the line beside **Start the run**: the number of model calls and the tools.
5. Click **Start the run**. The run opens in the **Runs** tab, and you see each step live.

![The Run section of a workflow's page](../../assets/screens/en-runform.png)
*The Run section of "Document summary": the number of steps with a link to their instructions, then the inputs; the options and "Start the run" come below them.*

### Before you start: cost and privacy

**Details**, beside **Start the run**, shows the whole estimate:

- the highest number of calls, with retries;
- how much of each tool's usage limit is used now;
- where each step sends its text, for example "Sent to: Anthropic" or "Stays on this computer".

### The page of a workflow

| Section | What you find there |
|---|---|
| **Run** | The inputs, the options and the start button |
| **Instructions** | The steps in plain words, each AI step with its instruction |
| **Runs** | The runs of this workflow |

The star marks a favorite. The **⋯** menu has edit, duplicate, download, share and delete.

## Options

| Option | What it does |
|---|---|
| **Only models on this computer** | Every step must use a local model. An automatic choice takes only local models. Any other model is refused before the run starts. |
| **Run once for each file** | You choose up to 50 files. Each one becomes its own run with the same other inputs. At most 2 runs of the batch work at the same time. |
| **Also save the results to this folder** | You choose a folder and confirm it the first time. Mehteran never overwrites a file: an existing name gets " (2)", " (3)" and so on. |

- **A workflow can require local models** with `privacy: local`.
- **A workflow with a browser agent cannot use only local models.** The box is off and says why.
- **Batch runs follow the rule for scheduled runs.** They use a subscription only if you allowed it. See [Subscriptions and the providers' terms](../start/provider-terms.md).
- **A missing tool is named when you start**, for example Pandoc for EPUB. Mehteran installs it after you agree, and then starts the run.

## Stop, resume, retry

- **Stop.** Everything that runs has a stop button (■): in the list of runs, on the run's page, and in the list of what runs now in the top bar.
- **Resume** continues a failed, cancelled or interrupted run. The steps that finished are kept and not paid for twice.
- **Retry.** You can retry a failed step alone.
- **After a closed terminal**, the run shows as "interrupted". You can resume it.
- **At a usage limit**, a step waits or another model goes on. See [Usage limits](usage-limits.md).

## Search sites for you

Two templates search sites with a browser agent and compare what they find. They need Claude Code and **Browser for agent steps** from the **Setup** tab.

| Template | You give | You get |
|---|---|---|
| **Find home or car listings** | The kind, buy or rent, the place, the features you want, a budget | A table of listings with links; each wanted feature is marked ✓, ✗ or ? |
| **Find a place to stay (hotel)** | The place, the dates, the guests, a budget, your wishes | Stays with total and nightly prices, rating, breakfast and cancellation terms |

- **They only read.** They never book, sign in or contact anyone.
- **Time.** They run without a window and take about 15 to 20 minutes.
- **A site that blocks the search** is named in the report with a link, so that you can look there yourself.
- **A site that asks for a check**: open it once with **Open the browser to sign in**, under **Setup** → **Local tools** → **Browser for agent steps**.

## Experimental templates

Four templates carry the badge **Experimental** and a notice on their page. They work, but check the result before you use it.

- **Social video series** needs paid API keys of OpenAI and ElevenLabs. See [Social video series](video-series.md).
- **Find home or car listings** and **Find a place to stay (hotel)** read websites that change.
- **Research and prepare an X post** prepares a post for X. You send it yourself.

## See also

- [Results and history](results.md)
- [Build a workflow](../build/build-a-workflow.md)
- [Schedules and the background](../reference/schedules.md): start a workflow without you
- [How a run works](../reference/how-a-run-works.md)
