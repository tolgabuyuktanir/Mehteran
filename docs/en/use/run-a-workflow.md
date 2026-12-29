# Run a workflow

On the **Workflows** tab, find a workflow and click **Open**. Its page opens with three sections: **Run** (the run form, shown first), **Instructions** (the steps in plain words, each AI step with its instruction) and **Runs** (this workflow's runs). The star and **⋯** (edit, duplicate, download, share, delete) are beside them.

1. Fill in the inputs: upload the file, type the text, choose the output language. The models are chosen automatically; to change them, open **Options**. **Same as last time** fills in the values of your last run (never files or anything like a password).
2. Read the line beside **Start the run**: the number of model calls and the tools. **Details** shows the whole estimate: the upper bound with retries, each tool's usage now, and where each step sends its text ("Sent to: Anthropic", "Stays on this computer").
3. Click **Start the run**. The run opens on the **Runs** tab, where you see each step live.

![The Run section of a workflow's page](../../assets/screens/en-runform.png)
*The Run section of "Document summary": the number of steps with a link to their instructions, then the inputs; the options and "Start the run" come below them.*

## Options of the Run section

- **Only models on this computer**: every step must use a local model. `auto` becomes `auto:local`; any other model is refused before the run starts. A workflow can require this with `privacy: local`. A workflow with a browser agent cannot: the box is off and says why.
- **Missing tools**: when a step or a file needs a tool that is not installed (for example Pandoc for EPUB), Mehteran names it when you start the run. It installs the tool after you agree and then starts the run.
- **Run once for each file**: choose up to 50 files. Each file becomes its own run with the same other inputs. At most 2 runs of the batch work at the same time.
- **Also save the results to this folder**: choose a folder. Mehteran confirms it the first time and never overwrites a file: an existing name gets " (2)", " (3)" and so on.

## Search sites for you

Two templates search sites with a read-only browser agent (Claude Code, the browser of the Setup tab) and compare what they find. **Find home or car listings**: the kind, buy or rent, the place, the features you want and a budget; you get a table of listings with links, each wanted feature marked ✓, ✗ or ?. **Find a place to stay (hotel)**: the place, the dates, the guests, a budget and your wishes; you get stays with total and nightly prices, rating, breakfast and cancellation terms. Both run without a window and take about 15 to 20 minutes. They never book, sign in or contact anyone. A site that blocks the search is named in the report with a link, so that you can look there yourself. If a site asks for a check, open it once with **Open the browser to sign in** under Setup → **Local tools** → **Browser for agent steps**.

## Experimental templates

Four templates carry an **Experimental** badge on their library card and a notice on their page: **Social video series** (it needs paid OpenAI and ElevenLabs API keys), **Find home or car listings**, **Find a place to stay (hotel)** (a browser agent on websites that change) and **Research and prepare an X post** (sharing on X). They work, but check the result before you use it.

## Stop, resume, retry

Everything that runs has a stop button (■): in the run list, on the run page and in the list of what runs now, in the top bar. **Resume** continues a failed, cancelled or interrupted run; the steps that finished are kept. A failed step can be retried alone. A run whose program ended (a closed terminal) shows as "interrupted" and can be resumed.
