# Troubleshooting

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
