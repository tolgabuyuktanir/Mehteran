# The book translation

The book translation app (`pipeline/`, `./translate`) was part of this repository. It is no longer part of Mehteran: no tab, card, run list, activity entry or API route of Mehteran shows it. An old `#translation` address opens the Workflows tab.

A computer that used it keeps it (`mehteran/update.py`, `keep_translation`):

- "Used" means: `books/` in the code folder holds a book (a folder), or the code folder has its `config.toml`.
- When its code is missing (`pipeline/core.py`), Mehteran puts the translation app's files back from the git history into the same place, once: `pipeline/`, `translate`, `translate.cmd`, `scripts/start.sh`, `scripts/start.cmd`, `Open Interface.command`, `Open Interface.bat`, `config.default.toml`, `prompts/defaults/`, `docs/guide.md`, `docs/guide.tr.md`. `mehter update` does it after the merge; every other `mehter` command does it at its start.
- `./translate ui` (Windows: `translate ui`), the books, the settings and the instructions keep working as before. The user's own files (`books/`, `config.toml`, `prompts/*.md`, `prompts/custom/`, `glossary/`) were never in git, so no update touched them.
- The restored paths are in `.gitignore`, so later updates leave them alone. The translation app gets no more updates.
- A copy without git history (installed from npm or a zip file) is not changed. A new installation does not get the translation app.
