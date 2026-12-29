"use strict";

// --- setup: its parts ------------------------------------------------------------------------------------
// #setup is the overview: the search (addons.js: drawSetupFind) and every part with its state, so that what is missing is in
// sight without opening it. #setup/<part> shows that part alone, with a link back.
const SETUP_PARTS = {accounts: "setup_accounts", models: "models_title", workflows: "setup_workflows", add: "addon_add", connections: "connections_title",
  skills: "skills_title", plugins: "plugins_title", hooks: "hooks_title", tools: "local_title", background: "setup_background", keys: "video_settings_title"};
// "add" is not here: the search opens it.
const SETUP_GROUPS = [["setup_group_models", ["accounts", "models", "workflows"]], ["setup_group_abilities", ["connections", "skills", "plugins", "hooks"]],
  ["setup_group_computer", ["tools", "background", "keys"]]];
const setupStates = {};  // part -> {text, warn}

function showSetupPart(part) {
  const known = Object.hasOwn(SETUP_PARTS, part || ""), before = state.setupPart;
  state.setupPart = known ? part : "";
  $("#setup-home").hidden = known;
  $("#setup-title").hidden = known;  // a part has its own title
  $("#setup-parts").hidden = !known;
  document.querySelectorAll("#setup .setup-part").forEach((el) => (el.hidden = el.dataset.part !== state.setupPart));
  const nav = $("#setup-nav"), back = $("#setup-back");
  const focused = state.setupNavUsed || nav.contains(document.activeElement) || $("#side-setup").contains(document.activeElement) || document.activeElement === back;
  state.setupNavUsed = false;
  back.hidden = !known;
  back.onclick = (e) => setupOpen(e, "setup");
  const link = (id) => h("a", {href: "#setup/" + id, "data-part": id, onclick: (e) => setupOpen(e, "setup/" + id)},
    kindTile(id), h("b", {}, S(SETUP_PARTS[id])), h("span", {class: "setup-state"}));
  fill(nav, SETUP_GROUPS.map(([group, ids]) => h("section", {class: "setup-group"}, h("h3", {}, S(group)), h("div", {}, ids.map(link)))));
  drawSetupFind();
  drawSetupList();
  placeOnboarding();
  if (focused) {  // the link that was used is out of sight now: the title of the part, or the way back into it
    const target = known ? $(`#setup .setup-part[data-part="${part}"] > h2`) : [$(`[data-part="${before}"]`, nav), $(`#side-setup [data-side-part="${before}"]`)].find((el) => el && el.offsetParent) || $("#setup-find input");
    if (known) target.tabIndex = -1;
    target.focus({preventScroll: true});
  }
  Object.keys(setupStates).forEach(drawSetupStatus);
}

function setupOpen(e, hash) {
  if (e.metaKey || e.ctrlKey || e.shiftKey) return;  // a new tab or window
  e.preventDefault();  // the browser would scroll to the section with the id "setup", under the header
  state.setupNavUsed = true;  // showSetupPart moves the focus
  go(hash);
}

// The first steps stand on the overview until all is ready; then their "done" line belongs to the accounts.
function placeOnboarding() {
  const box = $("#onboarding"), start = $("#setup-start"), first = !state.setupPart && !state.ready;
  if (first && box.parentElement !== start) start.append(box);
  else if (!first && box.parentElement === start) $("#tools").before(box);
}

// The state of one part, under its name on the overview. The link stays in place (the keyboard focus is not lost).
// short: the same in the narrow side panel, a number ("3/12") or nothing.
function setupStatus(part, text, warn, short = "") {
  setupStates[part] = {text, warn: Boolean(warn), short: String(short ?? "")};
  drawSetupStatus(part);
  sideSetupState(part);  // live.js
}

function drawSetupStatus(part) {
  const el = $(`#setup-nav [data-part="${part}"] .setup-state`);
  if (!el) return;
  el.textContent = setupStates[part].text;
  el.classList.toggle("warn-text", setupStates[part].warn);
}

// "codex-cli 0.167.0", "2.1.316 (Claude Code)": only the number.
const versionOf = (text) => (/\d+(\.\d+)+/.exec(text || "") || [text || ""])[0];

// --- setup: installing the tools and signing in ------------------------------------------------------
async function loadTools() {
  clearTimeout(state.toolPoll);
  if (!$("#tools").children.length) fill($("#tools"), skeleton("tools"));  // live.js
  let data;
  try {
    data = await api("GET", "/api/tools");
    if (data.primary === "ollama") data.local = await localState();
  } catch (e) {
    if (state.toolsBusy && state.tab === "setup") state.toolPoll = setTimeout(loadTools, 5000);
    else toast(e.message, true);
    return;
  }
  if (state.tab !== "setup") return;
  const ready = toolsReady(data);
  fill($("#onboarding"), ...onboarding(data, ready));
  $("#tools").hidden = Boolean($("#onboarding .primary-choices"));  // the question first, then the tools
  setReady(ready);
  setupStatus("accounts", ready ? S("setup_ready", {count: data.tools.filter((tool) => tool.provider && tool.installed && tool.signed_in).length
    + (data.primary === "ollama" ? 1 : 0)}) : S("setup_unfinished"), !ready, ready ? data.tools.filter((tool) => tool.provider && tool.installed && tool.signed_in).length + (data.primary === "ollama" ? 1 : 0) : "");
  // The general intro only for a copy set up before the account question; the steps or the done line say the rest.
  $("#setup-intro").hidden = ready || Boolean(data.primary) || !data.tools.some((tool) => tool.provider && tool.signed_in);
  // The AI tools two by two; the PDF reader (no account, no limits) with the other tools of this computer below.
  fill($("#tools"), ...data.tools.filter((tool) => tool.provider).map((tool) => toolCard(tool, data.terminal)));
  state.pdfTool = data.tools.find((tool) => !tool.provider);
  drawPdfTool();
  fillUsageSlots();  // live.js: the usage of each AI tool
  $("#config-note").replaceChildren(S("config_note_workflows", {path: (INFO && INFO.config_source) || "config.toml"}));
  const local = data.local || {};
  state.toolsBusy = data.tools.some((tool) => tool.job && tool.job.running) || Boolean(data.all_job && data.all_job.running)
    || Boolean(local.job && local.job.running) || Boolean(local.pulling);
  const watchingSignIn = state.signInUntil > Date.now() && data.tools.some((tool) => tool.installed && !tool.signed_in);
  if (state.toolsBusy) state.toolPoll = setTimeout(loadTools, 2500);
  else if (watchingSignIn) state.toolPoll = setTimeout(loadTools, 4000);
}

