"use strict";

// The plugins (plugins.py): skills and connections that belong together, installed once for every model. Their part of the
// Setup page, the window of a directory, and the window that shows what a plugin has before it is installed.

const pluginErrors = {};  // "plugin/server" -> why it was not connected the last time

async function loadPlugins() {
  const box = $("#plugins");
  if (!box.children.length) fill(box, h("p", {class: "muted"}, S("loading")));
  let data;
  try { data = await api("GET", "/api/plugins"); }
  catch (err) { return fill(box, problemsBox(err), h("button", {type: "button", class: "btn", onclick: loadPlugins}, S("retry"))); }
  const card = (id, title, about, run) => h("article", {class: "rec-card", "data-plugin-from": id}, h("h3", {}, title), h("p", {class: "small muted"}, about),
    h("button", {type: "button", class: "btn small", "aria-label": `${S("skill_look")}: ${title}`, onclick: run}, S("skill_look")));
  setupStatus("plugins", data.plugins.length ? S("plugins_count", {count: data.plugins.length}) : S("connections_none"), false, data.plugins.length);
  fill(box, h("p", {class: "muted"}, S("plugins_intro")),
    data.plugins.length ? h("div", {class: "stack"}, data.plugins.map(pluginCard)) : null,
    h("div", {class: "rec-grid"}, card("library", S("plugin_library"), S("library_about"), (e) => pluginLook(e.currentTarget, data.library)),
      h("article", {class: "rec-card", "data-plugin-from": "find"}, h("h3", {}, S("addon_find")), h("p", {class: "small muted"}, S("addon_find_about")),
        h("button", {type: "button", class: "btn small", onclick: () => addonFind("plugin")}, S("addon_search"))),
      card("directory", S("plugin_directory"), S("plugin_directory_about"), (e) => pluginLook(e.currentTarget, data.directory)),
      card("codex", S("plugin_directory_codex"), S("plugin_directory_codex_about"), (e) => pluginLook(e.currentTarget, data.codex_directory)),
      card("github", "GitHub", S("plugin_github_about"), () => pluginFrom("github")),
      card("folder", S("skill_folder"), S("plugin_folder_about"), () => pluginFrom("folder"))));
}

// What a change of a plugin also changes.
function pluginsChanged(done) {
  if (done) done();
  if (state.tab === "setup") { loadPlugins(); loadSkills(); loadConnections(); loadHooks(); }
}

function pluginShow(found, done) { if (found.directory) pluginDirectory(found, done); else pluginPick(found, done); }

async function pluginLook(button, source) {
  const label = button.textContent;
  button.textContent = S("plugin_looking");
  const found = await act(button, () => api("POST", "/api/plugin-find", {source}));
  button.textContent = label;
  if (found) pluginShow(found);
}

function pluginFrom(kind) {
  const status = h("p", {class: "small muted", role: "status"});
  const field = kind === "github" ? h("input", {type: "text", id: "plugin-source", required: true, maxlength: 2000, dir: "ltr", autocomplete: "off", spellcheck: "false",
    placeholder: "https://github.com/owner/repository"}) : folderField("plugin-source");
  projectDialog(kind === "github" ? "GitHub" : S("skill_folder"), S("skill_look"),
    [projectField("plugin-source", S(kind === "github" ? "skill_address" : "chat_folder"), field), status], async () => {
      if (!field.value.trim()) return false;
      status.textContent = S("plugin_looking");
      try { pluginShow(await api("POST", "/api/plugin-find", {source: field.value.trim()})); }
      finally { status.textContent = ""; }
      return false;
    });
  field.focus();
}

// A list of plugins with a search; one is chosen and read next.
function pluginDirectory(found, done) {
  const all = found.directory.plugins, most = 60;
  const search = h("input", {type: "search", id: "plugin-search", autocomplete: "off", maxlength: 100, dir: "auto", oninput: () => draw()});
  const count = h("p", {class: "small muted", role: "status"}), list = h("div", {class: "stack plugin-list"});
  const draw = () => {
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const fits = all.filter((p) => { const text = `${p.title} ${p.category} ${p.description}`.toLowerCase(); return words.every((w) => text.includes(w)); });
    const named = (p) => words.some((w) => p.title.toLowerCase().includes(w));
    const shown = [...fits.filter(named), ...fits.filter((p) => !named(p))].slice(0, most);
    count.textContent = S("plugin_shown", {shown: shown.length, count: fits.length});
    fill(list, shown.map((p, i) => h("label", {class: "plugin-row", "data-listed": p.title}, h("input", {type: "radio", name: "plugin", value: p.index, required: i === 0}),
      h("span", {}, h("b", {dir: "auto"}, p.title), p.category ? h("span", {class: "chip"}, p.category) : null, h("span", {class: "small", dir: "auto"}, p.description)))));
  };
  draw();
  projectDialog(found.directory.title, S("skill_look"), [h("p", {class: "mono small muted", dir: "ltr"}, found.directory.source),
    projectField("plugin-search", S("plugin_search"), search), count, list], async () => {
    const one = $("input[name=plugin]:checked", list);
    if (!one) return false;
    count.textContent = S("plugin_looking");
    try { pluginPick(await api("POST", "/api/plugin-pick", {token: found.token, index: Number(one.value)}), done); }
    catch (err) { draw(); throw err; }
    return false;
  });
  search.focus();
}

