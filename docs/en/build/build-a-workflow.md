# Build your own workflow

A workflow is a job written down as steps: read a document, ask a model, check the answer, save a file. You write the order once; Mehteran leads the steps each time you run it. You can describe a workflow in a sentence, draw it on a canvas, or start from one that is ready.

## Three ways to begin

| You have | Begin with |
|---|---|
| An idea | Describe it in the box **What would you like to do?** |
| A ready workflow that nearly fits | Change it: **Describe a change**, or the visual editor |
| A clear picture of the steps | **New workflow** and the canvas |

## Describe it in a sentence

1. On the **Workflows** tab, write what you want in the box **What would you like to do?**
2. Look at the ready workflows under your text. Up to three that fit show at once, without a model call. A click on one opens its run form.
3. When none fits, click **Build the workflow**. The automatic choice of your installed tools writes it; the box names the model.
4. While it works, **Transcript of the AI tool** shows live what the tool writes and does. **Stop** ends it.
5. The workflow is saved and opens with the card **Here is what I built**. It shows each step with the instruction that the model wrote.

On the card you can correct an instruction in place, or write one sentence and click **Change**. **Looks good** closes the card, and **Delete** removes the workflow. Nothing runs until you start it. A draft that does not pass the check opens in the editor with its problems.

## Describe a change

1. Open the workflow and its **Instructions** section. The box **Describe a change** is below the steps.
2. Write what should change, for example "add a step at the end that lists the three key points". Click **Prepare the change**.
3. Look at the changed workflow. New steps are marked **New**, changed steps **Changed**, and removed steps are named. Nothing is saved yet.
4. Save it, or click **Discard** to keep the workflow as it was.

- **Your own workflow:** **Save the change** saves it in place.
- **A ready template:** the button is **Save as my copy**. The result is your own workflow; the template never changes.
- **What you did not ask to change stays:** the model of each step, the wording and language of the instructions, and the layout of the canvas.
- **A result with problems** is not offered. The box shows its problems.

## Draw it on the canvas

Click **New workflow** and type a name. To open a workflow that is there, choose **⋯** → **Open in the visual editor** on its card. A ready template opens as your own copy, which is not saved yet.

The empty canvas offers three starters:

- **Read a document → AI → Save**
- **A text I type → AI → Save**
- **Describe it, I will build it:** write what the workflow should do and choose a model. It writes a first draft with one call, and one more when the draft has problems. The draft opens unsaved. Check the instruction of every step before you run it.

![The visual editor](../../assets/screens/en-editor.png)
*The editor with a condition: the selected step's instruction and model are on the right.*

### Work on the steps

- **Add a step:** click a step type in the list on the left. When the list is folded, click **+ Add step** first. The new step is connected from the selected step. If it needs a model, it gets the model of the run form. [All step types](step-types.md)
- **Edit a step:** select it. Its instruction and its model are in the side panel. **Advanced settings** has the retries, the time limit and the **Fallback model**.
- **Undo** takes back the last change.
- **The YAML tab** shows the same workflow as [a file](workflow-file.md). Changes on either side are checked in the same way.

### Problems and warnings

- **A problem** blocks running, for example an AI step without an instruction. You can keep such a workflow with **Save as draft**.
- **A warning** does not block. It points at a step whose result nobody uses, or at a workflow that saves no file.
- A click on either opens the field.

### Test one step

**Test this step** runs only the selected AI step, with your unsaved changes. The texts of the steps before it come from the last run, or from a sample text that you paste. It makes one model call and saves nothing. A step with connections or skills cannot be tested alone.

## Add what the workflow needs

### Connections and skills

An AI step can read from your connections, for example search the web with Exa, and work as your skills say. Choose them on the AI step in the editor, or ask for them in your own words.

When you click **Start the run**, Mehteran names what is not here yet. It asks once whether this workflow may read from its connections. The model changes nothing there. Allow only a workflow that you trust: a text that it works on could lead the model to send parts of it to one of these services. More: [Connections and skills in AI steps](../reference/step-connections.md).

### Exact numbers with Python

The step **Run Python code** adds up tables, joins CSV and Excel files and draws charts, without a model. Ask for it in your own words, or write the code yourself.

- **Missing packages**, such as `pandas`, are named when you click **Start the run**. Mehteran installs them after you agree.
- **The sandbox:** the code sees copies of the files that you give it. It cannot reach the internet, other programs or your files.

More: [Python code steps](../reference/python-steps.md). In a chat, models can use the same sandbox.

## Share and import

- **Share** is in the **⋯** menu of the workflow's page. It downloads the workflow as one file, `<id>.mehteran.yaml`, with your name as the author if you type one. The file holds no password or key.
- **Import** is beside the box **What would you like to do?** Choose a `.yaml` file, or give the web address of one. You can also drop the file on the page.

Before anything is added, you see a preview: the drawing, the inputs, the tools that it needs and whether they are ready here. It also shows every instruction that goes to a model, and the problems. **Add to my workflows** adds it.

## See also

- [Step types](step-types.md)
- [Run a workflow](../use/run-a-workflow.md)
- [Building a workflow in the app](../reference/building-workflows.md): every detail