// "No subscription": Ollama, and a model downloaded for it. suggested: the largest recommended chat model that the
// memory holds comfortably, in the interface language when there is one.
async function localState() {
  const tools = await api("GET", "/api/local-tools");
  const tool = tools.tools.find((x) => x.id === "ollama");
  const models = tool.installed || tool.running ? await api("GET", "/api/ollama/models").catch(() => null) : null;
  const chat = (models && models.installed || []).filter((m) => !/embed|bge/i.test(m.name));
  const memory = (models && models.memory) || tool.memory || 0;
  const fits = ((models && models.recommended) || []).filter((m) => m.kind !== "embedding" && (!memory || m.ram <= memory * 0.6));
  const suggested = fits.filter((m) => m.languages.includes(LANG)).pop() || fits.pop();
  const pull = tools.pull || {};
  return {installed: tool.installed, job: tool.job, models: chat.length, suggested: suggested && suggested.name, size: suggested && suggested.size,
    pull, pulling: Boolean(pull.name && !pull.done)};
}

// A sign-in is needed for the tool of the chosen account (none chosen: the tools that a template uses).
const neededTools = (data) => data.tools.filter((tool) => tool.provider && (data.primary ? tool.required : tool.templates.length));
const toolsReady = (data) => data.tools.every((tool) => !tool.required || tool.installed) && neededTools(data).every((tool) => tool.signed_in)
  && (data.primary !== "ollama" || Boolean(data.local && data.local.installed && data.local.models));

function setReady(ready) {
  const news = state.ready !== ready;
  state.ready = ready;
  remember("mehteran.ready", ready ? "1" : "");
  placeOnboarding();
  $("#setup-banner").hidden = ready || !(state.tab === "runs" || (state.tab === "workflows" && !isEditorHash(state.hash)));
  if (news && typeof tourScreen === "function") tourScreen();  // tour.js: the first answer comes after the screen is shown
}

// Setup's first question: the account decides which tool is installed and signed in. Names people know, not tools.
const PRIMARY_CHOICES = [["claude", "primary_claude", "primary_claude_hint"], ["codex", "primary_chatgpt", "primary_chatgpt_hint"],
  ["antigravity", "primary_google", "primary_google_hint"], ["ollama", "primary_none", "primary_none_hint"]];
const primaryName = (id) => S((PRIMARY_CHOICES.find((c) => c[0] === id) || [, "primary_none"])[1]);

async function setPrimary(button, primary) {
  if (!await act(button, () => api("PUT", "/api/setup/primary", {primary}))) return;
  state.askPrimary = !primary;  // "Change": the question again, also when a tool is already signed in
  loadTools();
}

function choosePrimary() {
  return [h("h3", {}, S("primary_title")), h("p", {class: "muted"}, S("primary_intro")),
    h("div", {class: "primary-choices"}, PRIMARY_CHOICES.map(([id, name, hint]) =>
      h("button", {type: "button", class: "primary-choice", onclick: (e) => setPrimary(e.currentTarget, id)},
        h("b", {}, S(name)), h("span", {class: "small muted"}, S(hint))))),
    h("p", {class: "small muted"}, S("primary_later"))];
}

const changeLink = () => h("button", {type: "button", class: "linkish small", onclick: (e) => setPrimary(e.currentTarget, "")}, S("primary_change"));

// The sign-in of one tool: a window (or, for Gemini, the browser) opens; this page watches for the result.
async function signIn(button, tool) {
  const method = tool.id === "gemini" ? "google" : "terminal";
  const r = await act(button, () => api("POST", `/api/tools/${encodeURIComponent(tool.id)}/login`, {method}));
  if (r) state.signInUntil = Date.now() + 10 * 60 * 1000;
  loadTools();
}

const chatStart = () => h("button", {type: "button", class: "btn", onclick: () => go("chat")}, S("chat_new"));  // the other way to start

function onboarding(data, ready) {
  const anySignedIn = data.tools.some((tool) => tool.provider && tool.signed_in);
  if (!data.primary && (state.askPrimary || (!anySignedIn && !ready))) return choosePrimary();
  const required = data.tools.filter((tool) => tool.required);
  const local = data.local || {};
  const installedCount = required.filter((tool) => tool.installed).length + (data.primary === "ollama" && local.installed ? 1 : 0);
  const totalCount = required.length + (data.primary === "ollama" ? 1 : 0);
  const needed = neededTools(data);
  const signedIn = needed.filter((tool) => tool.signed_in).length;
  const job = data.all_job, installing = Boolean(job && job.running) || Boolean(local.job && local.job.running);
  const mine = data.tools.find((tool) => tool.id === data.primary);
  const steps = [
    {done: installedCount === totalCount && !installing, title: S("step_install"), detail: S("step_install_done", {done: installedCount, total: totalCount}),
      body: [h("p", {class: "small muted"}, S(installing ? "installing_needed" : "step_install_hint")),
        installing ? null : h("div", {class: "row"}, h("button", {type: "button", class: "btn primary", onclick: async (e) => {
          await act(e.currentTarget, () => (data.primary ? api("PUT", "/api/setup/primary", {primary: data.primary}) : api("POST", "/api/tools/install-missing")));
          loadTools();
        }}, S("install_missing"))),
        job ? h("pre", {class: "log"}, job.log.slice(-4000)) : null,
        local.job ? h("pre", {class: "log"}, local.job.log.slice(-4000)) : null]},
  ];
  if (data.primary === "ollama") {
    steps.push({done: Boolean(local.models), title: S("step_model"), detail: S(local.models ? "step_model_done" : "step_model_none"),
      body: [h("p", {class: "small muted"}, local.pulling ? pullText(local.pull) : S("step_model_hint")),
        local.pulling || !local.suggested ? null : h("div", {class: "row"}, h("button", {type: "button", class: "btn primary", onclick: async (e) => {
          await act(e.currentTarget, () => api("POST", "/api/ollama/pull", {name: local.suggested}));
          loadTools();
        }}, S("pull_recommended", {name: `${local.suggested}, ${gb(local.size)}`})))]});
  } else {
    steps.push({done: signedIn === needed.length, title: S("step_signin"), detail: S("step_signin_done", {done: signedIn, total: needed.length}),
      body: [h("p", {class: "small muted"}, S(state.signInUntil > Date.now() ? "watching_signin" : mine ? "step_signin_one" : "step_signin_hint")),
        mine && mine.installed && !mine.signed_in ? h("div", {class: "row"}, data.terminal || mine.id === "gemini"
          ? h("button", {type: "button", class: "btn primary", onclick: (e) => signIn(e.currentTarget, mine)}, S("sign_in_with_" + mine.id))
          : h("p", {class: "small"}, S("run_command", {command: mine.login_command}))) : null,
        mine && mine.sign_in_help ? h("p", {class: "small muted"}, mine.sign_in_help) : null]});
  }
  steps.push({done: data.runs > 0, title: S("step_run"), detail: S("step_run_done", {count: data.runs}),
    body: [h("div", {class: "row"}, h("button", {type: "button", class: "btn primary", onclick: () => go("workflows")}, S("go_workflows")), chatStart())]});
  const now = steps.findIndex((st) => !st.done);
  const chosen = data.primary ? h("p", {class: "small muted primary-line"}, S("primary_chosen", {name: primaryName(data.primary)}), " · ", changeLink()) : null;
  if (ready || now === -1) {
    return [h("div", {class: "ready-line"}, h("span", {class: "jnode done", "aria-hidden": "true"}, "✓"),
      h("div", {class: "stack"}, h("b", {}, S("all_done")), chosen),
      h("button", {type: "button", class: "btn primary", onclick: () => go("workflows")}, S("go_workflows")), chatStart())];
  }
  return [h("h3", {}, S("start_title")), h("p", {class: "muted"}, S("start_intro")), chosen,
    h("ol", {class: "onboard"}, steps.map((st, i) => h("li", {class: `onboard-step ${st.done ? "done" : ""} ${i === now ? "current" : ""} ${i > now ? "later" : ""}`},
      h("span", {class: "check", "aria-hidden": "true"}, st.done ? "✓" : String(i + 1)),
      h("div", {class: "stack"}, h("div", {}, h("b", {}, st.title), " ", h("span", {class: "muted small"}, st.detail)),
        i === now ? st.body : null))))];
}