const pluginWhere = (s) => [h("p", {class: "mono small muted plugin-where", dir: "ltr"}, s.where), s.sets.map((line) => h("p", {class: "mono small muted plugin-where", dir: "ltr"}, line)), s.program ? h("div", {class: "row"}, h("span", {class: "chip"}, S("plugin_program"))) : null];

// The values that a server needs, and a token for one with an address. read(): {values, key}.
function pluginFields(s, prefix) {
  const field = (id, label, note, more) => {
    const input = h("input", {id, autocomplete: "off", spellcheck: "false", maxlength: 4000, dir: "ltr", ...more});
    return {input, el: projectField(id, label, input, note)};
  };
  const needs = s.needs.map((n, i) => ({key: n.key, ...field(`${prefix}-${i}`, n.required ? n.title : `${n.title} (${S("plugin_optional")})`, n.about || null,
    {type: n.secret ? "password" : "text", placeholder: n.default || null})}));
  const token = s.program || s.needs.some((n) => n.secret) ? null : field(`${prefix}-token`, S("connection_token_optional"), null, {type: "password"});
  return {els: [...needs.map((n) => n.el), token ? token.el : null],
    read: () => ({values: Object.fromEntries(needs.map((n) => [n.key, n.input.value])), key: token ? token.input.value : ""})};
}

async function pluginConnect(plugin, server, given, status) {
  const at = `${plugin.id}/${server.name}`;
  delete pluginErrors[at];
  try {
    await withPrograms(status, () => api("POST", `/api/plugins/${plugin.id}/connect`, {server: server.name, ...given})).catch(async (err) => {
      if (err.status !== 401) throw err;
      if (!(await connectionSignIn(server.name, {plugin: plugin.id, server: server.name, values: given.values}))) throw err;
    });
  } catch (err) { pluginErrors[at] = err.message; throw err; }
}

// The hooks of a plugin: when each runs, and its command. on: the plugin is installed, so each says whether it runs.
const pluginHooks = (p, on) => p.hooks.map((one) => h("div", {class: "plugin-server", "data-plugin-hook": one.id}, h("div", {class: "row"}, h("span", {class: "chip"}, hookWhen(one.when)),
  on ? h("span", {class: "small muted"}, one.enabled ? "✓ " + S("hook_runs") : S("hook_off")) : null), h("p", {class: "mono small muted plugin-where", dir: "ltr"}, one.command)));

// The files that a program of the plugin uses, each read when it is opened.
function pluginFiles(p, ask) {
  if (!p.files.length) return null;
  const read = async (file) => (await api("POST", "/api/plugin-file", {...ask, file})).text;
  return h("details", {}, h("summary", {class: "small"}, `${S("plugin_files")} (${p.files.length})`), p.files.map((file) => skillFile({name: p.title}, file, () => read(file))));
}

