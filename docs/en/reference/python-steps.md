# Python code steps

A **Run Python code** step (`code.python`) does the exact work that a model does badly: sums over a table, joining CSV and Excel files, a chart of numbers. No model is called. "Describe it" writes such a step, with its code, when the task needs one; you can also write or change the code in the editor.

```yaml
- id: sums
  type: code.python
  label: Add up the sales
  config:
    packages: |
      pandas
      matplotlib
    code: |
      import pandas as pd
      table = pd.read_csv(inputs["data"])
      total = table.groupby("city")["sales"].sum()
      print(total.to_string())
      total.plot.bar().figure.savefig("chart.png")
```

- **What the code finds.** `text`: the text of the connected steps. `texts`: the same by the id of the step. `inputs`: the fields of the run form; a file field is the name of the file, or a list of names. `files`: the names of all files. Copies of the files are in the current folder: those of the run form and those of the connected steps. Nothing is written into the code itself: `{{...}}` is not a reference there, so the text of a document can never become code.
- **What comes out.** `text`: what the code prints; also the value of its last line, as in a notebook. `file`: the file that it saves in the current folder; several files come as one `.zip`. `image`: the first PNG or JPEG. Connect the step to "Export document", and its text and its chart are in the document.
- **An error** of the code fails the step, with Python's message and the line. Correct the code and resume the run.
- **Packages.** Write one per line, also with a version (`openpyxl>=3.1`), at most 30. "Start" names those that are missing and installs them after you agree; a run never downloads anything itself, so a scheduled run fails when they are missing. The step keeps the versions of the first installation. About 350 packages are built for the sandbox (NumPy, pandas, SciPy, scikit-learn, Matplotlib, Polars, DuckDB, OpenCV). Other packages work when they are pure Python; PyTorch and TensorFlow do not.
- **The sandbox.** The code may come from somebody else's template or from a model, so it gets nothing of this computer. Python runs as WebAssembly ([Pyodide](https://pyodide.org), Python 3.14) inside a [Deno](https://deno.com) process of its own. That process has no right to the internet, to other programs, to the environment variables or to writing files. It may read only the sandbox and the copies of the files, and gives this right back before the code starts. A step stops after its timeout (300 seconds), when it needs more than about 4 GB of memory, or when it prints or saves too much (60 MB of files, 20 files). The files that go in may have 200 MB together.
- **Installing.** Setup → "Local tools" → "Run Python code" (50 MB), or `mehter install-local python`. Deno 2.9.10 and Pyodide 314.0.8 come from their GitHub releases, packages from cdn.jsdelivr.net and PyPI; every file is checked against a SHA-256 sum. Only finished packages are used: no installation script runs. Everything is in `<code folder>/.runtime/python`.
- It is slower than Python on the computer itself: a step takes about 1 second to start, 3 to 6 seconds with pandas or Matplotlib.

## In the chat

When the sandbox is installed, a model of the chat can run Python there too: Claude Code, Codex (with Codex ACP), Antigravity CLI and the local models that can call tools. Ask for a total, a chart or a changed table; you do not have to name Python.

- **What the code gets.** Copies of the files that you attached in this chat, and of the files that earlier code of the chat made. When the chat works in a folder, the model can name files of that folder; the code gets copies of these. The code changes nothing in the folder.
- **What you see.** Pictures stand under the reply; other files (Excel, CSV) are there to download. A chart that the code only shows is saved as `chart.png`. A reply shows at most 20 files and 100 MB. "Try again" replaces them.
- **What is missing.** A model downloads nothing. When its code needs packages that are not there, a card under the reply names them; you install them and press "Try again". When the sandbox itself is missing and the suggestions are on, the reply offers it together with matplotlib, numpy, openpyxl and pandas.
- **Limits.** One call runs at most 50 seconds. No call remembers the variables of the call before; it finds the files. A model that works on a task of another model does not get the tool. A local model gets the tool only when the message has a table or words such as "calculate" or "chart", or when it has other tools anyway, because tools take room in its context. Small local models use it less well: qwen2.5 sometimes writes the code into its answer and does not run it.
- The sandbox has no network, so what the code reads leaves this computer only as what it prints, to the model that you chose. This holds for "Only models on this computer" too: there the model is a local one.

Code: `mehteran/pycode.py`, `mehteran/pycode_run.mjs`, `mehteran/chat_code.py`.