// The PDF reader: needed by every document workflow, but it has no account or limits, so it sits with the other
// tools of this computer ("Local tools"). Drawn from GET /api/tools into its place in that list (loadLocal).
function drawPdfTool() {
  const slot = document.getElementById("pdf-tool");
  // In place while it stays in its group, so that what the user typed in the other rows stays.
  if (slot && state.pdfTool && slot.parentElement.dataset.installed === String(Boolean(state.pdfTool.installed))) slot.replaceWith(pdfToolRow(state.pdfTool));
  else drawLocalTools();
  localToolsStatus();
}

// The rows of the local tools in two groups: first those that can be installed, then the installed ones.
function drawLocalTools() {
  const box = document.getElementById("local-tool-groups");
  if (!box || !state.localTools) return;
  const all = [...(state.pdfTool ? [state.pdfTool] : []), ...state.localTools];
  fill(box, [false, true].map((installed) => {
    const group = all.filter((tool) => Boolean(tool.installed) === installed);
    return group.length ? [h("h3", {class: "setup-subhead"}, `${S(installed ? "installed" : "not_installed")} (${group.length})`),
      h("div", {class: "card tool-list", "data-installed": String(installed)},
        group.map((tool) => (tool === state.pdfTool ? pdfToolRow(tool) : localToolRow(tool))))] : null;
  }));
}

// Known once both answers are there: the tools of this computer and the PDF reader.
function localToolsStatus() {
  if (!state.localTools || !state.pdfTool) return;
  const all = [state.pdfTool, ...state.localTools];
  drawSetupList();  // addons.js
  setupStatus("tools", S("setup_installed_count", {count: all.filter((tool) => tool.installed).length, total: all.length}), !state.pdfTool.installed,
    `${all.filter((tool) => tool.installed).length}/${all.length}`);
}

function pdfToolRow(tool) {
  return toolRow(tool, {title: S("setup_use_pdf"), name: tool.name, about: `${S("pdf_uses")} ${tool.requirements}`, required: true, install: async (e) => {
    await act(e.currentTarget, () => api("POST", `/api/tools/${encodeURIComponent(tool.id)}/install`));
    loadTools();
  }});
}

// The subject of a local tool, as a tile in its colour (live.js ICONS).
const toolTile = (id) => iconTile({python: "data", "code-map": "developers", "codex-acp": "developers", programs: "developers", browser: "web", speech: "chat", image: "media"}[id] || "documents");

// One small tool in a row: what it is for, its name and version, what it does, and its state or the install button. The
// settings of an installed one (more) are under "Details". open: "Details" starts open.
function toolRow(tool, {title, name, about, required, install, warnings = [], more, jobs, open}) {
  const running = Boolean(tool.job && tool.job.running), failed = Boolean(tool.job && !running && tool.job.code !== 0);
  const opened = state.toolOpen = state.toolOpen || {};  // as the user left it: a running install draws the list again
  return h("article", {class: "tool-row local-tool", id: tool.id === "pdf" ? "pdf-tool" : null, "data-id": tool.id},
    h("div", {class: "tool-row-head"}, toolTile(tool.id),
      h("div", {class: "tool-row-name"}, h("h3", {}, title),
        h("span", {class: "small muted"}, [name === title ? "" : name, versionOf(tool.version), sourceText(tool)].filter(Boolean).join(" · "))),
      h("p", {class: "small muted tool-about"}, about),
      required && !tool.installed ? need(true) : null,
      tool.installed && !failed ? h("span", {class: "badge good"}, S("installed"))
        : h("button", {type: "button", class: "btn" + (required ? " primary" : ""), disabled: running, "aria-label": `${S("install")}: ${title}`, onclick: install},
          S(running ? "installing" : "install"))),
    warnings.length ? h("div", {class: "badges"}, warnings.map((key) => h("span", {class: "badge warn"}, S(key)))) : null,
    running || failed ? (tool.id === "pdf" ? h("pre", {class: "log"}, tool.job.log.slice(-4000)) : jobBox(tool.job, tool.id)) : null,
    jobs,
    tool.installed && more ? h("details", {class: "tool-more", open: tool.id in opened ? opened[tool.id] : Boolean(open),
      ontoggle: (e) => { opened[tool.id] = e.currentTarget.open; }}, h("summary", {class: "small"}, S("details")),
    h("div", {class: "stack"}, more)) : null);
}

// An AI tool, as a tile in its colour with its instrument (chat.js).
function aiTile(provider) {
  const tone = chatTone({name: provider}) || "local";
  return h("span", {class: "kind-tile hue-" + {claude: "olive", gpt: "teal", gemini: "violet", local: "slate"}[tone]}, icon(CHAT_INSTRUMENTS[tone]));
}