// What was found, before anything is kept: the user reads and chooses.
function pluginPick(found, done) {
  const p = found.plugin;
  const own = p.skills.map((s) => {
    const box = h("input", {type: "checkbox", value: s.key, checked: !s.problem, disabled: Boolean(s.problem)});
    const read = async (file) => (await api("POST", "/api/plugin-file", {token: found.token, skill: s.key, file})).text;
    return {box, el: h("article", {class: "card box connection", "data-found": s.name}, h("label", {class: "check"}, box, h("b", {class: "mono", dir: "ltr"}, s.name)),
      h("p", {class: "small", dir: "auto"}, s.description), h("div", {class: "row"}, skillChips(s)), s.problem ? h("p", {class: "small warn-text"}, s.problem) : null, skillText(s, s.text, read))};
  });
  const servers = p.servers.map((s, i) => {
    const free = !s.problem && !s.connected;
    const box = h("input", {type: "checkbox", value: s.name, checked: free, disabled: !free, onchange: () => { more.hidden = !box.checked; }});
    const fields = pluginFields(s, `plugin-${i}`), more = h("div", {class: "stack"}, free ? fields.els : null);
    return {server: s, box, fields, el: h("article", {class: "card box connection", "data-server": s.name}, h("label", {class: "check"}, box, h("b", {dir: "auto"}, s.name)), pluginWhere(s),
      s.connected ? h("p", {class: "small"}, "✓ " + S("plugin_connected", {name: s.connected})) : null, s.problem ? h("p", {class: "small warn-text"}, s.problem) : null, more)};
  });
  const status = h("p", {class: "small muted", role: "status"});
  projectDialog(p.title, S(p.exists ? "plugin_again" : "plugin_install"), [h("p", {dir: "auto"}, p.description),
    h("p", {class: "mono small muted plugin-where", dir: "ltr"}, [p.source, p.version].filter(Boolean).join(" · ")), p.listed && !p.source.startsWith(p.listed) ? h("p", {class: "small muted plugin-where"}, S("plugin_listed", {source: p.listed})) : null, addonBy(p.by),
    h("p", {class: "small"}, S("plugin_warn")),
    p.left ? h("p", {class: "small muted"}, S("plugin_left", {what: p.left})) : null,
    servers.length ? [h("h4", {}, S("connections_title")), h("div", {class: "stack"}, servers.map((s) => s.el))] : null,
    p.hooks.length ? [h("h4", {}, S("hooks_title")), h("p", {class: "small"}, S("plugin_hooks_note")), pluginHooks(p)] : null, pluginFiles(p, {token: found.token}),
    own.length ? [h("h4", {}, S("skills_title")), h("div", {class: "stack"}, own.map((s) => s.el))] : null, status], async () => {
    const chosen = own.filter((s) => s.box.checked).map((s) => s.box.value), wanted = servers.filter((s) => s.box.checked && !s.box.disabled);
    status.textContent = S("plugin_installing");
    try {
      const added = await api("POST", "/api/plugin-add", {token: found.token, skills: chosen});
      for (const one of wanted) {  // one after the other: a program may be downloaded the first time
        status.textContent = `${S("connection_connecting")} ${one.server.name}`;
        await pluginConnect(added, one.server, one.fields.read(), status).catch(() => {});  // its card says why, and tries again
      }
    } finally { status.textContent = ""; }
    toast(S("plugin_installed", {name: p.title}));
    pluginsChanged(done);
  });
}

function pluginCard(p) {
  const remove = async () => {
    if (!(await askConfirm(S("connection_remove_title", {name: p.title}), [S("plugin_remove_text")], S("remove"), true))) return;
    if (await act(null, () => api("DELETE", `/api/plugins/${p.id}`, {}))) pluginsChanged();
  };
  const connect = (s) => {
    const fields = pluginFields(s, "plugin-value"), status = h("p", {class: "small muted", role: "status"});
    projectDialog(`${p.title}: ${s.name}`, S("connection_add"), [pluginWhere(s), fields.els, status], async () => {
      status.textContent = S("connection_connecting");
      try { await pluginConnect(p, s, fields.read(), status); } finally { status.textContent = ""; }
      pluginsChanged();
    });
  };
  const server = (s) => {
    const why = pluginErrors[`${p.id}/${s.name}`];
    return h("div", {class: "plugin-server", "data-server": s.name}, h("span", {class: "row"}, h("b", {class: "small", dir: "auto"}, s.name),
      h("span", {class: "small muted"}, s.connected ? "✓ " + S("plugin_connected", {name: s.connected}) : s.problem || S("plugin_not_connected")),
      s.connected || s.problem ? null : h("button", {type: "button", class: "btn small", "aria-label": `${S("connection_add")}: ${s.name}`, onclick: () => connect(s)}, S("connection_add"))),
    why && !s.connected ? h("p", {class: "small warn-text"}, why) : null);
  };
  return h("article", {class: "card box connection", "data-plugin": p.id}, h("h3", {dir: "auto"}, p.title), h("p", {class: "small", dir: "auto"}, p.description),
    h("p", {class: "mono small muted plugin-where", dir: "ltr"}, [p.source, p.version].filter(Boolean).join(" · ")),
    p.skills.length ? h("p", {class: "small"}, S("skills_title"), ": ", h("span", {class: "mono", dir: "ltr"}, p.skills.join(", "))) : null, p.servers.map(server),
    pluginHooks(p, true), p.hooks.length ? h("div", {class: "row"}, h("button", {type: "button", class: "btn small", onclick: () => go("setup/hooks")}, S("hooks_title"))) : null,
    p.left ? h("p", {class: "small muted"}, S("plugin_left", {what: p.left})) : null, pluginFiles(p, {plugin: p.id}),
    h("div", {class: "row"}, h("button", {type: "button", class: "btn small danger", "aria-label": `${S("remove")}: ${p.title}`, onclick: remove}, S("remove"))));
}
