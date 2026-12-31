"use strict";

// The user's own models (cards.py): a model that a ComfyUI on this computer runs, added with the file of its "Export (API)". Their part of the
// Setup page (with the image and video services): the list with the state of each, the window that adds one in two steps, and the trial.
// And the user's own agents (agents.py), with the AI accounts: a program that speaks ACP, added with the command that starts it.
// The server gets the content of the chosen file, never where it is. Every text of a card or of ComfyUI goes into the page as text.

const CARD_FILE_KB = 1024;  // web.py: CARD_WORKFLOW_LIMIT
const CARD_URL = "http://127.0.0.1:8188";
const cardNodes = (names) => names.slice(0, 8).join(", ") + (names.length > 8 ? " …" : "");

function cardState(card) {
  if (!card.on) return S("card_state_off");
  if (card.trust !== "verified") return S("card_state_untried");
  if (card.kind === "agent") {
    return [S(card.commands ? "agent_level_run" : card.access.includes("edit") ? "agent_level_edit" : "agent_level_chat"),
      card.version ? S("agent_version", {version: card.version}) : "", card.verified ? S("card_tried_on", {date: card.verified}) : ""].filter(Boolean).join(" · ");
  }
  const state = S(card.runs === "local" && card.cost === "free" ? "card_state_local" : card.runs === "cloud" ? "card_state_cloud" : "card_state_unknown");
  return card.verified ? `${state} · ${S("card_tried_on", {date: card.verified})}` : state;
}

const cardBoxes = () => [$("#own-models"), $("#own-agents")];
const cardRowOf = (id) => $(`:is(#own-models, #own-agents) [data-card="${CSS.escape(id)}"]`);

async function loadCards() {
  const [box, agents] = cardBoxes();
  for (const one of [box, agents]) if (!one.children.length) fill(one, h("p", {class: "muted"}, S("loading")));
  let data;
  try { data = await api("GET", "/api/cards"); }
  catch (err) {
    for (const one of [box, agents]) fill(one, problemsBox(err), h("button", {type: "button", class: "btn", onclick: loadCards}, S("retry")));
    return;
  }
  const trial = data.trial || {};
  const list = (kind) => {
    const found = data.cards.filter((card) => card.kind === kind);
    return found.length ? h("div", {class: "stack"}, found.map((card) => cardRow(card, trial.id === card.id ? trial : null, Boolean(trial.running)))) : null;
  };
  const models = list("capability"), own = list("agent");
  fill(box, h("h3", {}, S("cards_title")), h("p", {class: "muted"}, S("cards_intro")), h("p", {class: "small"}, S("cards_unknown_note")),
    models || h("p", {class: "small muted"}, S("cards_none")), models ? h("p", {class: "small muted"}, S("card_try_note")) : null,
    h("div", {class: "row"}, h("button", {type: "button", class: "btn", onclick: () => cardAdd()}, S("card_add"))));
  fill(agents, h("h3", {}, S("agents_title")), h("p", {class: "muted"}, S("agents_intro")), h("p", {class: "small"}, S("agents_unknown_note")),
    own || h("p", {class: "small muted"}, S("agents_none")), own ? h("p", {class: "small muted"}, S("agent_try_note")) : null,
    h("div", {class: "row"}, h("button", {type: "button", class: "btn", "data-agent-add": "1", onclick: () => agentEdit(null)}, S("agent_add"))));
  clearTimeout(loadCards.timer);
  if (trial.running) loadCards.timer = setTimeout(watchTrial, 1500, trial.id);
}

// While a trial runs only its line changes: the list is not drawn anew under the user's focus.
async function watchTrial(id) {
  if (state.tab !== "setup") return;
  const row = cardRowOf(id), line = row && row.querySelector("[data-card-line]");
  const trial = await api("GET", "/api/cards/trial").catch(() => null);
  if (line && line.isConnected && trial && trial.running && trial.id === id) {
    const text = (trial.lines || []).at(-1) || S("card_trying");
    if (line.textContent !== text) line.textContent = text;
    clearTimeout(loadCards.timer);
    loadCards.timer = setTimeout(watchTrial, 1500, id);
    return;
  }
  const held = row && row.contains(document.activeElement);
  await loadCards();
  agentsChanged();
  if (held) { const button = $("button", cardRowOf(id) || document.createElement("p")); if (button) button.focus(); }
}

