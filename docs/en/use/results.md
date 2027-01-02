# Results and history

Every run keeps its results, its inputs and its steps on this computer. You read, compare, edit and export a result on the page, and you find each earlier run in the **Runs** tab.

## Get the result

When a run ends, its page shows the first text result, formatted. Above it is a download for each file that the workflow saved, for example "↓ Word" or "↓ Markdown". **Open in full** opens the reader.

![The result reader](../../assets/screens/en-reader.png)
*A result open in the reader: Formatted / Plain text, Edit, Download.*

## Read, compare, edit, export

- **Read.** The reader shows headings, lists, tables and links. **Formatted** and **Plain text** switch the view. Arabic, Persian or Urdu paragraphs read right to left.
- **Compare**, on the page of the run, puts the result next to the same result of another finished run of the same workflow. The paragraphs that differ are highlighted.
- **Edit** changes the text, with a live preview. The original output never changes. After you save, the reader offers **Original** and **Edited**.
- **Export** saves the edited version as Markdown, Word, HTML, PDF or EPUB. PDF needs Typst and EPUB needs Pandoc. See [Local models and tools](local-models.md).

## Run again

**Run again** opens the **Run** section with the values of the earlier run. Choose the files again.

- **The same workflow.** The run uses the workflow as it was saved in that run, even if its template has since changed or disappeared.
- **The tools of today.** The model calls use the tools that are available now.
- **Removed templates.** Mehteran keeps local copies of the built-in templates that you used, and can recover a removed template from a saved run.
- **Schedules** keep the version of the workflow that they were made with. For an older schedule, Mehteran uses the last saved run, else the current template.

## The run history

The **Runs** tab lists every run, grouped by workflow.

| You want to | Do this |
|---|---|
| Find a run | Search for the workflow, the name or note of the run, its main input or its status. Case and accents do not matter. |
| Name a run | **Rename** gives it a name and a note. |
| Delete one run | **Delete** on the page of a finished run moves it to the **Trash**. You can restore it there. |
| Free disk space | **Delete old runs…** deletes finished runs older than 30, 90 or 365 days for good, also those in the Trash. Runs that work are kept. |

Results that you saved to a folder of your own are not deleted with a run.

## Example: a practice set with graphs

The template **Exam practice set (SAT, LGS, YKS)** writes original questions with an answer key.

1. A model writes the questions, and then the answer key.
2. A second step solves every question without the key.
3. A third step compares the two and flags the questions where they disagree. These are fixed.
4. You approve the set. Then it is saved as a formatted HTML file, with the answer choices side by side.

At the hard level, about half of the math questions have a graph, and every geometry question has a figure. Mehteran draws the graphs itself from data that the model writes (a `figure` block), so the model writes no drawing code.

[![Six hard SAT Math questions with graphs, made, checked and saved with Mehteran](../../assets/video/sat-en.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/sat-en.mp4)
*Six hard SAT Math questions with graphs: written, checked step by step and saved as HTML (52 seconds, shortened).*

## See also

- [Reading and editing results](../reference/reading-results.md)
- [Run history, batches and sharing](../reference/run-history.md)
- [Your data](../help/your-data.md)
