# Security design

- The interface listens only on `127.0.0.1`. Requests must be addressed to `127.0.0.1:<port>` or `localhost:<port>`.
- Each start creates a new session key; every API request must carry it (compared in constant time).
- Size limits: 2 MB for a JSON request, 300 MB for an upload, 20 files and 500 MB together for an input with several files. An uploaded file name is reduced to a safe base name.
- An .xlsx file is read with a guarded XML reader (`mehteran/common/documents.py`): no entity declarations, no part that unpacks to more than 100 MB.
- Every file access is resolved inside the data folder; a path that leaves it is refused. Word and HTML results are only downloaded, never shown inside the interface. A Markdown result is shown formatted from DOM elements and text nodes; its raw HTML stays text and its links open only `http`/`https` addresses in a new tab without the opener.
- Answers carry `X-Content-Type-Options: nosniff`, `Cache-Control: no-store` and a strict Content-Security-Policy (no inline scripts or styles, no frames). No other page may frame Mehteran.
- An AI step with connections only reads from them, and a run starts only after you allowed them for this workflow (see [Connections and skills in AI steps](step-connections.md)).
- A hook runs only after you saw its whole command and allowed it, and a change needs a new yes. It has your rights and no sandbox (see [Hooks](hooks.md)).
- Python code of a `code.python` step runs in a sandbox without the internet, other programs and your files (see [Python code steps](python-steps.md)).
- A `url` input reads only public addresses (see [Workflow file reference](workflow-file.md)): the guard checks every resolved address and every redirect, uses no proxy, and limits time and size.
- Saving results to a folder writes only into a folder that the user typed and confirmed, never into a system folder or Mehteran's folders, and never over an existing file. Deleting a run removes only its folder inside the data folder, and never while a process drives the run.