function toolCard(tool, terminal) {
  const job = tool.job, running = job && job.running;
  const id = encodeURIComponent(tool.id);
  const actions = [];
  const keyForm = h("form", {class: "keyform", hidden: true, onsubmit: async (e) => {
    e.preventDefault();
    const input = $("input", e.currentTarget);
    await act($("button", e.currentTarget), () => api("POST", `/api/tools/${id}/login`, {method: "key", key: input.value}));
    input.value = "";
    loadTools();
  }}, h("input", {type: "password", placeholder: S("api_key"), "aria-label": S("api_key"), autocomplete: "off", required: true}),
  h("button", {type: "submit", class: "btn primary"}, S("save")));
  if (!tool.installed || (job && !running && job.code !== 0)) {
    actions.push(h("button", {type: "button", class: "btn primary", disabled: running, onclick: async (e) => {
      await act(e.currentTarget, () => api("POST", `/api/tools/${id}/install`));
      loadTools();
    }}, S(running ? "installing" : "install")));
  }
  if (tool.installed && tool.provider) {
    const main = tool.signed_in ? "" : " primary";
    const login = async (e, method) => {
      const r = await act(e.currentTarget, () => api("POST", `/api/tools/${id}/login`, {method}));
      if (r) state.signInUntil = Date.now() + 10 * 60 * 1000;
      loadTools();
    };
    if (tool.id === "gemini") actions.push(h("button", {type: "button", class: "btn" + main, onclick: (e) => login(e, "google")}, S("sign_in_with_gemini")));
    else actions.push(h("button", {type: "button", class: "btn" + main, disabled: !terminal, onclick: (e) => login(e, "terminal")},
      S("sign_in_with_" + (tool.id in {codex: 1, antigravity: 1} ? tool.id : "claude"))));  // the same words as Setup's steps
    if (["codex", "gemini"].includes(tool.id)) actions.push(h("button", {type: "button", class: "btn", onclick: () => {
      keyForm.hidden = !keyForm.hidden;
      if (!keyForm.hidden) $("input", keyForm).focus();
    }}, S("with_key")));
    if (tool.signed_in) actions.push(h("button", {type: "button", class: "btn", onclick: async (e) => {
      const b = e.currentTarget;
      b.textContent = S("testing");
      await act(b, () => api("POST", `/api/tools/${id}/test`));
      b.textContent = S("test");
    }}, S("test")));
  }
  // Who uses the tool: the templates.
  const names = tool.templates || [];
  const uses = !tool.provider ? S("pdf_uses") : !tool.configured ? S("not_configured")
    : names.length ? S("used_by", {names: names.slice(0, 3).join(", ") + (names.length > 3 ? " " + S("and_more", {count: names.length - 3}) : "")})
    : S("not_used");
  const q = tool.quota;
  const quota = q && q.since ? (q.until > Date.now() / 1000 && !(q.cleared > q.since)
    ? h("div", {class: "notice warn small"}, S("quota_now", {time: fmtTime(q.until)}))
    : h("div", {class: "small muted"}, S("quota_last", {time: fmtTime(q.since)}))) : null;
  // A tool that is ready: its name, one status line and "Test"; the rest under "Details".
  const ready = tool.installed && (!tool.provider || tool.signed_in) && !running && !(job && job.code !== 0);
  // One that is not installed and that nothing needs is as short, with "Install".
  const offered = !tool.installed && !tool.required && !job;
  if (ready || offered) {
    const test = ready ? actions.find((b) => b.textContent === S("test")) : actions[0];
    if (offered) test.classList.remove("primary");
    return h("article", {class: "card tool compact", "data-id": tool.id},
      h("div", {class: "tool-head"}, aiTile(tool.provider), h("h3", {}, tool.name), h("span", {class: "muted small"}, versionOf(tool.version))),
      h("div", {class: "badges"}, h("span", {class: "badge " + (ready ? "good" : "state")}, S(offered ? "not_installed" : tool.provider ? "signed_in" : "installed")),
        tool.billing === "api_key" ? billingBadge(tool.billing) : null),
      tool.sign_in_info || offered ? h("div", {class: "small muted"}, offered ? tool.requirements : tool.sign_in_info) : null,
      quota && q.until > Date.now() / 1000 ? quota : null,
      ready && tool.provider ? usageMini(canonicalProvider(tool.provider)) : null,  // live.js: what is left of its limit, without opening Details
      h("div", {class: "tool-foot"},
        h("details", {class: "tool-more"}, h("summary", {class: "small"}, S("details")),
          h("div", {class: "stack"}, h("div", {class: "uses"}, uses), offered ? null : h("div", {class: "small muted"}, tool.requirements),
            tool.provider ? usageSlot(canonicalProvider(tool.provider)) : null, keyForm, h("div", {class: "actions"}, actions.filter((b) => b !== test)))),
        test));
  }
  return h("article", {class: "card tool", "data-id": tool.id},
    h("div", {class: "tool-head"}, aiTile(tool.provider), h("h3", {}, tool.name), h("span", {class: "muted small"}, versionOf(tool.version))),
    h("div", {class: "badges"},
      need(tool.required),
      h("span", {class: "badge " + (tool.installed ? "good" : "bad")}, S(tool.installed ? "installed" : "not_installed")),
      tool.installed && tool.provider ? h("span", {class: "badge " + (tool.signed_in ? "good" : "warn")},
        S(tool.signed_in ? "signed_in" : "not_signed_in")) : null,
      tool.installed && tool.billing === "api_key" ? billingBadge(tool.billing) : null),  // stream P: a paid call
    tool.signed_in && tool.sign_in_info ? h("div", {class: "small muted"}, tool.sign_in_info) : null,
    h("div", {class: "uses"}, uses),
    h("div", {class: "small muted"}, tool.requirements),
    tool.installed && !tool.signed_in && tool.sign_in_help ? h("div", {class: "small"}, tool.sign_in_help) : null,
    quota,
    tool.provider ? usageSlot(canonicalProvider(tool.provider)) : null,
    !terminal && tool.installed && !tool.signed_in && tool.provider ? h("p", {class: "small muted"}, S("run_command", {command: tool.login_command})) : null,
    keyForm,
    job ? h("pre", {class: "log"}, job.log.slice(-4000)) : null,
    h("div", {class: "actions"}, actions));
}

// A provider whose models run on this computer (Ollama).
const localTag = (p) => (p && p.local ? h("span", {class: "local-tag", title: S("local_hint")}, S("local")) : null);
// "Required" for the tools that the templates use (and the PDF reader); "optional" otherwise.
const need = (required) => h("span", {class: "need " + (required ? "required" : "optional")}, S(required ? "need_required" : "need_optional"));
const GB = 1024 * 1024 * 1024;
const gb = (bytes) => (bytes == null ? "–" : bytes >= GB ? `${(bytes / GB).toFixed(1)} GB` : fileSize(bytes));

// A confirmation in a dialog of the page (not the browser's confirm()): a title, lines of facts and two buttons.
// danger: the action deletes something (a red button instead of the green one).
function askConfirm(title, lines, ok, danger) {
  const dialog = $("#confirm-dialog");
  return new Promise((resolve) => {
    const done = (answer) => { dialog.close(); resolve(answer); };
    fill(dialog, h("form", {method: "dialog", onsubmit: (e) => { e.preventDefault(); done(true); }},
      h("div", {class: "dialog-head"}, h("h3", {id: "confirm-title"}, title)),
      h("div", {class: "layout-body stack"}, lines.filter(Boolean).map((line) => h("p", {class: "small"}, line))),
      h("div", {class: "dialog-foot row"},
        h("button", {type: "button", class: "btn", onclick: () => done(false)}, S("cancel_action")),
        h("button", {type: "submit", class: danger ? "btn danger confirm-ok" : "btn primary confirm-ok"}, ok))));
    dialog.addEventListener("cancel", () => resolve(false), {once: true});
    dialog.showModal();
    $("button.confirm-ok", dialog).focus();
  });
}

// Buttons that each show one panel: [[key, title, body]]. pick(key) keeps the choice for the next drawing.
function setupTabs(name, chosen, pick, tabs) {
  const panels = tabs.map(([key, , body]) => h("div", {class: "setup-tab stack", "data-tab-panel": key, hidden: key !== chosen}, body));
  const buttons = tabs.map(([key, title]) => h("button", {type: "button", "data-tab-key": key, "aria-pressed": String(key === chosen), onclick: () => {
    pick(key);
    panels.forEach((panel) => (panel.hidden = panel.dataset.tabPanel !== key));
    buttons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.tabKey === key)));
  }}, title));
  return [h("div", {class: "setup-seg", "data-tabs": name, role: "group"}, buttons), panels];
}

