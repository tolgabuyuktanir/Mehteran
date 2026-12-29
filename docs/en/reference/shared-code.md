# Shared code

Mehteran's own code does not depend on the book translation app. The code that its parts share is in `mehteran/common/` (Python standard library only):

| Module | Used for |
|---|---|
| `mehteran.common.system` | process groups, stopping a process tree, the run lock, keeping the computer awake |
| `mehteran.common.runtime` | installing a tool into `.runtime` (`install_tool`; `mehter install`, started by the Setup tab), the PDF reader (Poppler) and micromamba |
| `mehteran.common.tools` | finding the installed tools; their status, sign-in and model lists (Setup tab) |
| `mehteran.common.documents` | the text of PDF, Word, EPUB, Markdown and text files (`read_blocks`); the parts of a loop split by length (`segment`, `split_long`); reading .xlsx safely (`_parse_xml`, `_zip_read`) |
| `mehteran.common.export` | Word and HTML reports (`to_docx`, `to_html`, `inlines`; `mehteran/tables.py` adds the tables) |
| `mehteran.common.calls` | the usage-limit messages of the tools (`is_quota_message`, `quota_wait_seconds`, `QuotaError`), `parse_json`, `stream_json_answer`, and one call of a provider given by its command (`call_command`) |
| `mehteran.common.core` | paths and file helpers of these modules |
