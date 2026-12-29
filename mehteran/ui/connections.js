"use strict";

// The connections (connections.py): services and MCP servers that the user adds once for every model. Their part of the
// Setup page, the window that adds one, the choice in a project's settings, and the card under a reply that names one.

const connectionText = (id) => S("connection_" + id.replace(/-/g, "_"));

async function loadConnections() {
  const box = $("#connections");
  if (!box.children.length) fill(box, h("p", {class: "muted"}, S("loading")));
  let data;
  try { data = await api("GET", "/api/connections"); }
  catch (err) { return fill(box, problemsBox(err), h("button", {type: "button", class: "btn", onclick: loadConnections}, S("retry"))); }
  state.connectionData = data;
  drawSetupList();  // addons.js
  const found = data.connections, open = [...box.querySelectorAll("details[open]")].map((el) => el.dataset.id);
  setupStatus("connections", found.length ? S("connections_count", {count: found.length}) : S("connections_none"), false, found.length);
  const free = data.catalogue.filter((e) => !found.some((c) => c.id === e.id));
  fill(box, h("p", {class: "muted"}, S("connections_intro")),
    found.length ? h("div", {class: "stack"}, found.map((c) => connectionCard(c, open.includes(c.id)))) : null,
    h("div", {class: "rec-grid"}, free.map((e) => h("article", {class: "rec-card", "data-service": e.id}, kindTile("connections"), h("h3", {}, e.name),  // live.js
      h("div", {}, h("p", {class: "small muted"}, connectionText(e.id))), connectionButton(e))),
    h("article", {class: "rec-card", "data-service": "custom"}, kindTile("connections"), h("h3", {}, S("connection_custom")), h("div", {}, h("p", {class: "small muted"}, S("connection_custom_about"))),
      h("button", {type: "button", class: "btn small", onclick: () => connectionDialog(null)}, S("connection_add")))));
}

const connectionButton = (entry, done) => h("button", {type: "button", class: "btn small", "aria-label": `${S("connection_add")}: ${entry.name}`,
  onclick: (e) => connectionAdd(entry, e.currentTarget, done)}, S("connection_add"));

// A service without a token is connected at once; another one asks for it first. done(): it is there now.
async function connectionAdd(entry, button, done) {
  if (entry.key) return connectionDialog(entry, done);
  button.textContent = S("connection_connecting");
  const added = await act(button, () => api("POST", "/api/connections", {catalogue: entry.id}));
  button.textContent = S("connection_add");
  if (added) connectionAdded(added, done);
}

function connectionAdded(added, done) {
  toast(`${added.name}: ${S("connection_tools", {count: added.tools.length})}`);
  if (done) done();
  if (state.tab === "setup") loadConnections();
}

// call(), which connects something. When the program that starts it is missing here (424: uvx or npx, programs.py), status says so and offers to
// install it; then call() runs again. status: an element of the open window.
async function withPrograms(status, call) {
  try { return await call(); }
  catch (err) {
    if (err.status !== 424 || !(await programsInstall(status, err.message))) throw err;
    status.textContent = S("connection_connecting");
    return call();
  }
}

// True: installed. False: the user closed the window.
async function programsInstall(status, why) {
  const load = async () => (await api("GET", "/api/local-tools")).tools.find((tool) => tool.id === "programs");
  const tool = await load(), text = TOOL_TEXT.programs, dialog = $("#confirm-dialog");
  const pressed = await new Promise((resolve) => {
    dialog.addEventListener("close", () => resolve(false), {once: true});
    fill(status, h("span", {class: "stack programs-ask"}, h("b", {}, why), h("span", {}, S(text.what, {version: tool.pinned_version}), " ", S(text.source)),
      h("span", {class: "row"}, h("button", {type: "button", class: "btn small primary", onclick: () => resolve(true)}, S("install")),
        h("span", {}, S("download_size_line", {size: gb(tool.download_size)})))));
    $("button", status).focus();
  });
  if (!pressed) return false;
  status.textContent = S("installing");
  let now = tool;
  if (!(tool.job && tool.job.running)) await api("POST", "/api/local-tools/programs/install");
  do {
    await new Promise((next) => setTimeout(next, 1000));
    if (!dialog.open || !status.isConnected) return false;  // the install goes on; Setup > Local tools shows it
    now = await load();
  } while (now.job && now.job.running);
  if (!now.installed) throw new Error(now.job ? now.job.log.trim().split("\n").pop() : why);
  return true;
}