// --- setup: local models (Ollama) and text recognition (Tesseract OCR); both optional --------------------
async function loadLocal() {
  clearTimeout(state.localPoll);
  const seq = state.localSeq = (state.localSeq || 0) + 1;  // only the latest answer is drawn
  let data, models = null;
  try {
    data = await api("GET", "/api/local-tools");
    const ollama = data.tools.find((x) => x.id === "ollama");
    if (ollama.installed || ollama.running) models = await api("GET", "/api/ollama/models");
  } catch (e) {
    fill($("#local-tools"), problemsBox(e));
    fill($("#local-models"), problemsBox(e));
    return;
  }
  if (state.tab !== "setup" || seq !== state.localSeq) return;
  const pull = data.pull || {};
  const pulling = pull.name && !pull.done;
  // A finished download changes the models offered by the editor and the run window.
  if (state.pulling && !pulling) api("GET", "/api/info").then((info) => { INFO = info; }).catch(() => {});
  state.pulling = pulling;
  if (pulling) state.pullSeen = pull.name;
  const ollama = data.tools.find((x) => x.id === "ollama");
  state.localTools = Object.keys(TOOL_TEXT).map((id) => data.tools.find((x) => x.id === id)).filter(Boolean);
  localToolsStatus();
  setupStatus("models", models ? S("setup_models_count", {count: models.installed.length}) : S("not_installed"), false, models && models.installed.length);
  fill($("#local-tools"), h("p", {class: "muted local-head"}, S("local_intro")), h("div", {class: "stack", id: "local-tool-groups"}));
  drawLocalTools();
  fill($("#local-models"), ollamaCard(ollama, models, pull));
  // An install job: the whole section again (its log grows). A download: only its progress line, so that the
  // buttons stay in place (a click on Cancel is not lost to a redraw); the section again when it ends.
  const jobs = data.tools.flatMap((x) => [x.job, x.languages_job, x.models_job]);
  if (jobs.some((j) => j && j.running)) state.localPoll = setTimeout(loadLocal, 1500);
  else if (pulling) state.localPoll = setTimeout(pollPull, 1000);
}

async function pollPull() {
  let pull;
  try { pull = await api("GET", "/api/ollama/pull"); } catch { state.localPoll = setTimeout(pollPull, 3000); return; }
  if (state.tab !== "setup") return;
  if (!pull.name || pull.done || !$(".pull-box")) return loadLocal();
  $(".pull-box .pull-text").textContent = pullText(pull);
  $(".pull-box .fill").style.width = (pull.percent || 0) + "%";
  $(".pull-box progress").value = pull.percent || 0;
  for (const el of document.querySelectorAll("[data-pull]")) el.textContent = percentText(Math.round(pull.percent || 0));
  state.localPoll = setTimeout(pollPull, 1000);
}

const pullText = (pull) => (pull.error ? pull.error : pull.cancelled ? S("pull_cancelled") : pull.done ? S("pull_done")
  : `${pull.status || ""} · ${gb(pull.completed)} / ${gb(pull.total)} · ${Math.round(pull.percent || 0)}%`);

function jobBox(job, cancelKey) {
  if (!job) return null;
  return h("div", {class: "stack"}, h("pre", {class: "log"}, job.log.slice(-4000)),
    job.running ? h("div", {class: "row"}, h("button", {type: "button", class: "btn small danger", onclick: async (e) => {
      await act(e.currentTarget, () => api("POST", `/api/local-tools/${cancelKey}/cancel`));
      loadLocal();
    }}, S("cancel"))) : null);
}

function sourceText(tool) {
  return tool.source === "system" ? S("source_system") : tool.source === "mehteran" ? S("source_mehteran") : "";
}

function ollamaCard(tool, models, pull) {
  const running = tool.job && tool.job.running;
  const install = async (e) => {
    const ok = await askConfirm(S("ollama_install_title"), [
      S("ollama_install_what", {version: tool.pinned_version}),
      S("ollama_install_source"),
      S("install_where", {path: tool.install_dir}),
      S("disk_free_line", {free: gb(tool.disk_free)})], S("install"));
    if (!ok) return;
    await act(e.currentTarget, () => api("POST", "/api/local-tools/ollama/install"));
    loadLocal();
  };
  return h("article", {class: "card tool local-tool", "data-id": "ollama"},
    h("div", {class: "tool-head"}, h("h3", {}, tool.name), h("span", {class: "muted small"}, tool.version || "")),
    h("div", {class: "badges"}, tool.installed || tool.running
      ? h("span", {class: "badge " + (tool.running ? "good" : "")}, S(tool.running ? "ollama_running" : "ollama_stopped"))
      : [need(false), h("span", {class: "badge bad"}, S("not_installed"))]),
    tool.installed ? null : [h("p", {class: "small muted"}, S("ollama_about")), h("p", {class: "small muted"}, S("ollama_honest"))],
    h("p", {class: "small muted"}, S("memory_line", {ram: gb(tool.memory), free: gb(tool.disk_free)})),
    tool.installed ? h("details", {class: "tool-more", open: Boolean(state.ollamaMore), ontoggle: (e) => { state.ollamaMore = e.currentTarget.open; }},
      h("summary", {class: "small"}, S("details")),
      h("div", {class: "stack small muted"}, h("div", {}, S("ollama_about")), h("div", {}, S("ollama_honest")),
        h("div", {class: "path-line"}, [sourceText(tool), S("models_dir_line", {path: tool.models_dir})].filter(Boolean).join(" · ")))) : null,
    jobBox(tool.job, "ollama"),
    !tool.installed || (tool.job && !running && tool.job.code !== 0)
      ? h("div", {class: "actions"}, h("button", {type: "button", class: "btn primary", disabled: running, onclick: install}, S(running ? "installing" : "install"))) : null,
    models ? modelManager(models, pull) : null);
}

// A new conversation with this model: the next step after a download.
function chatButton(name) {
  return h("button", {type: "button", class: "btn small", "aria-label": `${S("tab_chat")}: ${name}`, onclick: async (e) => {
    e.currentTarget.disabled = true;
    chat.wantModel = "ollama/" + name;
    remember("mehteran.chatModel", chat.wantModel);
    INFO = await api("GET", "/api/info").catch(() => INFO);  // the picker's list has the new model
    go("chat");
  }}, S("tab_chat"));
}
const toolsBadge = (can) => (can ? h("span", {class: "badge", title: S("model_tools_hint")}, S("model_tools")) : null);
const chatsWith = (name) => !/embed|bge/i.test(name);  // an embedding model cannot answer

