# Install: details and other ways

The [quick start](quick-start.md) is enough for most people on Windows and Mac. This page has the other ways to install, the updates, and where things go.

## How Mehteran runs

- **Systems:** macOS, Windows and Linux.
- **Python:** Mehteran uses Python 3.11 or later. When the computer has none, it installs a private Python (with uv) for itself on the first start.
- **The page:** the interface opens in your browser at `http://127.0.0.1:8766/`. If the browser does not open by itself, open that address.
- **The window:** Mehteran runs while its terminal window stays open. To stop it, close that window or press Ctrl+C in it.

If macOS still does not start the file, see [Troubleshooting](../help/troubleshooting.md).

## Ways to start it

|  | macOS / Linux | Windows |
|---|---|---|
| Interface (double-click) | `Open Mehteran.command` (macOS) | `Open Mehteran.bat` |
| Interface (terminal) | `./mehter ui` | `mehter ui` |
| Command line | `./mehter <command>` | `mehter <command>` |
| With npm (Node.js 18+) | `npx mehteran [<command>]` | `npx mehteran [<command>]` |

All of them start the same program with the same data. The commands are on the page [Command line](../help/command-line.md).

## Other ways to install

- **From the GitHub page:** click **Code**, then **Download ZIP**. This is the same zip file as in the quick start.
- **Linux:** unpack the zip file (or use `git clone`, see the next line). Then run `./mehter ui` in a terminal in that folder.
- **With git:** run `git clone https://github.com/tolgabuyuktanir/Mehteran.git`. Such a copy stays up to date (see [Updates](#updates)).
- **With npm:** see the next section.

## With npm

If Node.js 18 or later is on the computer, run:

```sh
npx mehteran
```

The first run installs the source that comes with the npm release into `~/Mehteran` and opens the interface. Next time, run `npx mehteran` again: it starts that copy.

- **Commands** work in the same way: `npx mehteran templates` is `./mehter templates`.
- **File paths:** commands run in the Mehteran folder, so give file paths as full paths.
- **Another folder:** set `MEHTERAN_DIR`. The folder must be empty, new, or a copy of Mehteran.

## Updates

An update never touches your workflows, runs and chats. They are not in the code folder (see [Where your data is](../help/your-data.md)).

| How you installed | How you update |
|---|---|
| With git | By itself at each start, or with `mehter update` |
| With npm | By hand, into a new folder |
| From a zip file | By hand: download and unpack the new zip |

### A copy from git

Mehteran looks for an update on GitHub each time you start the interface. It applies only a fast-forward merge. Without internet or a GitHub sign-in, or when the code was changed on this computer, it skips the update with a message and starts as it is.

### A copy from npm

Choose a new folder for the new release:

```sh
MEHTERAN_DIR=~/Mehteran-new npx mehteran@latest
```

In Windows PowerShell:

```powershell
$env:MEHTERAN_DIR = "$HOME\Mehteran-new"; npx mehteran@latest
```

Set `MEHTERAN_DIR` to that folder each time you start. Without it, the old copy in `~/Mehteran` starts.

### After an update

- In a new folder, Setup may ask you to install tools again, for example Typst: these tools are kept in the code folder.
- When the code changes while the interface runs, the page shows a message. Click **Restart** on it (see [Troubleshooting](../help/troubleshooting.md#the-page-says-the-code-changed)).

## Where the tools go

You need no administrator rights. Mehteran installs a tool only when you ask for it in Setup, or agree when a workflow or a chat needs it.

| Tool | Folder |
|---|---|
| Codex CLI, Gemini CLI, their Node.js, the PDF reader and the local tools | The code folder: `.runtime/` |
| Claude Code and the private Python (uv) | Your user folder: `~/.local/bin` |
| Antigravity CLI | `~/.local/bin`; on Windows `%LOCALAPPDATA%\agy\bin` |