// The pickers list an agent after its trial, and the chat knows by it what the agent may do with a folder.
function agentsChanged() {
  api("GET", "/api/info").then((info) => { INFO = info; }).catch(() => {});
}

// trial: the trial of this card, running or ended; busy: some trial runs.
function cardRow(card, trial, busy) {
  const broken = card.broken, agent = card.kind === "agent";  // broken: its file cannot be read, it can only be removed
  const on = h("input", {type: "checkbox", checked: card.on, onchange: async () => {
    if (await act(on, () => api("PUT", `/api/cards/${card.id}/on`, {on: on.checked}))) { loadCards(); if (agent) agentsChanged(); } else on.checked = !on.checked;
  }});
  const remove = async () => {
    if (!(await askConfirm(S("connection_remove_title", {name: card.name}), [S(agent ? "agent_remove_text" : "card_remove_text")], S("remove"), true))) return;
    if (await act(null, () => api("DELETE", `/api/cards/${encodeURIComponent(card.id)}`, {}))) { loadCards(); if (agent) agentsChanged(); }
  };
  const running = trial && trial.running;
  return h("article", {class: "card box connection", "data-card": card.id},
    h("h3", {dir: "auto"}, card.name),
    broken ? null : h("div", {class: "row"}, agent ? null : h("span", {class: "chip"}, S(card.provides === "video.generate" ? "card_kind_video" : "card_kind_image")),
      h("span", {class: "small", "data-card-state": "1"}, cardState(card)), h("span", {class: "small muted mono card-command", dir: "ltr"}, agent ? card.command : card.connect.url || "")),
    card.problem && card.on ? h("p", {class: "small warn-text", dir: "auto"}, card.problem) : null,
    running ? h("div", {class: "row", role: "status"}, h("span", {class: "spinner", "aria-hidden": "true"}),
      h("span", {class: "small", dir: "auto", "data-card-line": "1"}, (trial.lines || []).at(-1) || S("card_trying")),
      h("button", {type: "button", class: "btn small danger", onclick: async (e) => { await act(e.currentTarget, () => api("POST", "/api/cards/trial/cancel")); loadCards(); }}, S("describe_stop"))) : null,
    trial && !running && (trial.error || trial.cancelled) ? h("p", {class: "small warn-text", role: "status", dir: "auto"}, trial.error || S("card_trial_stopped")) : null,
    broken ? null : h("label", {class: "check"}, on, h("span", {}, S("card_on"))),
    h("div", {class: "row"},
      broken || !card.on ? null : h("button", {type: "button", class: "btn small" + (card.trust === "verified" ? "" : " primary"), disabled: busy, "aria-label": `${S("card_try")}: ${card.name}`,
        onclick: (e) => cardTry(card, e.currentTarget)}, S("card_try")),
      broken ? null : h("button", {type: "button", class: "btn small", "aria-label": `${S("edit")}: ${card.name}`, onclick: () => (agent ? agentEdit(card) : cardEdit(card))}, S("edit")),
      h("button", {type: "button", class: "btn small danger", "aria-label": `${S("remove")}: ${card.name}`, onclick: remove}, S("remove"))));
}