function modelManager(models, pull) {
  const pulling = pull.name && !pull.done;
  const tooBig = (m) => (models.memory && m.ram > models.memory ? S("too_big_ram", {ram: gb(m.ram), have: gb(models.memory)})
    : models.disk_free != null && m.size > models.disk_free ? S("too_big_disk", {size: gb(m.size), free: gb(models.disk_free)}) : "");
  const start = async (button, name, force) => {
    state.pullSeen = name;
    try {
      const res = await api("POST", "/api/ollama/pull", {name, force: Boolean(force)});
      if (res.warnings && res.warnings.length) toast(res.warnings.join(" "));
    } catch (err) {
      if (err.status === 409 && err.problems.length && !force) {
        if (await askConfirm(err.message, err.problems, S("pull_anyway"))) return start(button, name, true);
      } else toast(err.message, true);
    }
    await loadLocal();
    const box = $(".pull-box");  // the progress is above the lists: show it
    if (box) box.scrollIntoView({block: "nearest"});
  };
  const custom = h("input", {type: "text", class: "mono", placeholder: "qwen2.5:7b", "aria-label": S("custom_model"), spellcheck: "false",
    pattern: "(hf\\.co/[A-Za-z0-9][A-Za-z0-9._\\-]{0,79}/)?[A-Za-z0-9][A-Za-z0-9._\\-]{0,79}(/[A-Za-z0-9][A-Za-z0-9._\\-]{0,79})?(:[A-Za-z0-9][A-Za-z0-9._\\-]{0,79})?", required: true});
  // The server remembers the last download: once it ended well it is shown only to the page that saw it run.
  const progress = pull.name && (pulling || pull.error || state.pullSeen === pull.name) ? h("div", {class: "pull-box", role: "status"},
    h("div", {class: "row"}, h("b", {}, pull.name), h("span", {class: "small muted grow pull-text"}, pullText(pull)),
      pulling ? h("button", {type: "button", class: "btn small danger", onclick: async (e) => { await act(e.currentTarget, () => api("POST", "/api/ollama/pull/cancel")); loadLocal(); }}, S("cancel"))
        : !pull.error && !pull.cancelled && chatsWith(pull.name) ? chatButton(pull.name) : null),
    h("div", {class: "track", "aria-hidden": "true"}, h("div", {class: "fill" + (pull.error ? " failed" : pull.cancelled ? " stopped" : ""), "data-w": pull.done && !pull.error ? 100 : pull.percent || 0})),
    h("progress", {max: 100, value: pull.percent || 0, class: "visually-hidden", "aria-label": S("pull_progress", {name: pull.name})})) : null;
  // One source at a time: the installed models, Ollama's own library, Hugging Face. The chosen one stays when the card
  // is drawn again (a download redraws it every second); with no model yet the recommended ones are chosen.
  const chosen = state.modelTab || (!models.installed.length && models.running ? "recommended" : "installed");
  const rest = models.recommended.filter((m) => tooBig(m) || m.kind === "embedding");
  const tabs = setupTabs("model", chosen, (key) => { state.modelTab = key; }, [
    ["installed", S("models_installed_count", {count: models.installed.length}), [
      models.installed.length ? h("ul", {class: "plain model-list"}, models.installed.map((m) => h("li", {class: "row"},
        h("code", {}, m.name), toolsBadge((m.capabilities || []).includes("tools")), h("span", {class: "small muted grow"}, `${gb(m.size)}${m.modified ? " · " + fmtTime(Date.parse(m.modified) / 1000) : ""}`),
        chatsWith(m.name) ? chatButton(m.name) : null,
        h("button", {type: "button", class: "btn small danger", onclick: async (e) => {
          const b = e.currentTarget;
          if (!await askConfirm(S("delete"), [S("model_delete_confirm", {name: m.name})], S("delete"), true)) return;
          if (await act(b, () => api("POST", "/api/ollama/delete", {name: m.name}))) { toast(S("deleted")); loadLocal(); }
        }}, S("delete")))))
        : h("p", {class: "small muted"}, S(models.running ? "no_local_models" : "ollama_not_running"))]],
    ["recommended", S("models_from_ollama"), [
      h("p", {class: "small muted"}, S("models_recommended"), " · ",
        h("a", {href: "https://ollama.com/library", target: "_blank", rel: "noopener noreferrer"}, "↗ " + S("ollama_library"))),
      // One line per model: those that this computer runs well; the others (too big, or not for chatting) folded.
      recTable(models.recommended.filter((m) => !tooBig(m) && m.kind !== "embedding"), tooBig, start, pull),
      rest.length ? h("details", {class: "small rec-more"}, h("summary", {}, S("models_more", {count: rest.length})),
        recTable(rest, tooBig, start, pull)) : null,
      h("form", {class: "row custom-model", onsubmit: (e) => { e.preventDefault(); start($("button", e.currentTarget), custom.value.trim()); }},
        h("label", {}, S("custom_model")), custom, h("button", {type: "submit", class: "btn", disabled: pulling}, S("download"))),
      h("p", {class: "small muted"}, S("one_pull_note"))]],
    ["huggingface", S("models_from_hf"), hfPanel(models, tooBig, start, pull)]]);
  const el = h("section", {class: "models-box stack"}, progress, tabs);
  el.querySelectorAll(".fill[data-w]").forEach((x) => (x.style.width = x.dataset.w + "%"));
  return el;
}

// Models of Hugging Face: a link, a name or search words → the files of one model, or the models found. What was found
// stays in state.hf, so that it is still there when a download draws the card again.
function hfPanel(models, tooBig, start, pull) {
  const field = h("input", {type: "text", dir: "ltr", maxlength: 300, required: true, "aria-label": S("hf_field"), placeholder: S("hf_field"),
    spellcheck: "false", autocomplete: "off", value: state.hfQuery || "", oninput: (e) => { state.hfQuery = e.currentTarget.value; }});
  const button = h("button", {type: "submit", class: "btn"}, S("hf_find"));
  const out = h("div", {class: "stack hf-found", role: "status"});
  const draw = state.hfDraw = () => {
    const hf = state.hf || {};
    button.disabled = Boolean(hf.busy);
    fill(out, hf.busy ? h("p", {class: "small muted"}, S("loading")) : hf.error ? h("p", {class: "small warn-text"}, hf.error)
      : !hf.data ? null : hf.data.model ? hfModel(hf.data.model, models, tooBig, start, pull) : hfResults(hf, find));
  };
  const find = async (query) => {
    const hf = state.hf = {query, busy: true};
    field.value = state.hfQuery = query;
    draw();
    try { hf.data = await api("POST", "/api/huggingface/find", {query}); } catch (err) { hf.error = err.message; }
    hf.busy = false;
    if (state.hf === hf) state.hfDraw();  // the card may have been drawn again meanwhile, the search repeated
  };
  draw();
  return [h("form", {class: "row custom-model", onsubmit: (e) => { e.preventDefault(); find(field.value.trim()); }}, field, button),
    h("p", {class: "small muted"}, S("hf_hint")), out];
}

const hfLink = (repo) => h("a", {href: "https://huggingface.co/" + repo, target: "_blank", rel: "noopener noreferrer"}, "↗ " + repo);

