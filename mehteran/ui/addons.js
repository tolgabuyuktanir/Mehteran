"use strict";

// Skills, plugins and connections in one place (addons.py): the search in Setup, the card under a reply that offers one, gives the draft of
// a skill or removes one, an install command that the user writes into the message field, and the window of a sign-in (mcp_signin.py).

// Opens what a card or a command names. body: {id}, {source} or {command}. done(): it is there now. Gives false when a command is none.
async function addonOpen(body, done) {
  const found = await api("POST", "/api/addon-look", body);
  if (found.plugin) pluginShow(found.plugin, done);
  else if (found.skills) skillPick(found.skills, done);
  else if (found.server) connectionDialog(null, done, found.server);
  else if (found.service) {
    const entry = (await api("GET", "/api/connections")).catalogue.find((e) => e.id === found.service);
    if (entry) connectionDialog(entry, done);
  } else return false;
  return true;
}

const addonKind = (kind) => ({plugin: S("addon_plugin"), skill: S("addon_skill"), connection: S("addon_connection")})[kind];
const addonBy = (by) => (by ? h("p", {class: "small muted plugin-where"}, S("addon_by", {name: by})) : null);

// "Add" in Setup: one search for all of them, and the same field takes an address, an install command or the JSON of a server.
const ADDON_SOURCE = /:\/\/|^\s*\{|^\s*[\w.-]+\/[\w.-]+\s*$|^\s*(?:uvx|docker|node|python3?|deno|bun)\s+\S/;
const ADDON_EXAMPLES = ["Notion", "GitHub", "Excel", "PDF", "Postgres"];

// The local tools (setup.js) whose title, name or text has a word of the search: a user looks for "graphify" or "scan" here too.
function addonTools(tools, words) {
  const fold = (text) => text.toLocaleLowerCase("en").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ı/g, "i");
  const asked = fold(words).split(/[^\p{L}\p{N}]+/u).filter((word) => word.length > 2);
  return tools.filter((tool) => TOOL_TEXT[tool.id]).map((tool) => {
    const text = TOOL_TEXT[tool.id], name = text.title || S(tool.id + "_title"), title = text.use ? S(text.use) : name;
    const has = (where) => asked.filter((word) => fold(where).includes(word)).length;
    return {tool, title, name, about: S(text.about), points: 2 * has(`${title} ${name}`) + has(S(text.about))};
  }).filter((found) => found.points >= Math.min(2, asked.length)).sort((a, b) => b.points - a.points).slice(0, 3);
}

function loadAddons() {
  const box = $("#addons");
  if (box.children.length && box.dataset.lang === LANG) return;  // the results stay while the user looks at another part
  box.dataset.lang = LANG;
  const input = h("input", {type: "search", id: "addon-words", autocomplete: "off", spellcheck: "false", maxlength: 4000, dir: "auto"});
  const button = h("button", {type: "submit", class: "btn primary"}, S("addon_search"));
  const status = h("p", {class: "small muted", role: "status"}), results = h("div", {class: "stack"});
  let turn = 0;
  const run = async () => {
    const text = input.value.trim(), mine = ++turn;
    if (!text) return;
    status.textContent = S("plugin_looking");
    fill(results);
    await act(button, async () => {
      if (ADDON_COMMAND.test(text) || ADDON_SOURCE.test(text)) return addonOpen({source: text});
      const [found, local] = await Promise.all([api("POST", "/api/addon-find", {words: text}), api("GET", "/api/local-tools")]);
      if (mine === turn) fill(results, addonResults({...found, tools: addonTools(local.tools, text)}, run));
    });
    if (mine === turn) status.textContent = "";
  };
  fill(box, h("p", {class: "muted"}, S("addon_intro")),
    h("form", {class: "row addon-search", onsubmit: (e) => { e.preventDefault(); run(); }}, h("label", {class: "visually-hidden", for: "addon-words"}, S("addon_field")), input, button),
    h("div", {class: "row"}, h("span", {class: "small muted"}, S("addon_examples")), ADDON_EXAMPLES.map((word) =>
      h("button", {type: "button", class: "btn small", onclick: () => { input.value = word; run(); }}, word))), status, results);
}

function addonResults(found, again) {
  const card = (e) => {
    const look = async (event) => {
      const button = event.currentTarget;
      button.textContent = S("plugin_looking");
      await act(button, () => addonOpen({id: e.id}, again));
      button.textContent = S("skill_look");
    };
    return h("article", {class: "rec-card", "data-addon": e.id}, h("h3", {dir: "auto"}, e.title, " ", h("span", {class: "chip"}, addonKind(e.kind))),
      h("div", {}, addonBy(e.by), e.list ? h("p", {class: "small muted"}, S("plugin_listed", {source: e.list})) : null, h("p", {class: "small muted", dir: "auto"}, e.id.startsWith("connection/") ? connectionText(e.id.slice(11)) : e.description)),
      e.installed ? h("span", {class: "small btn-place"}, "✓ " + S("addon_there"))
        : h("button", {type: "button", class: "btn small", "aria-label": `${S("skill_look")}: ${e.title}`, onclick: look}, S("skill_look")));
  };
  const toolCard = ({tool, title, name, about}) => h("article", {class: "rec-card", "data-addon": "tool/" + tool.id},
    h("h3", {dir: "auto"}, title, " ", h("span", {class: "chip"}, S("local_title"))),
    h("div", {}, name === title ? null : h("p", {class: "small muted"}, name), h("p", {class: "small muted"}, about)),
    tool.installed ? h("span", {class: "small btn-place"}, "✓ " + S("installed"))
      : h("button", {type: "button", class: "btn small", "aria-label": `${S("install")}: ${title}`, onclick: async (e) => {
        if (await installLocalTool(tool, e.currentTarget)) go("setup/tools");  // the progress is there
      }}, S("install")));
  if (!found.found.length && !found.published.length && !found.tools.length) return h("p", {role: "status"}, found.problem || S("addon_none"));
  return [found.found.length || found.tools.length ? h("div", {class: "rec-grid"}, found.tools.map(toolCard), found.found.map(card)) : null,
    found.published.length ? [h("h3", {}, S("addon_registry")), h("p", {class: "small muted"}, S("addon_registry_note")), h("div", {class: "rec-grid"}, found.published.map(card))] : null,
    found.problem ? h("p", {class: "small warn-text"}, found.problem) : null];
}

