# Build your own workflow

Click **New workflow** and type a name. To change a template, click **⋯** → **Open in the visual editor** on its card: a built-in template opens as your own unsaved copy. Or describe the change in a sentence (see below).

## Start fast

The empty canvas offers three starters:

- **Read a document → AI → Save**
- **A text I type → AI → Save**
- **What would you like to do?**: the box at the top of the Workflows tab. Write what you want. Up to three ready workflows that fit show under your text at once, without a model call; click one to open its run form. When none fits, click **Build the workflow**. The automatic choice of your installed tools writes it. While it works, the box shows **Transcript of the AI tool**: what the tool writes and does, live. **Stop** ends it. A draft that passes the check is saved and opens with **Here is what I built**: the steps with the instruction the model wrote for each, which you can edit in place, "Change: …" in one sentence, "Looks good" and "Delete". A draft with problems opens in the editor.
- **Describe it, I will build it (editor)**: write what the workflow should do and choose a model. The model writes a first draft (one call, plus one repair call when the draft has problems). The draft opens in the editor unsaved. Check the instruction of every step before you run it.

![The visual editor](../../assets/screens/en-editor.png)
*The editor with a condition: the selected step's instruction and model are on the right.*

## Describe a change

On a workflow's **Instructions** tab, the box **Describe a change** is below the steps. Write in your own words what should change, for example "add a step at the end that lists the three key points", and click **Prepare the change**. A model (the automatic choice of your installed tools; the box names it) writes the workflow again from its current file and your sentence. You see its transcript while it works.

- The changed workflow shows first. New steps are marked **New**, changed steps **Changed**, and removed steps are named. Nothing is saved yet.
- On your own workflow, **Save the change** saves it in place. On a built-in template, the button is **Save as my copy**: the result becomes your own workflow, and the template never changes. **Discard** keeps the workflow as it was.
- A change keeps what you did not ask to change: every step keeps its model (also a second model that checks the first one), the existing instructions keep their language and wording, and the canvas keeps its layout.
- A result that does not pass the check is not offered; the box shows its problems.

## Edit on the canvas

- Click a step type in the palette to add it (a folded palette is one **+ Add step** button). It connects from the selected step and gets the run form's model input when it needs a model. **Undo** reverses it.
- Select a step to edit it in the side panel: its instruction, its model, and under **Advanced settings** its retries, timeout and **Fallback model**.
- **Problems** block running (for example an AI step without an instruction). **Warnings** do not: they point at a step whose result nobody uses, or a workflow with no export step. A click opens the field.
- **Test this step** runs only the selected AI step, with your unsaved changes. The texts of the steps before it come from the last run, or from a sample text you paste. It makes one model call and saves nothing.
- The **YAML** tab shows the same workflow as a file. Changes on either side are checked the same way.

## Connections and skills in a workflow

An AI step can read from your connections, for example search the web with Exa, and work as your skills say. Choose them in the editor, on the AI step, or ask for it in your own words. When you press **Start the run**, Mehteran names what is not here yet and asks once whether this workflow may read from its connections. The model changes nothing there. Allow only a workflow that you trust: a text that it works on could lead the model to send parts of it to one of these services.

## Exact numbers with Python

The step **Run Python code** adds up tables, joins CSV and Excel files and draws charts, without a model. Ask for it in your own words (**Describe it, I will build it**), or write the code yourself. When you press **Start the run**, Mehteran names the Python packages that are missing, such as `pandas`, and installs them after you agree. The code runs in a sandbox: it sees copies of the files that you give it, and cannot reach the internet, other programs or your files. [Reference](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/mehteran.md#python-code-steps).

In the **Chat** tab every model that can use tools runs Python too: attach a table and ask for a total or a chart. The chart stands under the reply, other files are there to download. When a Python package is missing, a card under the reply offers it; nothing is installed before you press **Install**.

## Share and import

**Share** downloads the workflow as one `<id>.mehteran.yaml` file, with your name as the author if you type one. **Import** (or a `.yaml` file dropped on the library) first shows a preview: the drawing, the inputs, the tools it needs and whether they are ready here, every instruction it sends to a model, and its problems. **Add to my workflows** imports it.
