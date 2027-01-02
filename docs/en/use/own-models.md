# Your own models (ComfyUI)

A model that runs in [ComfyUI](https://www.comfy.org/) on this computer can make pictures and videos for Mehteran. You add it once on the page and try it once. You write no code.

| Where | What it does there |
|---|---|
| **Create an image** step of a workflow | It is the source of the picture. |
| **Generate a video** step of a workflow | It is the video model. |
| Chat | It makes pictures, when it is free, runs only on this computer, and was tried. |

The chat takes **Pictures on this computer** first, when that tool is installed and your computer has the memory for it. Otherwise it takes your model.

## What Mehteran may use it for

Mehteran asks ComfyUI about each node of your workflow. It can vouch only for ComfyUI's own nodes. The answer decides where the model works:

| The workflow has | Mehteran shows | Where the model works |
|---|---|---|
| only ComfyUI's own nodes | Works on this computer, free | workflow steps, the chat, runs that accept only models on this computer |
| a node that calls a paid service (an API node) | Uses a paid cloud service | only a workflow step that names it, after you tried the model |
| any other node (a custom node) | Not known where it runs | only a workflow step that names it, after you tried the model |

Mehteran cannot tell what a custom node does. Such a node can send your description to another computer, or cost money. So the model stays "not known", and no setting changes that.

A model that uses a paid service or has nodes that are not known must be tried in Setup before a step can use it. The trial is where you agree to the cost or to the unknown nodes.

## Add a model

1. Start ComfyUI on this computer.
2. In ComfyUI, open the workflow that makes your picture or video. Run it once, so that you know it works.
3. In ComfyUI's menu, choose **Workflow → Export (API)**. ComfyUI saves a `.json` file. The file of the normal **Save** does not work.
4. In Mehteran, open **Setup → Image and video services → Your own models (ComfyUI)**, and choose **Add a model**.
5. Give a name, the address of ComfyUI (usually `http://127.0.0.1:8188`), and the exported file. Choose **Next**.
6. Check what Mehteran found:
   - **Your description goes into**: the text of the workflow that Mehteran replaces with your description. If it is the wrong one, choose another text from the list. When Mehteran does not find this text, nothing is chosen and you must choose it. Do not choose the text that says what the result must not show (the negative prompt).
   - **Size**: Mehteran changes the shape (square, wide, tall) and keeps about the number of pixels of the file, because each model has its own size.
   - **Start picture**: a connected image step gives the picture only when a video workflow loads exactly one picture. An image workflow that loads a picture, and a video workflow that loads several, always use the pictures that are named in the file.
   - **The nodes**: free on this computer, a paid cloud service, or not known.
7. Choose **Add a model**.

Mehteran accepts only an address on this computer. The file can be at most 1024 KB.

## Try the model

A new model is "not tried yet". Choose **Try it** in its row. The trial makes one small result in ComfyUI. It can take some minutes, and you can stop it.

- For a model that is free and runs on this computer, the trial starts at once.
- For a model that uses a paid cloud service or has nodes that are not known, Mehteran first says so and asks you. The trial starts only after you agree.

After a successful trial, the row shows where the model runs and the date of the trial. Scheduled and batch runs use only a model that was tried.

### When you have to try it again

- You changed its name or its address.
- One of its two files changed.
- A node changed in ComfyUI since the trial, for example, it now calls a paid service. Mehteran asks ComfyUI before each job and refuses the step before any work.

## Change or remove a model

Each row shows the state of one model. A model with a problem shows the problem in its row; the other models keep working.

- **In use**: switch a model off without removing it.
- **Edit**: change the name or the address.
- **Remove**: Mehteran asks first. A workflow that names the model then does not start. Nothing is deleted in ComfyUI.

To change the workflow of a model, export it again and add it as a new model.

## What stays in ComfyUI

Mehteran copies the result into the run or the chat. These things stay with ComfyUI, and Mehteran does not delete them:

- the result in ComfyUI's output folder, also the result of a trial;
- the job, with your description, in ComfyUI's history;
- a start picture in ComfyUI's temporary folder.

## Use the model in a workflow

- **Image step**: choose the model under **Source**.
- **Generate a video** (`video.generate`): choose the model, write the description, and choose the shape. When the model's workflow loads exactly one picture, connect exactly one image step: its picture is the start picture. The run page plays the video (MP4 or WebM).

When a workflow names a model that is not on this computer, Mehteran says which step needs it before the run starts. A workflow that you import from somebody else never brings a model with it: add your own model and choose it in the step.

## See also

- [Workflow file reference](../reference/workflow-file.md): the files behind a model
- [Your own agents (ACP)](own-agents.md)
- [Local models and tools](local-models.md)