// The first words of an install command of a command-line tool; addons.command() reads the rest.
const ADDON_COMMAND = /^\s*(?:[$>]\s+)?(?:\/plugins?|\/mcp|claude|codex|agy|gemini|npx|bunx|pnpm)\s+\S/;

function chatAddonOffer(offer) {
  const main = h("div", {}), body = offer.id ? {id: offer.id} : {source: offer.source};
  const card = chatOfferCard("plug", S("addon_offer"), main);
  card.hidden = true;
  const ready = () => { fill(main.lastChild, h("p", {class: "small", role: "status"}, "✓ " + S("addon_ready"))); chatLoadList(); };
  api("POST", "/api/addon-card", body).then((found) => {
    const look = async (e) => {
      const button = e.currentTarget, text = button.textContent;
      button.textContent = S("plugin_looking");
      await act(button, () => addonOpen(body, ready));
      button.textContent = text;
    };
    fill(main, found.title ? h("p", {class: "chat-offer-title", dir: "auto"}, found.title) : null, h("div", {class: "row"}, h("span", {class: "chip"}, addonKind(found.kind))), addonBy(found.by),
      found.service ? h("p", {class: "small"}, connectionText(found.service)) : found.description ? h("p", {class: "small", dir: "auto"}, found.description) : null,
      found.where ? h("p", {class: "mono small muted plugin-where", dir: "ltr"}, found.where) : null,
      h("div", {class: "row"}, found.installed ? h("span", {class: "small"}, "✓ " + S("addon_ready"))
        : h("button", {type: "button", class: "btn small primary", onclick: look}, S("skill_look"))));
    card.hidden = false;
    chatFollow();
  }).catch(() => card.remove());
  return card;
}

// A model names one that the user wants to remove.
function chatRemoveOffer(offer) {
  const main = h("div", {}), card = chatOfferCard("trash", S("addon_remove"), main);
  card.hidden = true;
  const gone = () => fill(main, h("p", {class: "small", role: "status"}, "✓ " + S("addon_removed")));
  api("POST", "/api/addon-card", {what: offer.what, id: offer.id}).then(({there}) => {
    const remove = async (e) => {
      const button = e.currentTarget;
      if (!(await askConfirm(S("connection_remove_title", {name: there.title}), [S({plugin: "plugin_remove_text", skill: "skill_remove_text", connection: "connection_remove_text"}[offer.what])], S("remove"), true))) return;
      if (await act(button, () => api("DELETE", `/api/${offer.what}s/${offer.id}`, {}))) { gone(); chatLoadList(); }
    };
    if (there) fill(main, h("p", {class: "chat-offer-title", dir: "auto"}, there.title), h("div", {class: "row"}, h("span", {class: "chip"}, addonKind(offer.what)),
      h("button", {type: "button", class: "btn small danger", onclick: remove}, S("remove"))));
    else gone();
    card.hidden = false;
    chatFollow();
  }).catch(() => card.remove());
  return card;
}

// The draft of a skill that a model wrote: the user reads it, changes it and saves it.
function chatSkillOffer(draft) {
  const row = h("div", {class: "row"}), same = (chat.skills || []).some((s) => s.name === draft.name && s.description === draft.description);
  const saved = () => fill(row, h("span", {class: "small", role: "status"}, "✓ " + S("skill_saved")));
  const open = async (e) => {
    const list = await act(e.currentTarget, () => api("GET", "/api/skills"));
    if (list) skillWrite(list.skills.find((s) => s.name === draft.name && s.own) || null, draft, () => { saved(); chatLoadList(); });
  };
  if (same) saved(); else fill(row, h("button", {type: "button", class: "btn small primary", onclick: open}, S("skill_draft_open")));
  return chatOfferCard("skill", S("skill_draft"), h("p", {class: "chat-offer-title mono", dir: "ltr"}, draft.name), h("p", {class: "small", dir: "auto"}, draft.description), row);
}

// A sign-in in the browser. body: what /api/signin takes. Gives what the sign-in made, or null when the user left the window.
async function connectionSignIn(name, body) {
  const flow = await api("POST", "/api/signin", body);
  const status = h("p", {class: "small", role: "status", "data-signin": flow.id});
  const dialog = projectDialog(S("signin_title", {name}), S("signin_open"), [h("p", {}, S("signin_about", {name})),
    h("p", {class: "mono small muted plugin-where", dir: "ltr"}, new URL(flow.url).origin), status], async () => {
    window.open(flow.url, "_blank", "noopener,noreferrer");
    status.textContent = S("signin_waiting");
    return false;
  });
  while (dialog.open && status.isConnected) {
    await new Promise((resolve) => setTimeout(resolve, 1000));
    const now = await api("GET", `/api/signin/${flow.id}`).catch(() => ({state: "waiting"}));  // Mehteran is asked again
    if (now.state === "done") return now.result;
    if (now.state === "failed") throw new Error(now.error);
  }
  api("DELETE", `/api/signin/${flow.id}`, {}).catch(() => {});
  return null;
}
