# Install: details and other ways

## How Mehteran runs

Mehteran runs on macOS, Windows and Linux. It uses Python 3.11 or later; when the computer has none, it installs a private Python (uv) for itself on the first start. The interface opens in your browser at `http://127.0.0.1:8766/`; if the browser does not open by itself, open that address. It runs while its terminal window stays open. To stop it, close that window or press Ctrl+C in it. If macOS still does not start the file, see [Troubleshooting](../help/troubleshooting.md).

|  | macOS / Linux | Windows |
|---|---|---|
| Interface (double-click) | `Open Mehteran.command` | `Open Mehteran.bat` |
| Interface (terminal) | `./mehter ui` | `mehter ui` |
| Command line | `./mehter <command>` | `mehter <command>` |
| With npm (Node.js 18+) | `npx mehteran [<command>]` | `npx mehteran [<command>]` |

## Other ways to install

- **From the GitHub page:** click **Code**, then **Download ZIP**. This is the same zip file as in the quick start.
- **Linux:** unpack the zip file (or use `git clone https://github.com/tolgabuyuktanir/Mehteran.git`), then run `./mehter ui` in a terminal in that folder.
- **With git:** a copy made with `git clone` stays up to date (see [Updates](#updates)).

## With npm

If Node.js 18 or later is on the computer (Claude Code, Codex and Gemini CLI are installed with it), run `npx mehteran`. The first run installs the source bundled with the npm release into `~/Mehteran` and opens the interface. Next time, run `npx mehteran` again. Every command works the same way: `npx mehteran templates` is `./mehter templates`. Commands run in the Mehteran folder, so give file paths as full paths. To use another folder, set `MEHTERAN_DIR`.

## Updates

If you got Mehteran with `git clone`, `mehter update` brings it up to date. The launcher runs it before the interface starts. It fetches from GitHub and applies only a fast-forward merge. Without internet or a GitHub sign-in, or when the code was changed on this computer, it skips the update with a message, and Mehteran starts as it is.

A copy installed with `npx mehteran` is not updated by itself. To install a new npm release, choose a new folder:

```sh
MEHTERAN_DIR=~/Mehteran-new npx mehteran@latest
```

In Windows PowerShell: `$env:MEHTERAN_DIR = "$HOME\Mehteran-new"; npx mehteran@latest`. Set `MEHTERAN_DIR` to that folder each time you start: without it, the old copy in `~/Mehteran` starts. Local tools such as Typst are kept in the code folder, so Setup may ask you to install them again.

If you downloaded a zip file, download the new zip. Your workflows and runs are not in the code folder, so they stay where they are (see [Where your data is](../help/your-data.md)). When the code changes while the interface runs, the page shows a banner: click **Restart** on it (see [Troubleshooting](../help/troubleshooting.md#the-page-says-the-code-changed)).

## Where the tools go

The tools that Mehteran installs go into the code folder (`.runtime/`) or into your user folder (Claude Code, Antigravity CLI and the private Python: `~/.local/bin`; on Windows under `%LOCALAPPDATA%`). No administrator rights are needed.