// entry: a service of the catalogue; null: any server that the user names. given: its address, command or JSON, when it is known.
function connectionDialog(entry, done, given) {
  if (entry && !entry.key) {
    const status = h("p", {class: "small muted", role: "status"});
    return projectDialog(entry.name, S("connection_add"), [h("p", {}, connectionText(entry.id)), status], async () => {
      status.textContent = S("connection_connecting");
      try { connectionAdded(await api("POST", "/api/connections", {catalogue: entry.id}), done); } finally { status.textContent = ""; }
    });
  }
  const text = (id, more) => h("input", {type: "text", id, autocomplete: "off", spellcheck: "false", ...more});
  const token = text("connection-token", {type: "password", maxlength: 4000, dir: "ltr"});
  const gh = entry && entry.gh ? h("input", {type: "checkbox", id: "connection-gh", checked: true}) : null;
  const status = h("p", {class: "small muted", role: "status"});
  const field = projectField("connection-token", S(entry ? "connection_token" : "connection_token_optional"), token,
    entry ? S("connection_token_note", {name: entry.name}) : null);
  const page = entry && entry.key_page ? h("a", {class: "small", href: entry.key_page, target: "_blank", rel: "noopener noreferrer"}, S("connection_token_page")) : null;
  const own = h("div", {class: "stack"}, field, page);
  const draw = () => { own.hidden = Boolean(gh && gh.checked); };
  if (gh) gh.addEventListener("change", draw);
  draw();
  const server = h("textarea", {id: "connection-server", rows: 4, maxlength: 20000, required: true, dir: "ltr", spellcheck: "false", class: "mono",
    placeholder: "https://example.com/mcp\nnpx -y @example/server"});
  server.value = given || "";
  const place = "${PROJECT}";  // connections.py PROJECT
  const here = h("div", {class: "row"}, h("button", {type: "button", class: "btn small", onclick: () => {
    server.setRangeText(place, server.selectionStart, server.selectionEnd, "end");
    server.focus();
  }}, S("connection_folder_add")), h("span", {class: "small muted grow"}, S("connection_folder_note", {place})));
  const name = text("connection-name", {maxlength: 60, dir: "auto"});
  const body = entry ? [gh ? h("label", {class: "check"}, gh, h("span", {}, S("connection_gh"))) : null, own]
    : [projectField("connection-server", S("connection_server"), server, S("connection_custom_warn")), here, projectField("connection-name", S("connection_name"), name), field];
  projectDialog(entry ? entry.name : S("connection_custom"), S("connection_add"), [body, status], async () => {
    status.textContent = S("connection_connecting");
    try {
      connectionAdded(await withPrograms(status, () => api("POST", "/api/connections", entry ? {catalogue: entry.id, ...(gh && gh.checked ? {gh: true} : {key: token.value})}
        : {server: server.value, name: name.value, key: token.value})), done);
    } catch (err) {
      if (err.status !== 401 || entry) throw err;
      const added = await connectionSignIn(name.value || S("connection_custom"), {server: server.value, name: name.value});
      if (!added) return false;
      connectionAdded(added, done);
    } finally { status.textContent = ""; }
  });
  (entry ? gh || token : server).focus();
}