// The trial starts by this click alone. When ComfyUI says that the workflow calls a paid service, or has nodes that are not its own, the user
// reads that first, and the yes is sent for that state only: the server asks again when it finds another one.
async function cardTry(card, button) {
  let allow = "";
  for (let round = 0; round < 3; round++) {
    const answer = await act(button, () => api("POST", `/api/cards/${card.id}/trial`, {allow}));
    if (!answer || answer.started) break;
    const ask = answer.ask, cloud = ask.runs === "cloud";
    const yes = await (ask.command ? askConfirm(S("card_trial_ask_title", {name: card.name}), [S("agent_trial_runs"),
      h("code", {class: "mono card-command", dir: "ltr"}, ask.line), S("agent_trial_rights"), S("agent_try_note")], S("agent_trial_go")) : askConfirm(S("card_trial_ask_title", {name: card.name}),
      [S(cloud ? "card_trial_cloud" : "card_trial_unknown", {nodes: cardNodes(cloud ? ask.cloud : ask.unknown)}), S("card_try_note")], S("card_trial_go")));
    if (!yes) return;
    allow = ask.command || ask.runs;
  }
  loadCards();
}

function cardEdit(card) {
  const name = h("input", {type: "text", id: "card-name", value: card.name, maxlength: 80, required: true, dir: "auto", autocomplete: "off"});
  const url = h("input", {type: "text", id: "card-url", value: card.connect.url || "", maxlength: 200, required: true, dir: "ltr", spellcheck: "false", autocomplete: "off", class: "mono"});
  projectDialog(card.name, S("save"), [projectField("card-name", S("workflow_name"), name), projectField("card-url", S("card_url"), url, S("card_url_note")),
    h("p", {class: "small muted"}, S("card_edit_note"))], async () => {
    await api("PUT", `/api/cards/${card.id}`, {name: name.value, url: url.value.trim()});
    loadCards();
  });
  name.focus();
}

// An agent: its name and its command. card: the one to change, or null for a new one.
function agentEdit(card) {
  const name = h("input", {type: "text", id: "card-name", value: card ? card.name : "", maxlength: 80, required: true, dir: "auto", autocomplete: "off"});
  const command = h("input", {type: "text", id: "agent-command", value: card ? card.command : "", maxlength: 4000, required: true, dir: "ltr", spellcheck: "false", autocapitalize: "off", autocomplete: "off", class: "mono"});
  projectDialog(card ? card.name : S("agent_add"), S(card ? "save" : "agent_add"), [projectField("card-name", S("workflow_name"), name),
    projectField("agent-command", S("agent_command"), command, S("agent_command_note")), h("p", {class: "small muted"}, S(card ? "agent_edit_note" : "agent_try_note"))], async () => {
    const values = {name: name.value.trim(), command: command.value.trim()};
    const saved = await (card ? api("PUT", `/api/cards/${card.id}`, values) : api("POST", "/api/cards", {kind: "agent", ...values}));
    if (!card) toast(S("agent_added", {name: saved.name}));
    loadCards();
    if (card) agentsChanged();
  });
  name.focus();
}

// Step 1: the name, the address and the file. Step 2 (cardCheck): what Mehteran found in it. kept: what step 1 had, after "Back".
function cardAdd(kept = {}) {
  const name = h("input", {type: "text", id: "card-name", value: kept.name || "", maxlength: 80, required: true, dir: "auto", autocomplete: "off"});
  const url = h("input", {type: "text", id: "card-url", value: kept.url || CARD_URL, maxlength: 200, required: true, dir: "ltr", spellcheck: "false", autocomplete: "off", class: "mono"});
  const file = h("input", {type: "file", id: "card-file", accept: ".json,application/json", required: !kept.workflow, "aria-describedby": "card-file-note"});
  projectDialog(S("card_add"), S("addon_next"), [h("p", {class: "small"}, S("cards_unknown_note")),
    projectField("card-name", S("workflow_name"), name), projectField("card-url", S("card_url"), url, S("card_url_note")),
    projectField("card-file", S("card_file"), file, S("card_file_how"))], async () => {
    let workflow = kept.workflow;
    const chosen = file.files[0];
    if (chosen) {
      try {
        if (chosen.size > CARD_FILE_KB * 1024) throw new Error("large");
        workflow = JSON.parse(await chosen.text());
      } catch { throw new Error(S("card_file_bad", {size: CARD_FILE_KB})); }
    }
    const now = {name: name.value.trim(), url: url.value.trim(), workflow};
    const found = await api("POST", "/api/cards/propose", {url: now.url, workflow});
    if (file.isConnected && $("#confirm-dialog").open) cardCheck(now, found);  // else the user closed it, and it may show another question
    return false;  // the window shows the next step
  });
  name.focus();
}

