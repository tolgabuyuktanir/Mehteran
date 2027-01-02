# Shared code

`mehteran/common/` holds the code that several parts of Mehteran use: processes, installations, documents and exports. It does not know requests, rights or workflows.

**In the architecture:** below the parts. The adapters, the worker and the steps call it ([the parts](architecture.md#the-parts)). **Code:** `mehteran/common/`. It uses only the Python standard library.

## The modules

| Module | What it does | Main functions |
|---|---|---|
| `system` | Process groups, stopping a process tree, locks on files, keeping the computer awake, opening a terminal | `stop_tree`, `try_lock`, `keep_awake` |
| `runtime` | Installs a command-line tool, a portable Node.js, the PDF reader (Poppler) and micromamba into `.runtime` | `install_tool`, `install_poppler` |
| `tools` | Finds the installed AI tools; their status, sign-in and model lists | `status`, `login`, `list_models` |
| `documents` | The text of PDF, Word, EPUB, Markdown and text files; the parts of a loop split by length; safe reading of `.xlsx` | `read_blocks`, `segment`, `split_long` |
| `pdfglyphs` | The glyphs of a PDF page with their places, for right-to-left text | `read` |
| `figure` | Draws the figures of a result as SVG from their data | `svg`, `standalone` |
| `export` | Word and HTML reports | `to_docx`, `to_html`, `inlines` |
| `calls` | The usage-limit messages of the tools, the JSON in an answer, and one call of a tool given by its command | `is_quota_message`, `quota_wait_seconds`, `parse_json`, `call_command` |
| `core` | Paths and file helpers of these modules | `write_text`, `read_json` |

## Who uses them

| Part | Modules |
|---|---|
| Adapters (`providers/`) | `system`, `tools`, `calls` |
| Worker (`worker.py`) | `calls`, `tools` |
| Steps and results (`nodes.py`, `tables.py`, `typst.py`, `office.py`, `pictures.py`) | `documents`, `export`, `figure` |
| Setup (`web.py`, `mehter install`) | `runtime`, `tools` |

`mehteran/tables.py` adds the tables to the reports of `export`.

## See also

- [Development](development.md)
- [AI tools](providers.md)