function hfResults(hf, find) {
  const {results, repo} = hf.data;
  if (!results.length) return h("p", {class: "small"}, S("hf_none", {query: hf.query}));
  return [repo ? h("p", {class: "small"}, S("hf_no_gguf", {repo})) : null,
    h("ul", {class: "plain model-list"}, results.map((r) => h("li", {class: "row"},
      h("button", {type: "button", class: "linkish hf-repo", onclick: () => find(r.repo)}, r.repo),
      h("span", {class: "small muted"}, S("hf_downloads", {count: r.downloads.toLocaleString(LANG)})))))];
}

function hfModel(model, models, tooBig, start, pull) {
  const installed = new Set(models.installed.map((m) => m.name.toLowerCase()));
  // The link above names the model: a file is named by its tag, or in full when two files share one.
  const tags = model.files.map((f) => f.tag);
  const list = model.files.map((f) => ({...f, label: tags.indexOf(f.tag) === tags.lastIndexOf(f.tag) ? f.tag : f.file, installed: installed.has(f.name.toLowerCase())}));
  // One file is offered first: Q4_K_M, the usual balance of size and quality; else the largest one up to its size that
  // this computer can run; else the smallest.
  const usual = list.find((f) => f.tag.toUpperCase() === "Q4_K_M") || list.find((f) => /^(UD-)?Q4/i.test(f.tag));
  const first = list.filter((f) => !tooBig(f) && (!usual || f.size <= usual.size)).pop() || list[0];
  const others = list.filter((f) => f !== first);
  return [h("p", {class: "small"}, hfLink(model.repo)),
    model.gated ? h("p", {class: "small notice warn"}, S("hf_gated")) : [
      first ? recTable([first], tooBig, start, pull) : null,
      others.length ? h("details", {class: "small rec-more"}, h("summary", {}, S("hf_others", {count: others.length})),
        recTable(others, tooBig, start, pull)) : null,
      model.split ? h("p", {class: "small muted"}, S("hf_split", {count: model.split})) : null]];
}

function recTable(list, tooBig, start, pull) {
  const pulling = pull.name && !pull.done;
  return h("div", {class: "table-wrap"}, h("table", {class: "rec-table"}, h("tbody", {}, list.map((m) => {
    const warn = tooBig(m);
    return h("tr", {class: warn ? "too-big" : ""},
      h("th", {scope: "row"}, h("code", {title: m.file}, m.label || m.name),
        m.kind === "vision" || m.kind === "embedding" ? [" ", h("span", {class: "badge"}, S(m.kind === "vision" ? "model_kind_vision" : "model_kind_embedding"))] : null, m.tools ? [" ", toolsBadge(true)] : null),
      h("td", {class: "small muted nowrap"}, m.languages
        ? S("model_facts", {size: gb(m.size), ram: gb(m.ram), languages: m.languages.join(", ")}) : S("hf_need", {size: gb(m.size), ram: gb(m.ram)})),
      h("td", {class: "small"}, m.notes ? L(m.notes) : null, warn ? h("div", {class: "warn-text"}, "⚠ " + warn) : null),
      h("td", {class: "rec-action"}, pulling && pull.name === m.name
        ? h("span", {class: "badge", "data-pull": "", "aria-label": S("pull_progress", {name: m.name})}, percentText(Math.round(pull.percent || 0)))
        : m.installed ? h("span", {class: "badge good"}, S("installed"))
        : h("button", {type: "button", class: "btn small" + (warn ? "" : " primary"), disabled: pulling, onclick: (e) => start(e.currentTarget, m.name)}, S("download"))));
  }))));
}

// The languages of the text recognition: the installed ones in one line, the list to add more folded.
function ocrLanguages(tool) {
  const running = tool.languages_job && tool.languages_job.running;
  const boxes = tool.available_languages.map((l) => h("label", {class: "check"},
    h("input", {type: "checkbox", value: l.code, checked: l.installed || ["tur", "eng"].includes(l.code), disabled: l.installed}),
    h("span", {}, `${S("ocr_lang_" + l.code)} (${l.code})`), h("span", {class: "small muted"}, l.installed ? " · " + S("installed") : ` · ${gb(l.size)}`)));
  const languages = async (e) => {
    const codes = boxes.map((b) => $("input", b)).filter((i) => i.checked && !i.disabled).map((i) => i.value);
    if (!codes.length) return toast(S("ocr_pick_languages"), true);
    await act(e.currentTarget, () => api("POST", "/api/local-tools/ocr-languages/install", {languages: codes}));
    loadLocal();
  };
  return [h("p", {class: "small"}, h("b", {}, S("ocr_languages_title")), ": ",
    tool.available_languages.filter((l) => l.installed).map((l) => S("ocr_lang_" + l.code)).join(", ") || "–"),
  h("details", {class: "small ocr-more", open: Boolean(running)}, h("summary", {}, S("ocr_add_languages")),
    h("fieldset", {class: "plain stack"}, h("legend", {class: "visually-hidden"}, S("ocr_languages_title")), boxes,
      h("p", {class: "small muted"}, S("ocr_ottoman_note")),
      h("div", {class: "row"}, h("button", {type: "button", class: "btn", disabled: running, onclick: languages}, S("ocr_install_languages")))))];
}

// The small tools, in the order of the list. use: what the tool is for, its row's title (none: its own title says it).
// Each is installed after a confirmation of version, size and source; the job log has a cancel button.
const TOOL_TEXT = {
  ocr: {use: "setup_use_ocr", title: "Tesseract OCR", about: "ocr_about", ask: "ocr_install_title", what: "ocr_install_what", source: "ocr_install_source"},
  typst: {use: "setup_use_typst", title: "Typst", about: "typst_about", ask: "typst_install_title", what: "typst_install_what", source: "typst_install_source"},
  pandoc: {use: "setup_use_pandoc", title: "Pandoc", about: "pandoc_about", ask: "pandoc_install_title", what: "pandoc_install_what", source: "pandoc_install_source"},
  speech: {title: null, about: "speech_about", ask: "speech_install_title", what: "speech_install_what", source: "speech_install_source"},
  qpdf: {use: "setup_use_qpdf", title: "qpdf", about: "qpdf_about", ask: "qpdf_install_title", what: "qpdf_install_what", source: "qpdf_install_source"},
  browser: {title: null, about: "browser_about", ask: "browser_install_title", what: "browser_install_what", source: "browser_install_source"},
  image: {title: null, about: "image_about", ask: "image_install_title", what: "image_install_what", source: "image_install_source"},
  "codex-acp": {use: "setup_use_codex_acp", title: "Codex ACP", about: "codex_acp_about", ask: "codex_acp_install_title", what: "codex_acp_install_what", source: "codex_acp_install_source"},
  "code-map": {use: "setup_use_code_map", title: "graphify", about: "code_map_about", ask: "code_map_install_title", what: "code_map_install_what", source: "code_map_install_source"},
  programs: {use: "setup_use_programs", title: "uv, Node.js", about: "programs_about", ask: "programs_install_title", what: "programs_install_what", source: "programs_install_source"},
  python: {use: "setup_use_python", title: "Python (Pyodide, Deno)", about: "python_about", ask: "python_install_title", what: "python_install_what", source: "python_install_source"},
};

