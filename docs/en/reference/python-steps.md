# Python code steps

A **Run Python code** step (`code.python`) does the exact work that a model does badly: sums over a table, joining CSV and Excel files, a chart of numbers. No model is called. In a chat, a model can run Python in the same sandbox.

**In the architecture:** Orchestration, Result ([the parts](architecture.md#the-parts)). A step passes no adapter, because it calls no model. **Code:** `mehteran/pycode.py`, `mehteran/pycode_run.mjs`, `mehteran/chat_code.py`. **How to use it:** [Step types](../build/step-types.md).

## Install the sandbox

In Setup → **Local tools**, install **Run Python code** (about 50 MB), or run `mehter install-local python`. Everything goes into `<code folder>/.runtime/python`.

| Part | Comes from |
|---|---|
| Deno 2.9.10 | its GitHub release |
| Pyodide 314.0.8 (Python 3.14) | its GitHub release |
| Packages | cdn.jsdelivr.net and PyPI |

Every file is checked against a SHA-256 sum. Only finished packages are used: no installation script runs.

## Write a step

**Describe it, I will build it** writes such a step, with its code, when the task needs one. You can also write or change the code in the editor.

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

### What the code finds

| Name | What it holds |
|---|---|
| `text` | The text of the connected steps |
| `texts` | The same texts, by the id of the step |
| `inputs` | The fields of the run form. A file field is the name of the file, or a list of names |
| `files` | The names of all files |

Copies of the files are in the current folder: those of the run form and those of the connected steps.

Nothing is written into the code itself. `{{...}}` is not a reference there, so the text of a document can never become code.

### What comes out

| Output | What it holds |
|---|---|
| `text` | What the code prints, and the value of its last line, as in a notebook |
| `image` | The first PNG or JPEG |
| `file` | The other file that the code saves in the current folder. Several come as one `.zip` |

Connect the step to **Export document**, and its text and its chart are in the document.

## Packages

- Write one package per line, also with a version (`openpyxl>=3.1`).
- **Start the run** names the packages that are missing and installs them after you agree. A run never downloads anything itself, so a scheduled run fails when they are missing.
- The step keeps the versions of the first installation.
- About 350 packages are built for the sandbox, for example NumPy, pandas, SciPy, scikit-learn, Matplotlib, Polars, DuckDB and OpenCV.
- Other packages work when they are pure Python. PyTorch and TensorFlow do not work.

## The sandbox

The code may come from somebody else's template or from a model. So it gets nothing of this computer.

1. Mehteran copies the files that the code may see into a temporary folder.
2. It starts a [Deno](https://deno.com) process for this one call. In it, Python runs as WebAssembly ([Pyodide](https://pyodide.org)).
3. The process loads the packages and the copies. Then it gives back its right to read files.
4. The code starts.
5. What the code prints and saves comes back as data. The temporary folder is deleted.

The process has no right to the internet, to other programs, to the environment variables or to writing files. Before the code starts it may read only the sandbox and the copies.

## Limits of a step

| What | Limit |
|---|---|
| Time | 300 seconds, or the `timeout` of the step |
| Memory | about 4 GB |
| Files that go in | 200 MB together |
| Files that come out | 20 files, 60 MB together |
| Printed text | 2,000,000 characters |
| Packages | 30 in the list |

A step stops when it passes one of them. It is slower than Python on the computer itself: a step takes about 1 second to start, and 3 to 6 seconds with pandas or Matplotlib.

## When the code fails

An error of the code fails the step. You see the message of Python and the line. Correct the code and press **Resume**: the finished steps are kept.

## In the chat

When the sandbox is installed, a model of the chat can run Python there with the tool `run_python`. Claude Code, Codex (with Codex ACP), Antigravity CLI and the local models that can call tools can use it. Ask for a total, a chart or a changed table. You do not have to name Python.

### What the code gets

- Copies of the files that you attached in this chat.
- Copies of the files that earlier code of the chat made.
- When the chat works in a folder: copies of the files of that folder that the model names. The code changes nothing in the folder.

### What you see

- Pictures stand under the reply. Other files, such as Excel and CSV, are there to download.
- A chart that the code only shows is saved as `chart.png`.
- **Try again** replaces the files of the reply.

### When something is missing

A model downloads nothing. When its code needs packages that are not there, a card under the reply names them. You install them and press **Try again**.

When the sandbox itself is missing and **Suggest workflows and tools** is on, the reply offers it together with matplotlib, numpy, openpyxl and pandas.

### Limits in the chat

- One call runs at most 50 seconds.
- One reply shows at most 20 files and 100 MB.
- No call remembers the variables of the call before. It finds the files.
- A model that works on a task of another model does not get the tool.
- A local model gets the tool only when the message has a table or words such as "calculate" or "chart", or when it has other tools anyway. Tools take room in its context.
- Small local models use the tool less well. qwen2.5 sometimes writes the code into its answer and does not run it.

## What leaves the computer

The sandbox has no network. In a step, nothing leaves the computer while the code runs. In a chat, the model that you chose gets what the code prints, or its error. The code itself sends nothing. The text of a file that you attach goes to the model with your message anyway. With **Only models on this computer** that model is a local one.

## See also

- [The workflow file](workflow-file.md)
- [Local models and local tools](local-tools.md)
- [Security design](security.md)
