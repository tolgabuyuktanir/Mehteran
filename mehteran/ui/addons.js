"use strict";

// Skills, plugins and connections in one place (addons.py): the search in Setup, the card under a reply that offers one, gives the draft of
// a skill or removes one, an install command that the user writes into the message field, and the window of a sign-in (mcp_signin.py).

// Opens what a card or a command names. body: {id}, {source} or {command}. done(): it is there now. Gives false when a command is none.
async function addonOpen(body, done) {
  const found = await api("POST", "/api/addon-look", body);
  if (found.plugin) pluginShow(found.plugin, done);
  else if (found.skills) skillPick(found.skills, done);
  else if (found.server) connectionDialog(null, done, found.server);
  else if (found.hook) hookWrite(null, found.hook, done);  // hooks.js: saved, then allowed
  else if (found.service) {
    const entry = (await api("GET", "/api/connections")).catalogue.find((e) => e.id === found.service);
    if (entry) connectionDialog(entry, done);
  } else return false;
  return true;
}

const addonKind = (kind) => ({plugin: S("addon_plugin"), skill: S("addon_skill"), connection: S("addon_connection"), hook: S("addon_hook")})[kind];
// A ready hook of Mehteran (addons.LIBRARY) has its texts in the language of the page; the others keep those of their list.
const addonHookKey = (id) => (/^mehteran-hooks\//.test(id) ? "hook_example_" + id.slice(15).replace(/-/g, "_") : "");
const addonTitle = (id, title) => (addonHookKey(id) ? S(addonHookKey(id)) : title);
const addonAbout = (id, about) => (addonHookKey(id) ? S(addonHookKey(id) + "_about") : about);
// Opens "Add" in Setup for one kind: "skill", "plugin" or "hook".
const addonFind = (kind) => { state.addonAsk = {kind}; state.setupNavUsed = true; go("setup/add"); };
const addonBy = (by) => (by ? h("p", {class: "small muted plugin-where"}, S("addon_by", {name: by})) : null);

// "Add" in Setup: one list (catalog.py) with a search, by kind and by group, page by page. The search field also takes an address, an install
// command or the JSON of a server.
const ADDON_SOURCE = /:\/\/|^\s*\{|^\s*[\w.-]+\/[\w.-]+\s*$|^\s*(?:uvx|docker|node|python3?|deno|bun)\s+\S/;
const ADDON_KINDS = [["all", "all"], ["connection", "connections_title"], ["plugin", "plugins_title"], ["skill", "skills_title"], ["hook", "hooks_title"], ["tool", "local_title"]];
// The local tools of each group (setup.js TOOL_TEXT); those of the others are chosen in catalog.py GROUPS.
const ADDON_GROUPS = {code: ["code-map", "codex-acp", "programs", "python"], documents: ["ocr", "typst", "pandoc", "qpdf"], data: ["python"], design: ["image"], communication: ["speech"]};

// The local tools of a group whose title, name or text has the words of the search; without words all of them.
function addonTools(tools, words, group) {
  const fold = (text) => text.toLocaleLowerCase("en").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ı/g, "i");
  const asked = fold(words).split(/[^\p{L}\p{N}]+/u).filter((word) => word.length > 2);
  return tools.filter((tool) => TOOL_TEXT[tool.id] && (!group || ADDON_GROUPS[group].includes(tool.id))).map((tool) => {
    const text = TOOL_TEXT[tool.id], name = text.title || S(tool.id + "_title"), title = text.use ? S(text.use) : name;
    const has = (where) => asked.filter((word) => fold(where).includes(word)).length;
    return {tool, title, name, about: S(text.about), points: 2 * has(`${title} ${name}`) + has(S(text.about))};
  }).filter((found) => !words || found.points >= Math.max(1, Math.min(2, asked.length))).sort((a, b) => b.points - a.points);
}

// The same search on Setup's overview: words or a group open the list, an address or a command its window.
function drawSetupFind() {
  const box = $("#setup-find");
  if (box.children.length && box.dataset.lang === LANG) return;
  box.dataset.lang = LANG;
  const open = (ask) => { state.addonAsk = ask; state.setupNavUsed = true; go("setup/add"); };
  const input = addonInput("setup-find-words"), button = h("button", {type: "submit", class: "btn primary"}, S("addon_search"));
  const search = () => act(button, async () => {
    const text = input.value.trim();
    if (ADDON_COMMAND.test(text) || ADDON_SOURCE.test(text)) return addonOpen({source: text});
    input.value = "";
    open({words: text.slice(0, 300)});
  });
  fill(box, h("label", {for: "setup-find-words"}, S("addon_field")),
    h("form", {class: "row addon-search", role: "search", onsubmit: (e) => { e.preventDefault(); search(); }}, input, button),
    h("div", {class: "row", role: "group", "aria-label": S("addon_groups")}, h("button", {type: "button", class: "btn small", onclick: () => open({})}, S("all")),
      Object.keys(ADDON_GROUPS).map((id) => h("button", {type: "button", class: "btn small", onclick: () => open({group: id})}, S("addon_group_" + id)))),
    h("p", {class: "small muted"}, S("addon_intro")));
}

// Under it: what can be added at once, from the lists on this computer (the catalogue of the connections, the local tools).
function drawSetupList() {
  const data = state.connectionData;
  if (!data || state.setupPart) return;
  const items = data.catalogue.map((e) => ({id: "connection/" + e.id, kind: "connection", title: e.name, installed: data.connections.some((c) => c.id === e.id)}));
  fill($("#setup-list"), h("h3", {}, S("connections_title")), addonResults({tools: [], items}, loadConnections),
    state.localTools ? [h("h3", {}, S("local_title")), addonResults({tools: addonTools(state.localTools, "", ""), items: []})] : null);
}

const addonInput = (id) => h("input", {type: "search", id, autocomplete: "off", spellcheck: "false", maxlength: 4000, dir: "auto", placeholder: S("addon_placeholder")});

function loadAddons() {
  const box = $("#addons");
  if (state.setupPart !== "add") return;  // the lists are downloaded for who looks at them
  const ask = state.addonAsk;  // from the overview: {words, group}; from the parts of skills, plugins and hooks: {kind}
  if (!ask && box.children.length && box.dataset.lang === LANG) return;  // the page stays while the user looks at another part
  state.addonAsk = null;
  box.dataset.lang = LANG;
  let {kind = "all", group = "", words = ""} = ask || {}, trail = [""], turn = 0;  // trail: where each page up to this one starts
  const input = addonInput("addon-words");
  input.value = words;
  const button = h("button", {type: "submit", class: "btn primary"}, S("addon_search"));
  const status = h("p", {class: "small muted", role: "status"}), results = h("div", {class: "stack", id: "addon-results"});
  const kinds = h("div", {class: "setup-seg", role: "group", "aria-label": S("addon_kinds")}), groups = h("div", {class: "row", role: "group", "aria-label": S("addon_groups")});
  const choice = (on, label, run, cls) => h("button", {type: "button", class: cls, "aria-pressed": String(on), onclick: run}, label);
  const drawChoices = () => {
    fill(kinds, ADDON_KINDS.map(([id, label]) => choice(kind === id, S(label), () => { kind = id; start(); })));
    fill(groups, Object.keys(ADDON_GROUPS).map((id) => choice(group === id, S("addon_group_" + id), () => { group = group === id ? "" : id; start(); }, "btn small addon-group")));
  };
  const load = async () => {
    const mine = ++turn;
    status.textContent = S("plugin_looking");
    results.setAttribute("aria-busy", "true");
    try {
      const first = trail.length === 1, wanted = kind === "tool" || first && (words || group);
      const [found, local] = await Promise.all([kind === "tool" ? {items: [], number: 1, pages: 1, next: "", problem: ""} : api("POST", "/api/addon-list", {kind, group, words, at: trail.at(-1)}),
        wanted && ["all", "tool"].includes(kind) ? api("GET", "/api/local-tools") : {tools: []}]);
      if (mine !== turn) return;
      const tools = addonTools(local.tools, words, group);
      fill(results, addonResults({...found, tools: kind === "tool" ? tools : tools.slice(0, 3)}, load), addonPager(found, trail.length > 1, (step) => {
        if (step > 0) trail.push(found.next); else trail.pop();
        load().then(() => { input.scrollIntoView({block: "nearest"}); status.focus({preventScroll: true}); });
      }));
      status.textContent = "";
    } catch (err) {
      if (mine === turn) { status.textContent = ""; fill(results, problemsBox(err), h("button", {type: "button", class: "btn", onclick: load}, S("retry"))); }
    } finally { if (mine === turn) results.removeAttribute("aria-busy"); }
  };
  const pressed = (el) => [...el.children].indexOf(document.activeElement);
  function start() {
    const at = [kinds, groups].map(pressed);
    trail = [""];
    drawChoices();
    [kinds, groups].forEach((el, i) => { if (at[i] >= 0) el.children[at[i]].focus(); });  // the buttons are new
    return load();
  }
  const search = () => act(button, async () => {
    const text = input.value.trim();
    if (ADDON_COMMAND.test(text) || ADDON_SOURCE.test(text)) return addonOpen({source: text});
    words = text.slice(0, 300);
    await start();
  });
  input.addEventListener("search", () => { if (!input.value && words) search(); });  // the "×" of the field
  status.tabIndex = -1;
  fill(box, h("p", {class: "muted"}, S("addon_intro")),
    h("form", {class: "row addon-search", onsubmit: (e) => { e.preventDefault(); search(); }}, h("label", {class: "visually-hidden", for: "addon-words"}, S("addon_field")), input, button),
    kinds, groups, status, results);
  start();
}

function addonPager(found, back, turnPage) {
  if (!back && !found.next) return null;
  return h("nav", {class: "row addon-pager", "aria-label": S("addon_pages")},
    h("button", {type: "button", class: "btn small", disabled: !back, onclick: () => turnPage(-1)}, S("addon_previous")),
    h("span", {class: "small muted"}, found.pages ? S("addon_page_of", {number: found.number, pages: found.pages}) : S("addon_page", {number: found.number})),
    h("button", {type: "button", class: "btn small", disabled: !found.next, onclick: () => turnPage(1)}, S("addon_next")));
}

function addonResults(found, again) {
  const card = (e) => {
    const about = e.id.startsWith("connection/") ? connectionText(e.id.slice(11)) : addonAbout(e.id, e.description), title = addonTitle(e.id, e.title);
    const look = async (event) => {
      const button = event.currentTarget;
      button.textContent = S("plugin_looking");
      await act(button, () => addonOpen({id: e.id}, again));
      button.textContent = S("skill_look");
    };
    return h("article", {class: "rec-card", "data-addon": e.id}, kindTile(e.kind + "s"), h("h3", {dir: "auto"}, title, " ", h("span", {class: "chip"}, addonKind(e.kind))),
      h("div", {}, addonBy(e.by), e.list ? h("p", {class: "small muted"}, S("plugin_listed", {source: e.list})) : null, h("p", {class: "small muted addon-about", dir: "auto", title: about}, about)),
      e.installed ? h("span", {class: "badge good btn-place"}, S("addon_there"))
        : h("button", {type: "button", class: "btn small", "aria-label": `${S("skill_look")}: ${title}`, onclick: look}, S("skill_look")));
  };
  const toolCard = ({tool, title, name, about}) => h("article", {class: "rec-card", "data-addon": "tool/" + tool.id}, toolTile(tool.id),  // setup.js
    h("h3", {dir: "auto"}, title, " ", h("span", {class: "chip"}, S("local_title"))),
    h("div", {}, name === title ? null : h("p", {class: "small muted"}, name), h("p", {class: "small muted addon-about", title: about}, about)),
    tool.installed ? h("span", {class: "badge good btn-place"}, S("installed"))
      : h("button", {type: "button", class: "btn small", "aria-label": `${S("install")}: ${title}`, onclick: async (e) => {
        if (await installLocalTool(tool, e.currentTarget)) go("setup/tools");  // the progress is there
      }}, S("install")));
  const published = found.items.filter((e) => e.id.startsWith("registry/")), own = found.items.filter((e) => !published.includes(e));
  const problem = found.problem ? h("p", {class: "small warn-text"}, found.problem) : null;
  if (!found.items.length && !found.tools.length) return problem || h("p", {role: "status"}, S("addon_none"));
  return [own.length || found.tools.length ? h("div", {class: "rec-grid"}, found.tools.map(toolCard), own.map(card)) : null,
    published.length ? [h("h3", {}, S("addon_registry")), h("p", {class: "small muted"}, S("addon_registry_note")), h("div", {class: "rec-grid"}, published.map(card))] : null, problem];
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
    fill(main, found.title ? h("p", {class: "chat-offer-title", dir: "auto"}, addonTitle(offer.id || "", found.title)) : null, h("div", {class: "row"}, h("span", {class: "chip"}, addonKind(found.kind))), addonBy(found.by),
      found.service ? h("p", {class: "small"}, connectionText(found.service)) : found.description ? h("p", {class: "small", dir: "auto"}, addonAbout(offer.id || "", found.description)) : null,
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
      if (!(await askConfirm(S("connection_remove_title", {name: there.title}), [S({plugin: "plugin_remove_text", skill: "skill_remove_text", connection: "connection_remove_text", hook: "hook_remove_text"}[offer.what])], S("remove"), true))) return;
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
  const row = h("div", {class: "row chat-skill-draft"});
  const saved = () => fill(row, h("span", {class: "small", role: "status"}, "✓ " + S("skill_saved")));
  const open = async (e) => {
    const list = await act(e.currentTarget, () => api("GET", "/api/skills"));
    if (list) skillWrite(list.skills.find((s) => s.name === draft.name && s.own) || null, draft, () => { saved(); chatLoadList(); });
  };
  fill(row, h("button", {type: "button", class: "btn small primary", onclick: open}, S("skill_draft_open")));
  row.look = () => { if ((chat.skills || []).some((s) => s.name === draft.name && s.description === draft.description)) saved(); };
  row.look();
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
