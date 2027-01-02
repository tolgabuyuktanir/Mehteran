# Start and update

Mehteran is one program with a small web server on your own computer. This page describes the ways to start it, what the launcher does before the page opens, and how an update arrives.

**In the architecture:** The start of the server and of the command line, before any **Request** ([the parts](architecture.md#the-parts)). **Code:** `scripts/mehter.sh`, `scripts/mehter.cmd`, `npm/bin/mehteran.js`, `mehteran/web.py`, `mehteran/update.py`. **How to use it:** [Install](../start/install.md).

## Ways to start

| | macOS and Linux | Windows |
|---|---|---|
| Web interface, by double-click | `Open Mehteran.command` | `Open Mehteran.bat` |
| Web interface, in a terminal | `./mehter ui` | `mehter ui` |
| Command line | `./mehter <command>` | `mehter <command>` |
| With npm (Node.js 18 or later) | `npx mehteran [<command>]` | `npx mehteran [<command>]` |

The interface opens at `http://127.0.0.1:8766/`. Only programs on this computer can reach that address. `--port <number>` takes another port, and `--no-browser` starts the server without opening a browser. Mehteran works while its terminal window stays open. To run it without a window, see [Schedules and the background](schedules.md).

## What happens at the start

1. The launcher looks for Python 3.11 or later. It does not use `/usr/bin/python3` of macOS. When it finds none, it installs `uv`, without administrator rights, and a private Python 3.12.
2. Before `ui` it runs `mehter update` ([Updates](#updates)).
3. The server takes the port and opens the page in your browser.
4. The queued runs of a batch go on. Runs that were interrupted go on only with `resume_interrupted = true` in `<data>/configurations/engine.toml` ([How a run works](how-a-run-works.md)).

### When the port is busy

If Mehteran already runs on the port, a second `mehter ui` says so and opens the browser at the running one. If the running one still has older code, the message asks you to restart it, and no browser opens. A server that the computer started in the background waits and tries again every 30 seconds.

### With npm

The first start copies Mehteran to `~/Mehteran`, or to the folder in `MEHTERAN_DIR`. The copy needs the program `tar`. A folder that is not empty and holds no Mehteran is refused. Without a command, `npx mehteran` starts the interface.

### From inside a zip file

Windows Explorer can start `Open Mehteran.bat` from inside the zip file. It then copies only this one file, and `scripts\mehter.cmd` is missing. The window says in English and Turkish that the zip file must be unpacked first ("Extract All..."), waits for a key and ends.

## Updates

`mehter update` brings a git copy of the code folder up to date. It runs `git fetch` and then moves the branch forward to its upstream (fast-forward only).

- It never asks for a user name or a password.
- It changes nothing and says why when there is no network or no sign-in, or when the code was changed on this computer. Mehteran then starts as it is.
- The exit code is always 0.
- A copy without git (a zip file or the npm package) is not updated. [Install](../start/install.md) says how to get a new version.

When the code changes while the interface runs, a message appears above the page. **Restart** starts the server with the new code. It is refused while a run, a chat reply or a draft works. By hand, close the terminal window of the server and start Mehteran again.

## The language

The button at the top right of the page changes the language of the interface. In a terminal, `--lang <code>` before the command sets the language of the messages, for example `./mehter --lang de runs`.

Without `--lang`, Mehteran takes the first of these: `MEHTERAN_LANG`, the language of the computer, English. All 18 languages are in [Languages and translations](languages.md).

## See also

- [Command line reference](command-line.md)
- [Web interface](web-interface.md)
- [The data folder](data.md)
