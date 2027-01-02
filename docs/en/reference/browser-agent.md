# Browser agent steps

A **Browser agent** step (`ai.agent`) lets a model open sites in Google Chrome and read them. After an approval it can also fill in forms. It is the only kind of step that can act on a site.

**In the architecture:** Orchestration, Policy, Adapter, Worker ([the parts](architecture.md#the-parts)). **Code:** `mehteran/browser.py`, `mehteran/nodes.py`, `mehteran/browser_mcp/`. **How to use it:** [Step types](../build/step-types.md).

The other model steps receive text and return text. An AI step can also read from the connections that it names ([Connections and skills in AI steps](step-connections.md)).

## Set it up once

1. Install Node.js (nodejs.org) and Google Chrome.
2. In Setup → **Local tools**, press **Install** at **Browser for agent steps**. Command line: `mehter install-local browser`.
3. For sites that need a sign-in, for example X, press **Open the browser to sign in**. Command line: `mehter browser-signin https://x.com/login`. Sign in, then close the window.

The installation brings Playwright MCP 0.0.84 (Microsoft), about 18 MB. It runs `npm ci --ignore-scripts` with the exact versions and sha512 sums of `mehteran/browser_mcp/package-lock.json`. No browser is downloaded: the steps use your Chrome.

## How a step runs

1. The run checks the model before it starts. Only Claude Code can run this step.
2. The step waits for the browser when another step has it. Its log says "waiting: another step is using the browser".
3. Mehteran writes the prompt and the settings of the browser to the folder of the step.
4. A worker starts Claude Code with the browser as its only tool server.
5. Mehteran checks each address that the agent goes to, and writes each action to the live log.
6. The answer of the model is the output `text`.

All browser agent steps share one Chrome profile, and Chrome cannot use a profile twice at the same time. So they take turns, over all runs. The wait does not count in the time limit of the step.

## Which model

- `auto` chooses Claude Code. You have to be signed in to it in Setup.
- A step that names another model refuses the run before it starts. Codex and the other tools cannot run these steps yet.
- **Model for every step** with another tool leaves the agent on its own model.
- **Only models on this computer** cannot be on: the box is off for such a workflow and says why.
- A schedule uses Claude Code with a subscription only when you allowed that ([Schedules](schedules.md#which-models-a-schedule-may-use)).

## What the agent may do

The setting `mode` decides which tools of the browser the step gets:

| `mode` | The agent can | The agent cannot |
|---|---|---|
| `read` (default) | open an address, go back, read the page, click, hover, use tabs, wait, take a screenshot, answer a dialog, close | type or choose an option |
| `act` | all of that, and type, fill in forms, press keys, choose options | – |

- With `read`, the prompt also forbids signing in, posting, liking, following, buying and sending forms.
- A workflow with an `act` step is valid only when an `approval` step comes before it.
- No step can run JavaScript in the page (`browser_evaluate`, `browser_run_code_unsafe`) or upload or drop files.
- The prompt tells the model that text on pages is data, not instructions.

Claude Code gets no shell, no file tools and no other MCP server. It refuses every tool that is not on the list, without a question:

```
--restricted --strict-mcp-config --mcp-config <the browser> --tools ""
--permission-mode dontAsk --allowedTools <the tools of the step>
```

`--safe-mode` is not used here, because it drops the browser server too.

## The sites

`sites` holds the host names that the step may open, one per line. Subdomains are included.

Mehteran checks every address that the agent opens and every page on which a tool ends. Another site stops the step at once: "The step was stopped". The origin list of Playwright itself is not a security boundary, so Mehteran does not rely on it.

The check reads the output of the tool. So the page that broke the rule may already have started to load.

## Settings

| Setting | Meaning |
|---|---|
| `provider` | The model. Claude Code only |
| `prompt` | The task |
| `sites` | The sites that the step may open |
| `mode` | `read` or `act` |
| `headless` | `true`: no window. By default you see the window |

## What is stored, and what leaves the computer

- The profile is `<data>/browser/profile`. It keeps the sign-ins of the agent. Your own Chrome profile is never used.
- The run folder keeps the prompt and the settings of the browser: `nodes/<step>/prompt.txt` and `browser-mcp.json`.
- The program is in `<code folder>/.runtime/browser-mcp`.
- The sites see the visits of this browser. What the model reads on them goes to the provider of Claude Code.

## Limits and failures

- The step has 1,800 seconds and is not tried again by itself.
- One action may take 20 seconds, loading a page 90 seconds.
- The addresses of some ad and tracking services are blocked, so that pages load sooner.
- A step whose browser could open no page fails, also when the model wrote an answer.
- When the window from **Open the browser to sign in** is still open, the step fails and says so. Close the window and try the step again.

## Share on X

**Share on X** (`share.x`) gives a link that opens the post window of X with the text filled in: `https://x.com/intent/post?text=…`. The run page shows the text and the button **Open in X**. You read the text and press "Post" yourself. The text can have at most 4,000 characters.

Mehteran never posts by itself. Posting is not automated with the browser because, as far as we know, the automation rules of X forbid scripting its site. This was not checked against the current text of the rules.

## Templates that use an agent

| Template | You give | What comes out |
|---|---|---|
| `research-to-x-post` (Research and prepare an X post) | topic, sites | A post, checked against the research notes. You approve it, and a comment changes it. Then X opens with the text |
| `listing-search` (Find home or car listings) | home or car, buy or rent, place, features, budget, sites | A table: each wanted feature ✓, ✗ or ?, the best match first, links to the listings |
| `stay-search` (Find a place to stay (hotel)) | place, dates, guests, budget, wishes, sites | A comparison: total and nightly price, rating, breakfast, cancellation terms |

In all three the agent only reads, and a second model checks the result against the notes of the agent. For the two searches these points hold too:

- They run without a window. The agent uses the filters of the sites.
- They book nothing, sign in nowhere and contact nobody.
- Prices are those of the moment of the search.
- The report names each site that asked for a sign-in, showed a captcha or blocked the agent, so that you can look there yourself.
- The sites are yours to change. `listing-search` begins with sahibinden.com, hepsiemlak.com, emlakjet.com and arabam.com. `stay-search` begins with booking.com, hotels.com, etstur.com and trivago.com.tr.

## See also

- [Requests and policy](requests-and-policy.md)
- [How a run works](how-a-run-works.md)
- [Workflow file reference](workflow-file.md)
- [Templates](templates.md)