function cardCheck(now, found) {
  const places = found.places, look = found.look, video = found.provides === "video.generate";
  const label = (place) => `${place.title} · ${place.input}: “${place.value}”`;
  // unfound: Mehteran did not find the text of the description, so nothing is chosen for the user; the first of the list may be the negative one.
  const several = (found.inputs.prompt || []).length > 1, unfound = !(found.inputs.prompt || []).length;
  const prompt = h("select", {id: "card-prompt", required: unfound, "aria-describedby": unfound ? "card-prompt-unfound" : null},
    several ? h("option", {value: "all"}, S("card_prompt_all", {count: found.inputs.prompt.length})) : null,
    unfound ? h("option", {value: "", selected: true}, S("card_prompt_choose")) : null,
    places.texts.map((place, n) => h("option", {value: String(n), selected: !several && !unfound && n === 0}, label(place))));
  const first = (key) => (places[key] || [])[0];
  const said = look.problem ? [h("p", {class: "small warn-text", dir: "auto"}, look.problem), h("p", {class: "small"}, S("card_look_later"))]
    : [look.missing.length ? h("p", {class: "small warn-text"}, S("card_look_missing", {nodes: cardNodes(look.missing)})) : null,
      look.cloud.length ? h("p", {class: "small warn-text"}, S("card_look_cloud", {nodes: cardNodes(look.cloud)})) : null,
      look.unknown.length ? h("p", {class: "small warn-text"}, S("card_look_unknown", {nodes: cardNodes(look.unknown)})) : null,
      look.runs === "local" ? h("p", {class: "small"}, "✓ " + S("card_look_local", {version: look.version})) : null];
  const back = h("button", {type: "button", class: "btn", onclick: () => cardAdd(now)}, S("preview_back"));
  projectDialog(now.name, S("card_add"), [
    h("div", {class: "row"}, h("span", {class: "chip"}, S(video ? "card_kind_video" : "card_kind_image")), h("span", {class: "small muted mono", dir: "ltr"}, now.url)),
    places.texts.length ? projectField("card-prompt", S("card_prompt_place"), prompt) : h("p", {class: "warn-text"}, S("card_prompt_none")),
    unfound && places.texts.length ? h("p", {class: "small warn-text", id: "card-prompt-unfound"}, S("card_prompt_unfound")) : null,
    h("p", {class: "small"}, first("width") ? S("card_size_found", {width: first("width").value, height: first("height").value}) : S("card_size_none")),
    first("seed") ? null : h("p", {class: "small"}, S("card_seed_none")),
    first("picture") ? h("p", {class: "small"}, S("card_picture_found", {value: first("picture").value})) : null,
    (found.missing || []).includes("picture") ? h("p", {class: "small warn-text", "data-card-picture": "fixed"}, S("card_picture_fixed")) : null,
    h("div", {class: "stack", "data-card-look": look.problem ? "problem" : look.runs}, said)], async () => {
    if (!places.texts.length) throw new Error(S("card_prompt_none"));
    if (prompt.value === "") throw new Error(S("card_prompt_unfound"));
    const chosen = prompt.value === "all" ? null : places.texts[Number(prompt.value)];
    const inputs = {...found.inputs, ...(chosen ? {prompt: [[chosen.node, chosen.input]]} : {})};
    const added = await api("POST", "/api/cards", {name: now.name, url: now.url, workflow: now.workflow, provides: found.provides, inputs});
    toast(S("card_added", {name: added.name}));
    loadCards();
  }, back);
  prompt.focus();
}

// The cards that a step can name (the editor's choice of a source or of a video model): those that are on and can be read.
async function cardChoices(provides) {
  return (await api("GET", "/api/cards")).cards.filter((card) => card.provides === provides && card.on && !card.problem);
}
