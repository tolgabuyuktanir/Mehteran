# Start and update

| | macOS / Linux | Windows |
|---|---|---|
| Web interface (double-click) | `Open Mehteran.command` | `Open Mehteran.bat` |
| Web interface | `./mehter ui` | `mehter ui` |
| Command line | `./mehter <command>` | `mehter <command>` |
| With npm (Node.js 18+): installs into `~/Mehteran` (or `MEHTERAN_DIR`) on the first run | `npx mehteran [<command>]` | `npx mehteran [<command>]` |

The interface opens at `http://127.0.0.1:8766/`. When the code changes while the interface runs (an update), the page says so in a banner: close the terminal window of the server and start it again. Starting `mehter ui` a second time on a busy port says the same when the running one is out of date. It runs while the terminal window stays open. `Open Mehteran.bat` started from inside the zip file (Explorer copies only that file to a temporary folder, so `scripts\mehter.cmd` is missing) prints, in English and Turkish, that the zip file must be unpacked first ("Extract All..."), waits for a key and stops. The launcher (`scripts/mehter.sh`, `scripts/mehter.cmd`) uses Python 3.11 or later and installs a private Python (uv) when the computer has none. Before `ui` it runs `mehter update` (`python -m mehteran update`, see [Updates](#updates)).

## Updates

`mehter update` (`mehteran/update.py`) brings a git copy of the code folder up to date: `git fetch`, then a fast-forward merge of the branch's upstream. It never asks for a user name or password. Without network or a sign-in, or when the code was changed on this computer (no fast-forward possible), it skips the update with a message; Mehteran then starts as it is. The exit code is always 0. A copy without git (a zip file, the npm package) is not updated.

## The language of the interface

The language button (a flag and the language's name) is at the top right: 18 interface languages, see [Languages](languages.md). On the command line, use `--lang <code>` (`tr`, `en`, `de`, `ar`...) before the command.