// Asks with the version, the source and the size, then starts the install (also from the Chat tab). Falsy: not started.
async function installLocalTool(tool, button, body) {  // body: {packages} of Python
  const text = TOOL_TEXT[tool.id];
  const ok = await askConfirm(S(text.ask), [
    S(text.what, {version: tool.pinned_version, ffmpeg: tool.ffmpeg_version || ""}),
    S(text.source),
    tool.download_size ? S("download_size_line", {size: gb(tool.download_size)}) : null,
    tool.poppler_first ? S("poppler_first_line") : null,
    tool.install_dir ? S("install_where", {path: tool.install_dir}) : null,
    tool.disk_free ? S("disk_free_line", {free: gb(tool.disk_free)}) : null], S("install"));
  return ok && act(button, () => api("POST", `/api/local-tools/${tool.id}/install`, body));
}

function localToolRow(tool) {
  const text = TOOL_TEXT[tool.id], name = text.title || S(tool.id + "_title");
  const warnings = {ocr: [!tool.pdftoppm && "ocr_no_poppler"], speech: [tool.path && !tool.ffmpeg && "speech_no_ffmpeg"],
    browser: [!tool.node && "browser_no_node", !tool.chrome && "browser_no_chrome"], image: [tool.low_memory && "image_low_memory"],
    "codex-acp": [!tool.node && "codex_acp_no_node"]}[tool.id] || [];
  const more = {ocr: () => ocrLanguages(tool), speech: () => [tool.ffmpeg ? h("p", {class: "small muted"}, S("speech_ffmpeg_line", {path: tool.ffmpeg})) : null, speechModels(tool)],
    browser: () => browserSignin(tool), typst: () => h("p", {class: "small muted"}, S(tool.arabic_font ? "typst_font_ok" : "typst_font_system"))}[tool.id];
  return toolRow(tool, {title: text.use ? S(text.use) : name, name, about: S(text.about), warnings: warnings.filter(Boolean),
    install: async (e) => { if (await installLocalTool(tool, e.currentTarget)) loadLocal(); },
    more: tool.installed && more ? more() : null,
    jobs: tool.installed ? [jobBox(tool.languages_job, "ocr-languages"), jobBox(tool.models_job, "speech-models")] : null,
    open: tool.id === "speech" && !tool.available_models.some((m) => m.installed)});  // it cannot work without a model
}

// The browser of agent steps: Chrome with Mehteran's own profile; the person signs in to the sites there once.
function browserSignin(tool) {
  const url = h("input", {type: "url", dir: "ltr", placeholder: "https://x.com/login", "aria-label": S("browser_signin_url")});
  const open = async (e) => {
    const res = await act(e.currentTarget, () => api("POST", "/api/browser/signin", {url: url.value.trim()}));
    if (res) toast(S("browser_signin_opened"));
  };
  return h("fieldset", {class: "plain stack"}, h("legend", {}, S("browser_signin_title")),
    h("p", {class: "small muted"}, S("browser_signin_note", {path: tool.profile || ""})),
    h("div", {class: "row"}, url, h("button", {type: "button", class: "btn", disabled: !tool.chrome, onclick: open}, S("browser_signin_open"))));
}

function speechModels(tool) {
  const busy = tool.models_job && tool.models_job.running;
  const boxes = tool.available_models.map((m) => h("label", {class: "check"},
    h("input", {type: "checkbox", value: m.name, checked: m.installed, disabled: m.installed}),
    h("span", {}, m.name), h("span", {class: "small muted"}, m.installed ? " · " + S("installed") : ` · ${gb(m.size)}`)));
  const download = async (e) => {
    const names = boxes.map((b) => $("input", b)).filter((i) => i.checked && !i.disabled).map((i) => i.value);
    if (!names.length) return toast(S("speech_pick_models"), true);
    await act(e.currentTarget, () => api("POST", "/api/local-tools/speech-models/install", {models: names}));
    loadLocal();
  };
  return h("fieldset", {class: "plain stack"}, h("legend", {}, S("speech_models_title")), boxes,
    h("p", {class: "small muted"}, S("speech_models_note")),
    h("div", {class: "row"}, h("button", {type: "button", class: "btn", disabled: busy, onclick: download}, S("speech_install_models"))));
}

// Saved API keys are write-only. The server returns their source and the selected voice ID.
async function loadVideoSettings() {
  const panel = $("#video-settings");
  if (panel.dataset.loaded) return;
  panel.dataset.loaded = "1";
  fill(panel, h("p", {class: "muted"}, S("loading")));
  try {
    drawVideoSettings(await api("GET", "/api/video-settings"));
  } catch (err) {
    delete panel.dataset.loaded;
    fill(panel, problemsBox(err), h("button", {type: "button", class: "btn", onclick: loadVideoSettings}, S("retry")));
  }
}

function drawVideoSettings(settings, notice = "") {
  const fields = [
    ["openai_key", "video_openai_key"],
    ["gemini_key", "video_gemini_key"],
    ["elevenlabs_key", "video_elevenlabs_key"],
    ["voice_id", "video_voice_id"],
  ];
  const there = fields.filter(([key]) => ["saved", "environment"].includes(settings.sources[key]) && key !== "voice_id").length;
  setupStatus("keys", S("setup_ready", {count: there}), false, there);
  const controls = new Map();
  const status = h("p", {class: "small", role: "status"}, notice);
  const update = async (button, changes) => {
    button.disabled = true;
    status.textContent = S("video_settings_saving");
    try {
      const updated = await api("PUT", "/api/video-settings", changes);
      drawVideoSettings(updated, S("video_settings_saved"));
      $("#video-settings button[type=submit]").focus();
    } catch (err) {
      status.textContent = err.message;
    } finally {
      button.disabled = false;
    }
  };
  const form = h("form", {class: "stack video-settings-form", onsubmit: (event) => {
    event.preventDefault();
    const changes = Object.fromEntries([...controls].map(([key, input]) => [key, input.value.trim()]).filter(([, value]) => value));
    if (Object.keys(changes).length) update(event.submitter, changes);
  }},
  h("p", {class: "small muted"}, S("video_settings_help")),
  fields.map(([key, label]) => {
    const voice = key === "voice_id";
    const id = "video-setting-" + key;
    const input = h("input", {id, type: voice ? "text" : "password", maxlength: voice ? 64 : 512,
      autocomplete: "off", spellcheck: "false", dir: "ltr", placeholder: voice ? settings.voice_id : S("video_paste_key"),
      "aria-describedby": id + "-source"});
    controls.set(key, input);
    const source = settings.sources[key];
    return h("div", {class: "stack video-settings-field"},
      h("label", {class: "fld-label", for: id}, S(label)),
      h("div", {class: "row"}, input,
        source === "saved" ? h("button", {type: "button", class: "btn small", onclick: (event) =>
          update(event.currentTarget, {[key]: null})}, S(voice ? "video_voice_reset" : "video_key_remove")) : null),
      h("span", {class: "small muted", id: id + "-source"}, S("video_source_" + source)));
  }),
  h("div", {class: "row"}, h("button", {type: "submit", class: "btn primary"}, S("save")), status));
  fill($("#video-settings"), form);
}
