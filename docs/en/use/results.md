# Results and history

**Run again** uses the YAML saved in the selected run, even if its template has since changed or disappeared. Text inputs come from that run. Choose file inputs again. Model calls use the tools available now.

Mehteran keeps local copies of used built-in templates and can recover a removed template from a saved run. New schedules keep their original workflow version. For older schedules, Mehteran uses the last saved run if available, then the current template.

- **On the page**: when a run ends, its first text result is shown formatted on the run's page, with a download for each file the workflow saved ("↓ Word", "↓ Markdown"). **Open in full** opens the reader. **Run again** opens the Run section with the same values (files are chosen again).
- **Read**: a Markdown result opens formatted (headings, lists, tables, links). **Formatted / Plain text** switches the view. Arabic, Persian or Urdu paragraphs read right to left.
- **Compare**: put the result next to the same result of another finished run of the same workflow. The paragraphs that differ are highlighted.
- **Edit**: change the text with a live preview and save it. The original output never changes; the reader then offers "Original" and "Edited".
- **Export**: export the edited version as Markdown, Word, HTML, PDF or EPUB.

![The result reader](../../assets/screens/en-reader.png)
*A result open in the reader: Formatted / Plain text, Edit, Download.*

## Example: a practice set with graphs

The template **Exam practice set (SAT, LGS, YKS)** writes original questions with an answer key. A model writes the key, a second step solves every question without the key, and a third compares the two and flags the questions where they disagree; the flagged questions are fixed before you approve the set. At the hard level about half of the math questions have a graph, and every geometry question has a figure. Mehteran draws the graphs itself from the data the model writes (a `figure` block), so the model writes no drawing code. The set is saved as a formatted HTML file, with the answer choices side by side.

[![Six hard SAT Math questions with graphs, made, checked and saved with Mehteran](../../assets/video/sat-en.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/sat-en.mp4)
*Six hard SAT Math questions with graphs: written, checked step by step and saved as HTML (52 seconds, shortened).*

## The run history

The **Runs** tab lists every run, grouped by workflow. The search finds the workflow name, the run's name and note, its main input and its status (case and accents are ignored). **Rename** gives a run a name and a note. **Delete** removes a finished run and its folder. **Delete old runs…** removes finished runs older than 30, 90 or 365 days and keeps working runs.
