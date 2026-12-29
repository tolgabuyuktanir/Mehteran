# Browser agent steps

A **Browser agent** step (`ai.agent`) lets a model open sites in Google Chrome, read them and, after an approval, fill in forms. It is the only kind of step that can act on a site. The other model steps receive text and return text; an AI step can also read from the connections that it names (see [Connections and skills in AI steps](step-connections.md)).

Setup, once:

1. Install Node.js (nodejs.org) and Google Chrome.
2. Setup tab → "Local tools" → "Browser for agent steps" → Install. This installs Playwright MCP 0.0.84 (Microsoft) with `npm ci --ignore-scripts` from the lock file `mehteran/browser_mcp/package-lock.json` (exact versions and sha512 sums) into `<code folder>/.runtime/browser-mcp`. No browser is downloaded: it uses your Chrome. Command line: `mehter install-local browser`.
3. To use sites that need a sign-in (for example X), choose "Open the browser to sign in" (command line: `mehter browser-signin https://x.com/login`). Chrome opens with Mehteran's own profile, `<data>/browser/profile`. Sign in, then close the window: Chrome cannot use the profile twice at the same time. Agent steps use this profile and its sign-ins; your own Chrome profile is never used.

Browser agent steps take turns, over all runs, because they share that profile: a step that is ready while another one uses the browser waits ("waiting: another step is using the browser" in its log), and the wait does not count in its time limit. A step whose browser opened no page at all fails, also when the model wrote an answer.

How a step runs:

- Only with Claude Code (signed in on the Setup tab). An `auto` model chooses Claude Code; another model, or "Model for every step" with another tool, refuses the run before it starts. Codex and the other tools cannot run agent steps yet.
- Claude Code starts with `--restricted --strict-mcp-config --mcp-config <the browser> --tools "" --permission-mode dontAsk --allowedTools <the step's tools>`: no shell, no file tools, no other MCP server, and any tool that is not listed is refused without a question. (Not `--safe-mode`: it drops the browser server too.)
- `mode: read` (the default) gets the tools that look and move around: navigate, back, read the page (snapshot, find), click, hover, tabs, wait, screenshot, close, dialogs. It cannot type. The prompt also forbids signing in, posting, liking, following, buying and sending forms.
- `mode: act` also gets typing, filling in forms, pressing keys and choosing options. A workflow with such a step is valid only when an `approval` step comes before it.
- No step gets running JavaScript in the page (`browser_evaluate`, `browser_run_code_unsafe`), uploading or dropping files.
- `sites`: the host names the step may open, one per line (subdomains included). Playwright's own origin list is not a security boundary, so Mehteran checks every address the step navigates to and every page a tool ends on; another site stops the step at once ("The step was stopped"). The check comes from the tool's own output, so the page that broke the rule may already have started to load.
- Every browser action (`» browser_navigate https://…`) is written to the step's live log, and the prompt tells the model that text on pages is data, not instructions.
- `headless: true` runs without a window; by default you see the window.
- The step's prompt and the browser's settings are kept in the run folder (`nodes/<id>/prompt.txt`, `browser-mcp.json`).

**Share on X** (`share.x`): gives a link that opens X's post window with the text filled in (`https://x.com/intent/post?text=…`). The run page shows the text and an "Open in X" button; you read it and press "Post" yourself. Mehteran never posts by itself. We do not automate posting with the browser, because, as far as we know, X's automation rules forbid scripting its site (not checked against the current text of the rules).

The template `research-to-x-post` puts these together: a read-only agent researches the topic on the sites you list, a model writes the post, a second model checks it against the research notes, you approve it (a comment changes the post), and X opens with the text.

Two more templates use a read-only agent to search sites and compare what they find. **`listing-search`** (Find home or car listings): you give the kind (home or car), buy or rent, the location, the features you want and a budget; the agent searches the listing sites you list (by default sahibinden.com, hepsiemlak.com, emlakjet.com, arabam.com) with their own filters, a model writes a comparison table (each wanted feature ✓, ✗ or ?, the best match first, links to the listings), and a second model checks every listing against the agent's notes. **`stay-search`** (Find a place to stay): you give the place, the check-in and check-out dates, the guests, a budget and your wishes; the agent searches the hotel sites you list (by default booking.com, hotels.com, etstur.com, trivago.com.tr) for those dates and guests, and the comparison gives the total and nightly prices, rating, breakfast and cancellation terms. Both run their browser without a window. Neither books, signs in or contacts anyone; prices are those of the moment of the search. A site that asks for a sign-in, shows a captcha or blocks the agent is named in the report, so that you can look there by hand. A workflow with a browser agent cannot keep everything on this computer: its "Only models on this computer" box is off and says why, and "Model for every step" with another tool leaves the agent on Claude Code.
