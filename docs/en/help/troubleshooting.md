# Troubleshooting

## Report a problem

1. Click the version number at the bottom of the sidebar, then click **Report a problem**.
2. Under **What happened?**, describe what you did and what you saw. Review the report and edit anything you want to change or remove.
3. Click **Copy** to copy the report, or click **Open a GitHub issue** to open a draft on GitHub. If the report is too long for the draft link, Mehteran copies the full report so you can paste it into the issue. You submit the issue on GitHub.

The report lists the Mehteran version and installation method when known, operating system, processor architecture, Python version, and interface language. For each AI tool, it lists whether the tool is installed, its version, and whether you are signed in, without account names or email addresses. It includes the results of local Doctor checks and, if a run failed, the latest failed run's workflow ID, failed step, error message, and the last 40 lines of the step log.

Mehteran replaces your home folder path with `~` and removes email addresses, recognizable keys and tokens, and URL queries. The report is prepared on this computer and nothing is sent automatically.

## macOS says it cannot open the file

Open **System Settings** → **Privacy & Security**, scroll down, click **Open Anyway** for `Open Mehteran.command`, and confirm. On older macOS versions, right-click `Open Mehteran.command` and choose **Open**. If you see "you do not have appropriate access privileges", open Terminal, type `sh` (with a space), drag the file into the window and press Enter.

## Windows: Mehteran does not start

If Mehteran's window says that it cannot start from inside the zip file, unpack the zip file first (right-click, **Extract All…**). Start `Open Mehteran.bat` from the unpacked folder, not from inside the zip file.

## A tool is "not signed in"

On the Setup tab, click the sign-in button of the tool: **Sign in with …**, in the box at the top or on the tool's card. A window and a sign-in page in your browser open. Sign in there; the page updates by itself. Then you can close the window.

## A step waits for a usage limit

That is normal: the run continues when the limit resets. To go on now, click **Continue with another model** on the step.

## PDF export says it needs Typst

Install Typst on the Setup tab (Local tools), then export again. EPUB needs Pandoc in the same way.

## A scanned PDF gives no text

Install Tesseract OCR on the Setup tab, with the languages of the document.

## The page says the code changed

Click **Restart** on the message: Mehteran starts again with the new code and the page reloads. It waits while a run is going on. A Mehteran started before this button existed is restarted by hand once: close its terminal window and start it again.

## An AI tool fails after the tool was updated

Run `./mehter doctor` (Windows: `mehter doctor`). It names each option of Mehteran's command that the tool no longer knows, and says whether the usage report can still be read.
