# Development

- Tests: `python3 -m unittest discover tests` (the Mehteran tests are `tests/test_mehteran_*.py`; they use the fake tool `tests/mehteran_fake_llm.py`, set `MEHTERAN_HOME` to a temporary folder and make no network calls). CI (`.github/workflows/checks.yml`) runs `ruff check mehteran tests`, the Markdown renderer test (`node --test tests/mehteran_markdown_test.mjs`) and the unit tests on Ubuntu (Python 3.11 and 3.14), macOS and Windows (Python 3.12). CI does not run `mehter eval`: it makes real model calls.
- Code: `mehteran/` (stdlib only). The parts that matter here: `mehteran/common/` (shared code, see [Shared code](shared-code.md)), `mehteran/update.py` (`mehter update` and keeping the book translation), `mehteran/doctor.py` (`mehter doctor`), `mehteran/evals.py` (`mehter eval`), `mehteran/settings.py` (the providers and the settings file), `mehteran/providers/` (the adapters). The evaluation set is in `evals/` (`cases.json`, `docs/`). YAML: PyYAML 6.0.2, pure Python, vendored in `mehteran/_vendor/yaml/` (MIT license there), used only through the safe loader and safe dumper.
- A new node type: add a `NodeType` to `mehteran/nodes.py` (`register(...)`) with a label, a description and labelled config fields. The schema and the engine pick it up. `GET /api/node-types` describes every type for the editor's forms: `[{type, label, description, outputs: [{name, kind}], outputs_from ("formats" for document.export, else null), joins, branches, takes_retries, default_retries, default_timeout, timeout_per_call, config: [{name, kind (template | localized | int | bool | choice | formats | id), widget ("area", "provider" or ""), required, default, label, help, options: [{value, label}], min, max (int only), item_fields (fields that take {{item.*}})}]}]`; labels and help are `{tr, en}`.
- Interface: `mehteran/ui/` (vanilla JavaScript, no build step): `app.js` (tabs, the library, the Run section, Runs, Setup), `editor.js` (the visual editor), `canvas.js` (the canvas, also used by the run monitor). Every element is made with DOM calls and text nodes, never from HTML text.

## The documentation and the website

The documentation is Markdown in `docs/en/` and `docs/tr/`: the same file names in both languages. `docs/sidebar.json` holds the groups and the order of the pages, and the `section` of each group: `guide`, `technical` or `reference`. Three places show the same files: GitHub, the website and Mehteran's own guide (`GET /api/docs`, `mehteran/ui/guide.js`). A new page needs a file in both languages and a line in `docs/sidebar.json`; `tests/test_mehteran_web.py` checks this.

The website is in `website/`, made with [Docusaurus](https://docusaurus.io). It needs Node.js 20 or later:

```
cd website
npm ci
npm start                        # English, with live changes
npm start -- --locale tr         # Turkish
npm run build                    # both languages into website/build; a broken link or heading stops it
```

- The three sections are the first links in the bar at the top, and each has its own menu (`website/scripts/sidebars.mjs`). GitHub and the guide inside Mehteran show all groups in one list.
- The start page of the documentation on the website is `website/src/components/DocsHome.js`. It takes the place of `docs/<language>/README.md`, which GitHub and the guide inside Mehteran show. `website/src/css/docs.css` has the styles of the documentation pages.
- **Older versions.** `website/older-versions.json` names them. `npm run build` takes the pages of each version in `here` from its git tag (`website/scripts/versions.mjs`) and shows them under `/docs/<version>/`, with a note that links to the newest version. The copies are not in the repository, so the tags must be on the computer: `git fetch --tags`. A version in `github` is a link to its files on GitHub.
- The start page is `website/src/pages/index.js`, the footer `website/src/theme/Footer/`, the colours `website/src/css/custom.css`.
- The figures of the reference pages are made by `scripts/docs_figures.py`: one function for each figure, with its texts in both languages. `python3 scripts/docs_figures.py` writes `docs/assets/figures/<name>-<en|tr>.svg`. Change the script, never a file. A figure is a plain SVG with its own style and CSS animations, so the same file works on GitHub, on the website and in Mehteran's guide. It follows the light or dark scheme, and stands still for a reader who asked for less motion. `tests/mehteran_figures_browser.py` (Playwright) checks that the files are up to date and that no text leaves its box.
- In a page, a figure is a picture with its caption on the next line, between two `*`. The alternative text says what the figure shows, and the text of the page has the same facts: the search and the models read only the text.
- Pictures and videos stay in `docs/assets/`; `website/scripts/assets.mjs` copies them before a build. The site loads nothing from other servers.
- `.github/workflows/website.yml` builds the site for each pull request that changes it, and publishes it from `main`.
- `website/static/docs.html` sends the addresses of the old one-page documentation to the new pages.

## Not included

Deliberately left out: registering any command-line tool from the interface, steps that run shell commands, and an online place to share workflows (sharing is a file: "Share" and "Import").