function connectionCard(c, open) {
  const set = async (box, changes) => {
    if (!(await act(box, () => api("PUT", `/api/connections/${c.id}`, changes)))) box.checked = !box.checked;
  };
  const check = (key, label, note) => {
    const id = `connection-${c.id}-${key}`;
    return h("div", {}, h("label", {class: "check"}, h("input", {type: "checkbox", id, checked: c[key], "aria-describedby": note ? id + "-note" : null,
      onchange: (e) => set(e.currentTarget, {[key]: e.currentTarget.checked})}), h("span", {}, label)),
    note ? h("p", {class: "small muted", id: id + "-note"}, note) : null);
  };
  const again = async (e) => { if (await act(e.currentTarget, () => api("POST", `/api/connections/${c.id}/check`, {}))) loadConnections(); };
  const signIn = async (e) => {
    const added = await act(e.currentTarget, () => connectionSignIn(c.name, {connection: c.id}));
    if ($("#confirm-dialog [data-signin]")) $("#confirm-dialog").close();  // not another window that the user opened meanwhile
    if (added) connectionAdded(added);
  };
  const remove = async () => {
    if (!(await askConfirm(S("connection_remove_title", {name: c.name}), [S("connection_remove_text")], S("remove"), true))) return;
    if (await act(null, () => api("DELETE", `/api/connections/${c.id}`, {}))) loadConnections();
  };
  return h("article", {class: "card box connection", "data-connection": c.id}, h("h3", {dir: "auto"}, c.name),
    h("p", {class: "mono small muted", dir: "ltr"}, c.where), c.plugin || c.project ? h("div", {class: "row"}, c.plugin ? h("span", {class: "chip"}, S("plugin_of", {name: c.plugin})) : null,
      c.project ? h("span", {class: "chip"}, S("connection_folder")) : null) : null,
    check("enabled", S("connection_on")),
    c.tools.some((tool) => !tool.read) ? check("writes", S("connection_writes"), S("connection_writes_note", {name: c.name})) : null,
    h("details", {"data-id": c.id, open}, h("summary", {class: "small"}, S("connection_tools", {count: c.tools.length})),
      h("ul", {class: "connection-tools"}, c.tools.map((tool) => h("li", {class: "small"}, h("span", {class: "mono", dir: "ltr"}, tool.name), " ",
        h("span", {class: "chip"}, S(tool.read ? "connection_reads" : "connection_changes")))))),
    h("div", {class: "row"}, h("button", {type: "button", class: "btn small", onclick: again}, S("connection_check")),
      c.signin ? h("button", {type: "button", class: "btn small", onclick: signIn}, S("signin_again_button")) : null,
      h("button", {type: "button", class: "btn small danger", onclick: remove}, S("remove"))));
}

// In a project's settings: which connections its chats use. read(): the ids that are off.
function connectionChoice(off) {
  const listed = chat.connections || [];
  const boxes = listed.map((c) => h("input", {type: "checkbox", value: c.id, checked: !off.includes(c.id)}));
  const el = listed.length ? h("fieldset", {class: "plain stack"}, h("legend", {class: "fld-label"}, S("connection_project")),
    boxes.map((box, i) => h("label", {class: "check"}, box, h("span", {dir: "auto"}, listed[i].name)))) : null;
  return {el, read: () => [...off.filter((id) => !listed.some((c) => c.id === id)), ...boxes.filter((box) => !box.checked).map((box) => box.value)]};
}

// Under a reply: a service that would help and is not connected yet. The reply carries only its id.
function chatConnectionOffer(id) {
  const main = h("div", {});
  const card = chatOfferCard("plug", S("chat_offer_connection"), main);
  card.hidden = true;
  const ready = () => { fill(main, h("p", {class: "small", role: "status"}, "✓ " + S("connection_ready"))); chatLoadList(); };
  api("GET", "/api/connections").then((data) => {
    const entry = data.catalogue.find((e) => e.id === id);
    if (!entry) return card.remove();
    fill(main, h("p", {class: "chat-offer-title"}, entry.name), h("p", {class: "small"}, connectionText(id)), h("div", {class: "row"},
      data.connections.some((c) => c.id === id) ? h("span", {class: "small"}, "✓ " + S("connection_ready")) : connectionButton(entry, ready)));
    card.hidden = false;
    chatFollow();
  }).catch(() => card.remove());
  return card;
}
