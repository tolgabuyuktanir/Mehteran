# Reading and editing results

A result is the text or file that a run leaves for you. You can read it on the page, compare it with an earlier one, change it and save it in another format. The original output never changes.

**In the architecture:** **Result**, the last part of the way ([the parts](architecture.md#the-parts)). **Code:** `mehteran/ui/app.js`, `mehteran/ui/markdown.js`, `mehteran/common/figure.py`, `mehteran/nodes.py`. **How to use it:** [Results and history](../use/results.md).

Everything here happens on your computer. Reading, comparing, editing and exporting call no model.

## Read

When a run has ended, its results box shows the first text result, formatted. **Open in full** opens the reader. Above the text is one download for each file that the workflow saved, for example "↓ Word". Each other Markdown result has its own button, and the outputs of a step open in the same reader. Pictures are shown, videos play with their subtitles, and JSON is set in lines.

**Formatted** and **Plain text** switch the view. This browser remembers the choice.

The renderer, `mehteran/ui/markdown.js`, follows these rules:

| In the text | What you see |
|---|---|
| Headings, lists, block quotes, code, GFM tables, bold, italic, strikethrough, horizontal rules | Formatted |
| A line break inside a paragraph | Kept, as in the exported documents |
| Arabic beside English | Each block finds its own direction (`dir="auto"`), in any interface language. A list, quote or table follows the first letter of its text. |
| A link | Opens in a new tab when it is an `http` or `https` address (`rel="noopener noreferrer"`). Any other address keeps only its text. |
| Raw HTML | Stays text. The page is built from DOM calls and text nodes, never from a string of HTML. |
| A code block marked `figure` | A drawing ([below](#figures)) |

## Compare

**⇄ Compare** in the results box puts the result beside the same result of another finished run. It offers the runs of the same template, with an earlier one chosen first. A run without a template is compared with runs of the same workflow id.

Choose the other run, and the result when there are several. **Highlight the paragraphs that differ** works in the formatted view. When nothing differs, the page says "The two results are the same". In a narrow window the results stand one below the other.

## Edit

**✎ Edit** in the reader shows the text on the left and its formatted preview on the right. A narrow window shows only the text. **Save** writes your version beside the original, as `<run>/edited/<node>.<name>.md`.

After that the reader offers **Original** and **Edited**, the edited version first, and the time of the last change. Before unsaved changes are lost, the page asks.

You can edit the Markdown outputs of a step (`nodes/<node>/<name>.md`), up to 1 MB.

## Export

Once an edited version exists, the reader can save either version in one of ten formats and download it. Choose the version, then the format, then **Export**. The browser remembers the last format.

| Format | How it is made |
|---|---|
| Markdown, HTML | By Mehteran |
| Word | By Mehteran. With Pandoc when it is installed and the text has formulas. |
| PowerPoint | By Mehteran |
| PDF | With Typst |
| EPUB | With Pandoc |
| E-mail (`.eml`) | A draft that your mail program opens. Mehteran does not send it. |
| CSV, Excel, JSON | Only when the text holds a Markdown table or JSON. CSV and Excel need a list in the JSON. |

The title is the name of the workflow. The language is the first `language` input of the run, else English. The export uses the code of the export step (`nodes.export_document`), so a document looks the same from both. A format whose tool is missing says what to install: "PDF export needs Typst. Install Typst on the Setup tab."

The file is saved as `<run>/edited/<node>.<name>.<format>`, or `<node>.<name>.original.<format>` for the original version. Markdown needs no new file.

## Figures

A model can put a figure into its answer. It writes only data, as one JSON object in a code block marked `figure`, and Mehteran draws it as SVG. A block that is not a valid figure stays a code block. The template **Exam practice set** uses figures.

```json
{"type": "plot", "alt": "A parabola", "x": [-6, 6], "y": [-4, 8], "grid": 1,
 "items": [{"fn": "0.5(x - 2)^2 - 3"}, {"points": [[2, -3, "A"]]}]}
```

| Field | Meaning |
|---|---|
| `type` | `plot` (a coordinate plane, the default) or `bar` (a bar chart) |
| `alt` | Required: the description for screen readers, at most 600 characters |
| `caption`, `xlabel`, `ylabel` | Optional texts, at most 200, 60 and 60 characters |
| `x`, `y`, `grid` | The range of each axis and the distance of the grid lines |
| `"axes": false` | A geometric figure without axes, with equal scales |
| `items` | What a plot shows, at most 40 items |
| `bars` | The bars of a bar chart, at most 24: `[["Mon", 12], …]` |

| Item of a plot | What it draws |
|---|---|
| `{"fn": "0.5(x - 2)^2 - 3"}` | A function of `x`, at most 160 characters: numbers, `+ - * / ^`, parentheses, `pi`, `e` and `sqrt abs sin cos tan exp ln log`. It is parsed by hand and never run as code. |
| `{"line": [[x, y], …], "closed": true, "fill": true}` | A line or a filled shape |
| `{"points": [[x, y, "A"], …]}` | Points with a label of at most 32 characters |
| `{"circle": [x, y, r]}` | A circle |
| `{"text": "8 cm", "at": [x, y]}` | A text at a place |

A figure holds at most 2000 points, and `color` takes 0 to 3. The rules are in `mehteran/common/figure.py` for the export and in `mehteran/ui/markdown.js` for the reader. `tests/test_mehteran_figure.py` checks that both draw the same figure.

| Exported to | The figure becomes |
|---|---|
| HTML | The same SVG. Answer choices "A) …" to "F) …" in one paragraph become a grid of boxes. |
| PDF, EPUB | A picture |
| Word, PowerPoint | A picture that Typst draws. Without Typst, the description in italics. |
| E-mail | The description |

## The routes

They need the session key, like every route of a run. `<output>` is the path of the original output in the run folder, for example `nodes/report/text.md`.

| Route | Answer |
|---|---|
| `GET /api/runs/<run>/edits/<output>` | `{path, exists, text, modified, limit}` |
| `PUT /api/runs/<run>/edits/<output>` `{text}` | `{path, exists, size, modified}`. More than 1 MB of UTF-8 text: 413. |
| `POST /api/runs/<run>/edits/<output>` `{format, version}` | `{path, size}`. `version` is `edited` (default) or `original`. Unknown format or missing tool: 400. No edited version yet: 404. |

The answer is 404 for a path that is not a Markdown output of a step or that leaves the run folder, and for an `edited` folder that is a link to another place. The edited files belong to the run: **All files** lists them.

## See also

- [Run history, batches and sharing](run-history.md)
- [Local models and local tools](local-tools.md)
- [Workflow file](workflow-file.md)
