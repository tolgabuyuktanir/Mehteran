# Troubleshooting

Find what you see in the headings below. If nothing fits, [report the problem](#report-a-problem).

## Mehteran does not start

### macOS says it cannot open the file

1. Open **System Settings** → **Privacy & Security** and scroll down.
2. Click **Open Anyway** for `Open Mehteran.command`, and confirm.

On older macOS versions, right-click `Open Mehteran.command` and choose **Open**.

If you see "you do not have appropriate access privileges", open Terminal and type `sh` with a space after it. Drag the file into the window and press Enter.

### Windows: Mehteran does not start

If Mehteran's window says that it cannot start from inside the zip file, unpack the zip file first: right-click it and choose **Extract All…**. Then start `Open Mehteran.bat` from the unpacked folder.

### The page says the code changed

The code of Mehteran was updated while it ran. Click **Restart** on the message: Mehteran starts again with the new code, and the page reloads.

- While a run, a draft or a chat reply is going on, the restart is refused, so that no work is lost. Click the button again when it has finished.
- If the page says that the server cannot restart itself, close its terminal window and start Mehteran again.

## AI tools

### A tool is "not signed in"

1. On the **Setup** tab, click the sign-in button of the tool: **Sign in with …**, in the box at the top or on the tool's card.
2. A window and a sign-in page in your browser open. Sign in there. The Setup page updates by itself.
3. Close the window.

### A step waits for a usage limit

That is normal: the run continues when the limit resets. To go on now, click **Continue with another model** on the step. See [Usage limits and switching models](../use/usage-limits.md).

### An AI tool fails after the tool was updated

Run `./mehter doctor` (Windows: `mehter doctor`). It names each option of Mehteran's command that the tool no longer knows. It also says whether the usage report can still be read. Then update Mehteran (see [Updates](../start/install.md#updates)).

### A team task of Antigravity CLI ends without an answer

This can happen in a chat without a folder, when Antigravity tries to run a command there. The other tasks go on, and the lead still answers. If you need that task, send the message again and ask for another model for it.

## Workflows and files

### PDF export says it needs Typst

Install Typst under **Setup** → **Local tools**, then export again. EPUB needs Pandoc in the same way.

### A scanned PDF gives no text

Install Tesseract OCR under **Setup** → **Local tools**, with the languages of the document.

## Chats

### A command in a chat has no network, or cannot read the folder

On macOS the sandbox stops it. In the sandbox, commands have no network and can write only in the folder, so `git push` and `npm install` do not work there. Commands of Antigravity CLI often cannot read your folder there either.

1. Read what the command does. Without the sandbox it can change files outside the folder and use the network.
2. If you trust it, click **Turn off for this chat** on the card under the reply. In a project that has the sandbox on, the button is **Turn off for the whole project**.
3. Click **Go on**.

If there is no card, turn off **Run commands in a sandbox** under the message field, or in the project settings. See [Chat](../use/chat.md#what-the-model-may-do-the-mode).

### A message waits and is not sent

Another chat is changing files in this folder, and your message cannot work in a copy. The reason is one of these:

- The other chat works in a folder inside this one or around it.
- The mode of your chat is **Manual**.
- The folder is very large.

The message goes when that chat ends. To send it now, stop the other chat.

Messages in a queue also wait while you look at another chat. Open their own chat to send them.

## Report a problem

1. Click the version number at the bottom of the side panel, then click **Report a problem**.
2. Under **What happened?**, describe what you did and what you saw.
3. Read the report. Edit anything that you want to change or remove.
4. Click **Copy** to copy the report, or **Open a GitHub issue** to open a draft on GitHub. You submit the issue there yourself.

If the report is too long for the draft link, Mehteran copies the full report so that you can paste it into the issue.

### What the report contains

- **The system:** the Mehteran version, how it was installed when that is known, the operating system, the processor architecture, the Python version and the interface language.
- **Each AI tool:** whether it is installed, its version, and whether you are signed in. Account names and e-mail addresses are not in it.
- **Checks:** the results of the local checks of `mehter doctor`.
- **The latest failed run, if there is one:** its workflow ID, the failed step, the error message and the last 40 lines of the step's log.

Mehteran prepares the report on this computer and sends nothing by itself. It replaces the path of your home folder with `~`. It removes e-mail addresses, the keys and tokens that it recognizes, and the part of a web address after `?`.
