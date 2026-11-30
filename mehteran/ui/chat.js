// Mehteran: the Chat tab (mehteran/chat.py, mehteran/chat_routes.py, mehteran/memory.py).
//   #chat           a new conversation: it is made on the server with its first message
//   #chat/<id>      one conversation
// - The list on the left (GET /api/chat): a title filter, a running dot, a clock mark for a scheduled one, rename, delete.
// - The thread: the user's messages as plain text; a model's reply through Markdown.render, with the model that wrote
//   it, its time, the tools it used, the facts it saved to the memory, "copy" and "Try again with…" on the last one.
// - A reply streams by offset polling (POST /api/chat/<id>/state): one element is kept for the text that arrives and
//   is drawn again at most every 150 ms; the thread follows the end only while the user is at the end.
// - The composer: the model of this turn (it can change on every turn: the new model gets the earlier turns), what the
//   tool may do (chat, read a folder, edit it), "only models on this computer", files, and a clock that sends the
//   message on a schedule (POST /api/schedules, kind "prompt").
// - The memory drawer (GET/POST/PUT/DELETE /api/memory): facts that every model gets.
// Loaded before app.js; it uses app.js's helpers (h, S, api, ...) only when called. route() calls chatLeave(), which
// stops the timers; every answer that comes later is dropped by its epoch.
"use strict";

const CHAT_ACCESS = ["chat", "read", "edit"];
const CHAT_MAX_FILES = 10;  // chat.py: files per message
const CHAT_RENDER_MS = 150;

const chat = {id: null, conv: null, list: [], access: {}, listKey: null, query: "", messages: [], lastId: 0,
  running: false, sending: false, offset: 0, text: "", stream: null, poll: null, renderTimer: null, renderedAt: 0,
  asking: false, again: false, epoch: 0, fastUntil: 0, follow: true, top: 0, files: [], drafts: new Map(), ui: null, col: null, title: null, clock: null, ready: false};

// A time of the server: seconds since 1970, or a date text.
const chatTime = (value) => (typeof value === "number" ? fmtTime(value) : value ? fmtTime(Date.parse(value) / 1000) : "");
const chatAccessLabel = (level) => (level === "edit" ? S("chat_access_edit") : level === "read" ? S("chat_access_read") : S("chat_access_chat"));
const chatName = (conv) => conv.title || S("chat_untitled");

// The configured provider of a model name ("claude/sonnet@high" -> claude), or null.
function chatProvider(model) {
  const name = canonicalProvider(String(model || "").split("@")[0].split("/")[0]);
  return ((INFO && INFO.providers) || []).find((p) => p.name === name) || null;
}

// Where a choice of the picker goes now: {provider, local, label}. An `auto` kind is the model it would use now.
function chatTarget(model) {
  if (AUTO_KINDS.includes(model)) {
    const chosen = autoChoice(model);
    const label = S("auto_kind_" + model.replace(":", "_"));
    if (!chosen) return {provider: null, local: model === "auto:local", label};
    return {provider: chatProvider(chosen.name), local: Boolean(chosen.local), label: chosen.name};
  }
  const provider = chatProvider(model);
  return {provider, local: Boolean(provider && provider.local), label: provider ? provider.label || provider.name : String(model)};
}

// A choice of the picker as the user reads it: "Automatic", or the tool's name and the model.
function chatModelName(model) {
  if (AUTO_KINDS.includes(model)) return S("auto_kind_" + model.replace(":", "_"));
  const provider = chatProvider(model), rest = String(model || "").split("/").slice(1).join("/");
  return provider ? (provider.label || provider.name) + (rest ? " · " + rest : "") : String(model || "");
}

// The colour of a tool's tile, as on the Setup cards: Claude, Codex, Gemini, a model on this computer.
function chatTone(provider) {
  if (!provider) return "";
  if (provider.local) return "local";
  const tool = `${provider.tool || ""} ${provider.adapter || ""} ${provider.name}`;
  return /claude/.test(tool) ? "claude" : /codex|chatgpt|gpt/.test(tool) ? "gpt" : /gemini|antigravity/.test(tool) ? "gemini" : "";
}

// --- the model of a turn: one list (the `auto` kinds, then every tool with its models) and the thinking level -----
// read(): "auto…" or "<provider>[/<model>][@<effort>]". setLocal(true): only the models on this computer.
function chatModelPicker(value, onChange) {
  const providers = (INFO && INFO.providers) || [];
  const [startModel, startEffort = ""] = String(value || "auto").split("@");
  const model = h("select", {class: "chat-pick-model", "aria-label": S("model")});
  const effort = h("select", {class: "chat-pick-effort", "aria-label": S("effort")});
  let localOnly = false, marked = "";
  let beforeLocal = null;  // {model, effort} that "only models on this computer" replaced: given back when it is unticked
  // a tool that is not installed or not signed in says so, as in the run form
  const problem = (p) => { const st = providerInfo(p.name); return st && st.problem ? S(st.problem) : ""; };
  const marks = () => LANG + providers.map(problem).join("|");
  const drawModels = (keep) => {
    const autos = localOnly ? ["auto:local"] : AUTO_KINDS;
    const tools = providers.filter((p) => !localOnly || p.local);
    marked = marks();
    fill(model, h("optgroup", {label: S("auto_group")}, autos.map((k) => h("option", {value: k}, S("auto_kind_" + k.replace(":", "_"))))),
      tools.map((p) => h("optgroup", {label: [p.label || p.name, problem(p)].filter(Boolean).join(" · ")},
        // the tool's own default model: its name alone, so it fits the closed menu in every language
        h("option", {value: p.name}, [p.label || p.name, problem(p)].filter(Boolean).join(" · ")),
        (p.models || []).map((m) => h("option", {value: `${p.name}/${m}`}, m)))));
    // a model the conversation used that the tool does not list (any more): kept as one more row
    const has = (name) => [...model.options].some((o) => o.value === name);
    if (keep && !has(keep) && tools.includes(chatProvider(keep))) model.appendChild(h("option", {value: keep}, keep));
    model.value = has(keep) ? keep : autos[0];
  };
  const drawEfforts = (keep) => {
    const p = AUTO_KINDS.includes(model.value) ? null : chatProvider(model.value);
    const efforts = (p && p.efforts) || [];
    fill(effort, h("option", {value: ""}, S("effort_default")), efforts.map((e) => h("option", {value: e}, S("effort_" + e))));
    effort.value = efforts.includes(keep) ? keep : "";
    effort.hidden = !efforts.length;
  };
  const wrap = h("span", {class: "chat-pick"}, model, effort);
  wrap.read = () => model.value + (effort.value && !effort.hidden ? "@" + effort.value : "");
  wrap.setLocal = (on) => {
    if (on === localOnly) return;
    localOnly = on;
    const was = {model: model.value, effort: effort.value}, back = !on && beforeLocal;
    drawModels(back ? back.model : was.model);  // a choice that is no longer in the list falls back to the first `auto`
    drawEfforts(back && model.value === back.model ? back.effort : was.effort);
    beforeLocal = on && model.value !== was.model ? was : null;
  };
  // the tools' state came or changed: the marks again, the choice stays (not while the list is open)
  wrap.refresh = () => { if (marks() !== marked && document.activeElement !== model) drawModels(model.value); };
  model.addEventListener("change", () => { beforeLocal = null; drawEfforts(effort.value); if (onChange) onChange(); });
  effort.addEventListener("change", () => { beforeLocal = null; if (onChange) onChange(); });
  drawModels(canonicalProvider(startModel.split("/")[0]) + startModel.slice(startModel.split("/")[0].length));
  drawEfforts(startEffort);
  return wrap;
}

// --- the screen -------------------------------------------------------------------------------------------------
// The parts of the page that stay (index.html) get their listeners once.
function chatSetUp() {
  if (chat.ready) return;
  chat.ready = true;
  const thread = $("#chat-thread"), jump = $("#chat-jump");
  $("#chat-new").addEventListener("click", () => go("chat"));
  $("#chat-scrim").addEventListener("click", () => chatSide(false));
  $("#chat-filter").addEventListener("input", (e) => { chat.query = e.target.value; chatDrawList(); });
  $("#chat-layout").addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || !$("#chat-layout").classList.contains("side-open")) return;
    chatSide(false);
    const toggle = $(".chat-side-toggle");
    if (toggle) toggle.focus();
  });
  // The thread follows the end until the user scrolls up, and again once they are back at the end. A thread that
  // only got lower (the composer grew) or longer did not move up: that is not the user.
  thread.addEventListener("scroll", () => {
    if (thread.scrollHeight - thread.scrollTop - thread.clientHeight < 48) chat.follow = true;
    else if (thread.scrollTop < chat.top - 4) chat.follow = false;
    chat.top = thread.scrollTop;
    jump.hidden = chat.follow;
  });
  jump.addEventListener("click", () => { chat.follow = true; jump.hidden = true; chatFollow(); });
  new ResizeObserver(chatFollow).observe(thread);
  document.addEventListener("visibilitychange", () => { if (!document.hidden && state.tab === "chat" && chat.id) chatPollSoon(0); });
}

// route() calls it on every change of the address: no timer of the Chat tab goes on, and no late answer is used.
function chatLeave() {
  clearTimeout(chat.poll);
  clearTimeout(chat.renderTimer);
  Object.assign(chat, {poll: null, renderTimer: null, epoch: chat.epoch + 1, asking: false, again: false, stream: null, offset: 0, text: ""});
}

async function showChat(parts) {
  chatSetUp();
  const id = parts[0] || null, epoch = chat.epoch;
  // The same screen drawn again (another language, a second click on it): what the composer holds unsent stays.
  const kept = id === chat.id && chat.ui ? {model: chat.ui.picker.read(), ...chat.ui.settings(), files: chat.files} : null;
  Object.assign(chat, {id, conv: null, messages: [], lastId: 0, running: false, files: kept ? kept.files : [], follow: true});
  chatSide(false);
  chatLoadList();  // the list and the thread come on their own
  loadUsage();
  loadProviderStates().then(() => { if (epoch === chat.epoch && chat.ui) chat.ui.sync(); });
  if (!id) {
    chatDrawHead();
    chatDrawComposer(kept);
    chatDrawThread([]);
    // not while the user walks the tabs with the arrow keys: only from the page itself ("New chat", a link)
    if (!document.activeElement || !document.activeElement.closest(".tabs")) chat.ui.text.focus();
    return;
  }
  fill($("#chat-thread"), h("p", {class: "muted chat-loading", role: "status"}, S("loading")));
  const facts = chatFacts();
  let data;
  try { data = await api("GET", `/api/chat/${id}`); }
  catch (err) {
    if (epoch !== chat.epoch) return;
    chatDrawHead();
    fill($("#chat-composer"));
    chat.ui = null;
    fill($("#chat-thread"), h("div", {class: "chat-col"}, problemsBox(err),
      h("div", {}, h("button", {type: "button", class: "btn", onclick: () => go("chat")}, S("chat_new")))));
    return;
  }
  const known = await facts;
  if (epoch !== chat.epoch) return;
  chat.conv = data.conversation;
  chat.running = Boolean(data.running);
  chatDrawHead();
  chatDrawComposer(kept);  // first: "Try again with…" under the last reply starts from the composer's model
  chatDrawThread(data.messages || [], known);
  chatPollSoon(0);
}

// After "Try again": the last reply is gone on the server, so the thread is read again.
async function chatReload() {
  const id = chat.id;
  chatLeave();
  const epoch = chat.epoch, facts = chatFacts();
  let data;
  try { data = await api("GET", `/api/chat/${id}`); }
  catch (err) { if (epoch === chat.epoch) toast(err.message, true); return; }
  const known = await facts;
  if (epoch !== chat.epoch) return;
  chat.conv = data.conversation;
  chat.follow = true;
  chatDrawThread(data.messages || [], known);
  chatSetRunning(Boolean(data.running));
  chatPollSoon(0);
}

// --- the list of conversations ------------------------------------------------------------------------------------
async function chatLoadList() {
  let data;
  try { data = await api("GET", "/api/chat"); }
  catch (err) {
    if (state.tab === "chat" && !chat.list.length) fill($("#chat-list"), h("li", {class: "small warn-text chat-list-note"}, err.message));
    return;
  }
  if (state.tab !== "chat") return;
  chat.list = data.conversations || [];
  chat.access = data.access || {};
  chatDrawList();
  const mine = chat.list.find((c) => c.id === chat.id);
  if (mine && chat.conv) {  // the title made from the first message; a schedule made for it
    Object.assign(chat.conv, {title: mine.title, schedule: mine.schedule});
    if (chat.title) chat.title.textContent = chatName(mine);
    if (chat.clock) chat.clock.hidden = !mine.schedule;
  }
  if (chat.ui) chat.ui.sync();
}

// Drawn again only when a row changed, so that the keyboard focus in the list stays where it is.
function chatDrawList() {
  const q = fold(chat.query.trim());
  const rows = chat.list.filter((c) => !q || fold(chatName(c)).includes(q));
  const key = [LANG, chat.id, q, ...rows.map((c) => [c.id, c.title, c.updated, c.running ? 1 : 0, c.schedule ? 1 : 0].join(":"))].join("|");
  if (key === chat.listKey) return;
  chat.listKey = key;
  const row = (c) => {
    const active = c.id === chat.id, name = chatName(c);
    return h("li", {class: "chat-row" + (active ? " active" : ""), "data-id": c.id},
      h("button", {type: "button", class: "chat-row-open", "aria-current": active ? "true" : null, onclick: () => go("chat/" + c.id)},
        h("span", {class: "chat-row-title", dir: "auto"}, name),
        h("span", {class: "small muted chat-row-sub"},
          c.running ? [h("span", {class: "dot", "aria-hidden": "true"}), S("chat_row_writing")] : chatTime(c.updated),
          c.schedule ? h("span", {class: "chat-clock", role: "img", "aria-label": S("chat_scheduled"), title: S("chat_scheduled")}, icon("clock")) : null)),
      h("span", {class: "chat-row-acts"},
        h("button", {type: "button", class: "icon-btn line-icon", "aria-label": S("chat_rename_named", {name}), title: S("chat_rename"),
          onclick: () => chatRename(c)}, icon("edit")),
        h("button", {type: "button", class: "icon-btn line-icon danger", "aria-label": S("chat_delete_named", {name}), title: S("delete"),
          onclick: (e) => chatDelete(e.currentTarget, c)}, icon("trash"))));
  };
  // the focus in a row (its title, rename or delete) is put back on the same button of the new row
  const held = document.activeElement && document.activeElement.closest("#chat-list .chat-row");
  const at = held ? [...held.querySelectorAll("button")].indexOf(document.activeElement) : -1;
  fill($("#chat-list"), rows.length ? rows.map(row)
    : h("li", {class: "small muted chat-list-note", role: "status"}, S(q ? "chat_no_match" : "chat_none")));
  const again = held && $(`#chat-list .chat-row[data-id="${held.dataset.id}"]`);
  if (again) again.querySelectorAll("button")[at].focus();
}

// pollActivity (live.js) gives the conversations that are being answered now. The list is read again when it
// marks other ones as "writing…" (a reply ended in a conversation that is not open), and on the slow check, when
// nothing works (a scheduled message came and went in between).
function chatActivity(chats, idle) {
  if (state.tab !== "chat" || !chat.ready) return;
  const ids = (rows) => rows.map((c) => c.id).sort().join();
  if (idle || ids(chats) !== ids(chat.list.filter((c) => c.running))) chatLoadList();
}

// Under 860px the list is a drawer over the thread.
function chatSide(open) {
  $("#chat-layout").classList.toggle("side-open", open);
  $("#chat-scrim").hidden = !open;
  const toggle = $(".chat-side-toggle");
  if (toggle) toggle.setAttribute("aria-expanded", String(open));
  if (open) $("#chat-new").focus();
}

function chatRename(conv) {
  const dialog = $("#confirm-dialog");
  const title = h("input", {type: "text", id: "chat-title-input", maxlength: 120, value: conv.title || "", dir: "auto"});
  const status = h("p", {class: "small warn-text", role: "alert"});
  fill(dialog, h("form", {onsubmit: async (e) => {
    e.preventDefault();
    try {
      const saved = await api("PUT", `/api/chat/${conv.id}`, {title: title.value.trim()});
      dialog.close();
      if (chat.conv && chat.conv.id === conv.id) {
        chat.conv.title = saved.title;
        if (chat.title) chat.title.textContent = chatName(saved);
      }
      chatLoadList();
    } catch (err) { status.textContent = err.message; }
  }},
  h("div", {class: "dialog-head"}, h("h3", {id: "confirm-title"}, S("chat_rename"))),
  h("div", {class: "layout-body stack"}, h("label", {class: "fld-label", for: "chat-title-input"}, S("chat_title_label")), title, status),
  h("div", {class: "dialog-foot row"}, h("button", {type: "button", class: "btn", onclick: () => dialog.close()}, S("cancel_action")),
    h("button", {type: "submit", class: "btn primary"}, S("save")))));
  dialog.showModal();
  title.focus();
  title.select();
}

async function chatDelete(button, conv) {
  const lines = [S("chat_delete_text"), conv.schedule ? S("chat_delete_scheduled") : null].filter(Boolean);
  if (!(await askConfirm(S("chat_delete_title", {name: chatName(conv)}), lines, S("delete"), true))) return;
  if (!(await act(button, () => api("DELETE", `/api/chat/${conv.id}`, {})))) return;
  toast(S("chat_deleted"));
  if (conv.id === chat.id) go("chat"); else chatLoadList();
}

// --- the head of the thread: the title, rename, delete, the memory ------------------------------------------------
function chatDrawHead() {
  const conv = chat.conv;
  chat.title = h("h2", {class: "chat-title", dir: "auto"}, conv ? chatName(conv) : S("chat_new_title"));
  // a scheduled conversation: its schedules are in the Runs tab's list
  chat.clock = h("button", {type: "button", class: "linkish small chat-head-clock", hidden: !(conv && conv.schedule),
    "aria-label": S("chat_scheduled"), title: S("chat_scheduled"), onclick: () => go("runs")}, icon("clock"), h("span", {}, S("chat_scheduled")));
  fill($("#chat-head"),
    h("button", {type: "button", class: "btn small chat-side-toggle", "aria-label": S("chat_conversations"), title: S("chat_conversations"),
      "aria-expanded": "false", "aria-controls": "chat-side", onclick: () => chatSide(true)}, icon("sidebar")),
    chat.title, chat.clock, h("span", {class: "grow"}),
    conv ? h("button", {type: "button", class: "icon-btn line-icon chat-head-btn", "aria-label": S("chat_rename"), title: S("chat_rename"),
      onclick: () => chatRename(conv)}, icon("edit")) : null,
    conv ? h("button", {type: "button", class: "icon-btn line-icon danger chat-head-btn", "aria-label": S("chat_delete_named", {name: chatName(conv)}),
      title: S("delete"), onclick: (e) => chatDelete(e.currentTarget, conv)}, icon("trash")) : null,
    h("button", {type: "button", class: "btn small chat-memory-open", "aria-label": S("memory_title"), onclick: openMemory}, icon("memory"), h("span", {}, S("memory_title"))));
}

// --- the thread ---------------------------------------------------------------------------------------------------
// The memory's facts now (id -> fact), or null when they cannot be read: a reply drawn again shows what became of
// the facts it saved since (removed, or saved by the user).
async function chatFacts() {
  try { return new Map(((await api("GET", "/api/memory")).facts || []).map((f) => [f.id, f])); } catch { return null; }
}

function chatDrawThread(messages, facts) {
  Object.assign(chat, {messages: [], lastId: 0, stream: null, offset: 0, text: ""});
  chat.col = h("div", {class: "chat-col"});
  fill($("#chat-thread"), chat.col);
  $("#chat-jump").hidden = true;
  if (messages.length) chatAppend(messages, facts);
  else chat.col.appendChild(h("div", {class: "chat-empty"}, h("img", {class: "chat-empty-mark", src: "/icon.svg", alt: "", width: 72, height: 72}),
    h("h2", {}, S("chat_empty_title")), h("p", {class: "muted"}, S("chat_empty_text"))));
  if (messages.length) chatFollow(); else $("#chat-thread").scrollTop = 0;  // an empty thread shows its start
}

// facts: the memory now (chatFacts), when the messages are drawn again; a reply that just came shows its own.
function chatAppend(messages, facts) {
  const empty = $(".chat-empty", chat.col);
  if (empty) empty.remove();
  for (const m of messages) {
    if (m.id <= chat.lastId) continue;
    chat.messages.push(m);
    chat.lastId = m.id;
    chat.col.insertBefore(m.role === "user" ? chatUserMessage(m) : chatReply(m, facts), chat.stream ? chat.stream.el : null);
  }
  chatMarkLast();
}

function chatFollow() {
  const thread = $("#chat-thread");
  if (chat.follow) thread.scrollTop = thread.scrollHeight;
}

// The band's instrument that marks a reply of each tool family (live.js ICONS); another tool keeps its initial.
const CHAT_INSTRUMENTS = {claude: "davul", gpt: "zurna", gemini: "boru", local: "kos"};

// Who wrote a reply: the tool's tile in its colour with its instrument, its name and the model.
function chatWho(model, extra) {
  const provider = chatProvider(model), tone = chatTone(provider);
  const label = provider ? provider.label || provider.name : S("chat_model_unknown");
  const rest = String(model || "").split("@")[0].split("/").slice(1).join("/");
  return h("div", {class: "chat-who " + tone},
    h("span", {class: "chat-tile", "aria-hidden": "true", title: label},
      CHAT_INSTRUMENTS[tone] ? icon(CHAT_INSTRUMENTS[tone]) : label.charAt(0).toLocaleUpperCase(LANG)),
    h("span", {class: "chat-who-name"}, label), rest ? h("span", {class: "mono chat-who-model"}, rest) : null,
    provider && provider.local ? h("span", {class: "local-tag", title: S("local_hint")}, S("local")) : null,
    extra ? h("span", {class: "small muted chat-who-time"}, extra) : null);
}

function chatUserMessage(m) {
  return h("article", {class: "chat-msg user", "data-id": m.id, "aria-label": S("chat_you")},
    h("div", {class: "chat-bubble"},
      m.text ? h("div", {class: "chat-text", dir: "auto"}, m.text) : null,
      (m.files || []).length ? h("ul", {class: "chat-chips"}, m.files.map((f) => h("li", {class: "chat-chip"},
        h("span", {class: "chat-chip-name"}, f.name), h("span", {class: "small muted"}, fileSize(f.size || 0))))) : null),
    h("div", {class: "small muted chat-meta"},
      m.source === "schedule" ? h("span", {class: "chat-from-schedule"}, icon("clock"), S("chat_from_schedule")) : null, chatTime(m.created)));
}

function chatReply(m, facts) {
  const failed = m.status === "failed", now = Date.now() / 1000;
  // a fact removed since is not shown; one the user saved since is no longer suggested
  const memo = (m.memory || []).filter((f) => !facts || facts.has(f.id))
    .map((f) => (facts ? {...f, suggested: facts.get(f.id).suggested === true} : f));
  const copy = m.text ? h("button", {type: "button", class: "linkish small", onclick: async (e) => {
    const button = e.currentTarget;
    try { await navigator.clipboard.writeText(m.text); confirmPop(button); toast(S("chat_copied")); }
    catch { toast(S("chat_copy_failed"), true); }
  }}, S("copy")) : null;
  const body = m.text ? Markdown.render(m.text) : null;
  if (body) body.classList.add("chat-md");
  return h("article", {class: "chat-msg assistant" + (failed ? " failed" : ""), "data-id": m.id},
    chatWho(m.model, chatTime(m.created)), body,
    m.status === "stopped" ? h("p", {class: "small muted chat-stopped"}, "■ " + S("chat_stopped")) : null,
    failed ? h("div", {class: "notice bad chat-error"}, m.error || S("chat_failed"),
      m.until > now ? h("div", {class: "small"}, h("span", {"data-until": m.until}, S("resets_in", {time: duration(now, m.until)}))) : null) : null,
    memo.length ? h("ul", {class: "chat-chips chat-memory"}, memo.map(chatFactChip)) : null,
    h("div", {class: "small muted chat-meta"},
      m.seconds ? h("span", {}, duration(1, 1 + m.seconds)) : null,
      (m.tools || []).length ? h("span", {class: "chat-used"}, S("chat_tools_used"), " ", m.tools.map((name) => h("span", {class: "chip"}, name))) : null,
      copy));
}

// A fact a reply saved to the memory: shown under the reply, with "remove". A suggested one (the turn read a file or
// a folder) is not sent to the models until the user saves it.
function chatFactChip(fact) {
  const mark = h("span", {class: "chat-fact-mark"}, S(fact.suggested ? "chat_memory_suggested" : "chat_memory_saved"));
  const remove = h("button", {type: "button", class: "linkish small", "aria-label": S("memory_remove_named", {text: fact.text}), onclick: async (e) => {
    if (!(await act(e.currentTarget, () => api("DELETE", `/api/memory/${fact.id}`, {})))) return;
    const reply = chip.closest(".chat-msg");
    chip.remove();
    // the button is gone: the focus goes to the next fact of the reply, else to its "copy", else to the message field
    const next = reply && reply.querySelector(".chat-fact button, .chat-meta button");
    if (next) next.focus(); else if (chat.ui) chat.ui.text.focus();
    toast(S("memory_removed"));
  }}, S("remove"));
  const save = fact.suggested ? h("button", {type: "button", class: "linkish small chat-fact-save", "aria-label": `${S("save")}: ${fact.text}`, onclick: async (e) => {
    if (!(await act(e.currentTarget, () => api("PUT", `/api/memory/${fact.id}`, {enabled: true})))) return;
    mark.textContent = S("chat_memory_saved");
    chip.classList.remove("suggested");
    save.remove();
    remove.focus();  // the button is gone: the focus stays in the chip
    toast(S("chat_memory_saved"));
  }}, S("save")) : null;
  const chip = h("li", {class: "chat-chip chat-fact" + (fact.suggested ? " suggested" : "")}, mark,
    h("span", {class: "chat-chip-name", dir: "auto"}, fact.text), save, remove);
  return chip;
}

// "Try again with…" under the last message (not while a turn runs): open at once under a failed reply, and under
// a message of the user that got no reply (the server ended during its turn).
function chatMarkLast() {
  const last = chat.messages[chat.messages.length - 1];
  const want = last && !chat.running && !chat.sending ? String(last.id) : "";
  const old = $(".chat-retry", chat.col);
  if (old && old.dataset.forId === want) return;  // nothing changed: the focus in it stays
  if (old) old.remove();
  if (!want) return;
  const node = chat.col.querySelector(`.chat-msg[data-id="${want}"]`);
  if (!node) return;
  const open = last.role === "user" || last.status !== "ok";
  const pick = chatModelPicker(chat.ui ? chat.ui.picker.read() : last.model);
  // what the composer shows now, also when it is not saved yet: the retry saves it first
  pick.setLocal((chat.ui ? chat.ui.settings().privacy : chat.conv && chat.conv.privacy) === "local");
  const box = h("div", {class: "row chat-retry-pick", hidden: !open}, pick,
    h("button", {type: "button", class: "btn small" + (open ? " primary" : ""), onclick: (e) => chatRetry(e.currentTarget, pick.read())}, S("chat_retry_go")));
  const toggle = h("button", {type: "button", class: "linkish small", "aria-expanded": String(open), onclick: () => {
    box.hidden = !box.hidden;
    toggle.setAttribute("aria-expanded", String(!box.hidden));
  }}, "↻ " + S("chat_retry"));
  node.appendChild(h("div", {class: "chat-retry", "data-for-id": want}, toggle, box));
}

async function chatRetry(button, model) {
  const epoch = chat.epoch;
  if (!(await chatCloudOk(model)) || epoch !== chat.epoch) return;
  // the composer's access, folder and privacy are saved first: the new reply is made with what the user sees
  const sent = await act(button, async () => api("POST", `/api/chat/${await chatEnsure(model, epoch)}/retry`, {model}));
  if (!sent || epoch !== chat.epoch) return;
  if (chat.ui) chat.ui.text.focus();  // the button goes with the old thread
  chatReload();
}

// Earlier turns that stayed on this computer would now go to a cloud model: asked first, as switchBox does.
async function chatCloudOk(model) {
  const last = [...chat.messages].reverse().find((m) => m.role === "assistant" && m.status === "ok");
  const before = last && chatProvider(last.model);
  if (!before || !before.local) return true;
  const target = chatTarget(model);
  if (target.local) return true;
  return askConfirm(S("chat_cloud_title"), [S("chat_cloud_confirm", {provider: target.label})], S("chat_cloud_go"));
}

// --- a reply that streams -----------------------------------------------------------------------------------------
function chatPollSoon(ms) {
  clearTimeout(chat.poll);
  chat.poll = setTimeout(chatPoll, ms);
}

// Often while a reply is written, slowly otherwise (a scheduled message may come); slower while the window is hidden.
async function chatPoll() {
  clearTimeout(chat.poll);
  chat.poll = null;
  if (!chat.id || state.tab !== "chat") return;
  if (chat.asking) { chat.again = true; return; }  // one question at a time: the offsets stay in order
  const epoch = chat.epoch;
  chat.asking = true;
  let st = null;
  try { st = await api("POST", `/api/chat/${chat.id}/state`, {offset: chat.offset, after: chat.lastId}); } catch { /* asked again below */ }
  if (epoch !== chat.epoch) return;
  chat.asking = false;
  if (st) chatApply(st);
  const again = chat.again;
  chat.again = false;
  // just after a send the turn may not have started yet: asked often for a moment
  const busy = chat.running || Date.now() < chat.fastUntil;
  chatPollSoon(again ? 0 : !st ? 2000 : busy ? (document.hidden ? 1000 : 250) : (document.hidden ? 20000 : 5000));
}

function chatApply(st) {
  const running = Boolean(st.running);
  if (!running && chat.stream) chatStreamEnd();
  if ((st.messages || []).length) chatAppend(st.messages);
  if (running) chatStreamUpdate(st);
  if (running !== chat.running) chatSetRunning(running);
  chatFollow();
}

function chatSetRunning(running) {
  const ended = chat.running && !running;
  chat.running = running;
  if (chat.ui) chat.ui.drawSend();
  chatMarkLast();
  if (ended) { chatLoadList(); pollActivity(); }
}

function chatStreamUpdate(st) {
  if (!chat.stream) {
    const body = h("div", {class: "chat-stream-body"}, h("span", {class: "chat-dots", "aria-hidden": "true"}, h("i"), h("i"), h("i")));
    const tools = h("div", {class: "small muted chat-meta", hidden: true});
    const who = h("div", {class: "chat-who-slot"});
    chat.stream = {el: h("article", {class: "chat-msg assistant streaming", "aria-busy": "true"}, who, body, tools), who, body, tools, model: null, used: ""};
    chat.col.appendChild(chat.stream.el);
  }
  const s = chat.stream;
  if (st.model !== s.model) {  // an `auto` choice is known once the turn started
    s.model = st.model;
    fill(s.who, chatWho(st.model, typeof st.started === "number" ? h("span", {"data-since": st.started}, duration(st.started, Date.now() / 1000)) : null));
    $("#chat-live").textContent = S("chat_writing", {model: st.model || S("chat_model_unknown")});
  }
  const used = (st.activity || []).join(",");
  if (used !== s.used) {
    s.used = used;
    s.tools.hidden = !used;
    fill(s.tools, h("span", {class: "chat-used"}, S("chat_tools_using"), " ", (st.activity || []).map((name) => h("span", {class: "chip"}, name))));
  }
  // The turn started again on the server (a session that could not be resumed): its text from the start.
  if (st.offset < chat.offset) { chat.offset = 0; chat.text = ""; return; }
  chat.offset = st.offset;
  if (!st.text) return;
  chat.text += st.text;
  if (!chat.renderTimer) {  // the whole text is parsed again: at most every 150 ms, less often for a long reply
    const wait = Math.max(CHAT_RENDER_MS, chat.text.length / 400);
    chat.renderTimer = setTimeout(chatRender, Math.max(0, wait - (Date.now() - chat.renderedAt)));
  }
}

function chatRender() {
  chat.renderTimer = null;
  chat.renderedAt = Date.now();
  if (!chat.stream || !chat.text) return;
  const page = Markdown.render(chat.text);
  page.classList.add("chat-md");
  fill(chat.stream.body, page);
  chatFollow();
}

function chatStreamEnd() {
  clearTimeout(chat.renderTimer);
  chat.stream.el.remove();
  Object.assign(chat, {stream: null, renderTimer: null, offset: 0, text: ""});
  $("#chat-live").textContent = S("chat_reply_ready");
}

// --- the composer -------------------------------------------------------------------------------------------------
// kept: {model, access, folder, privacy} that the composer held before it is drawn again (showChat).
function chatDrawComposer(kept) {
  const conv = chat.conv || {}, key = chat.id || "", from = kept || conv;
  const text = h("textarea", {id: "chat-input", class: "chat-input", rows: 1, dir: "auto", maxlength: 200000,
    placeholder: S("chat_placeholder"), "aria-label": S("chat_message")});
  text.value = chat.drafts.get(key) || "";
  const grow = () => { text.style.height = "auto"; text.style.height = text.scrollHeight + "px"; };
  text.addEventListener("input", () => { chat.drafts.set(chat.id || "", text.value); grow(); });
  text.addEventListener("keydown", (e) => {
    // Enter sends; Shift+Enter is a new line; an Enter that ends an IME composition is not a send
    if (e.key !== "Enter" || e.shiftKey || e.isComposing || e.keyCode === 229) return;
    e.preventDefault();
    chatSend();
  });

  const picker = chatModelPicker(from.model || recall("mehteran.chatModel") || "auto", () => sync());
  let wanted = CHAT_ACCESS.includes(from.access) ? from.access : "chat";
  const access = h("select", {class: "chat-access", "aria-label": S("chat_access"), onchange: () => { wanted = access.value; sync(); if (wanted !== "chat") folder.focus(); }});
  const folder = h("input", {type: "text", id: "chat-folder", class: "mono", spellcheck: "false", autocomplete: "off", value: from.folder || "",
    placeholder: S("output_placeholder"), "aria-describedby": "chat-folder-note"});
  const folderNote = h("p", {class: "small muted", id: "chat-folder-note"});
  const folderRow = h("div", {class: "stack chat-folder", hidden: true}, h("label", {class: "fld-label", for: "chat-folder"}, S("chat_folder")), folder, folderNote);
  const local = h("input", {type: "checkbox", checked: from.privacy === "local", onchange: () => {
    picker.setLocal(local.checked);
    sync();
    const retry = $(".chat-retry", chat.col);  // "Try again with…" offers the same models as the composer
    if (retry) { retry.remove(); chatMarkLast(); }
  }});
  picker.setLocal(local.checked);
  const where = h("span", {class: "small muted"});
  const setup = h("button", {type: "button", class: "linkish small", hidden: true, onclick: () => go("setup")}, S("go_setup"));
  const hint = usageHint();  // live.js: what is left of the tool's usage limit

  // What the chosen tool may do, and where the text goes: drawn again when the model changes or the tools' state comes.
  const sync = () => {
    picker.refresh();
    const model = picker.read(), target = chatTarget(model);
    const p = target.provider;
    const allowed = (p && chat.access[p.name]) || ["chat"];
    if (document.activeElement !== access) fill(access, CHAT_ACCESS.filter((a) => allowed.includes(a)).map((a) => h("option", {value: a}, chatAccessLabel(a))));
    access.value = allowed.includes(wanted) ? wanted : "chat";
    access.hidden = allowed.length < 2;
    folderRow.hidden = access.value === "chat";
    folderNote.textContent = access.value === "edit" ? S("chat_access_edit_note") : S("chat_access_read_note");
    const st = p ? providerInfo(p.name) : null;
    const auto = AUTO_KINDS.includes(model);
    const none = auto && providerStates.data && !autoChoice(model);
    where.textContent = [auto && autoChoice(model) ? S("auto_now", {name: autoChoice(model).name}) : "",
      none ? S(model === "auto:local" ? "auto_none_local_ui" : "auto_none_ui") : "",
      st && st.problem ? S(st.problem) : st ? S(st.local ? "sent_to_local" : "sent_to", {vendor: st.vendor}) : ""].filter(Boolean).join(" · ");
    where.className = "small " + (none || (st && st.problem) ? "warn-text" : "muted");
    setup.hidden = !(st && st.problem);  // the tool is not installed or not signed in: that is done on the Setup tab
    hint.show(p ? p.name : "");
    hint.hidden = hint.hidden || !usageLevel(usageOf(p ? p.name : ""));  // the header shows the usage; here only near a limit
  };

  // files: added several at a time or dropped on the composer, removed one by one
  const fileList = h("ul", {class: "chat-chips chat-files"});
  const drawFiles = () => fill(fileList, chat.files.map((f, i) => h("li", {class: "chat-chip"},
    h("span", {class: "chat-chip-name"}, f.name), h("span", {class: "small muted"}, fileSize(f.size)),
    h("button", {type: "button", class: "icon-btn line-icon danger", "aria-label": `${S("remove")}: ${f.name}`, title: S("remove"),
      onclick: () => {
        chat.files.splice(i, 1);
        drawFiles();
        say(chatFilesProblem() || "", true);  // "too many files" or a refusal no longer holds
        (fileList.querySelectorAll(".icon-btn")[i] || attach).focus();  // the button is gone: the next file's, else "attach"
      }}, icon("close")))));
  const addFiles = (files) => {
    for (const f of files) if (!chat.files.some((c) => c.name === f.name && c.size === f.size)) chat.files.push(f);
    drawFiles();
    say(chatFilesProblem() || "", true);
  };
  const native = h("input", {type: "file", multiple: true, class: "file-native", tabindex: "-1", "aria-hidden": "true",
    accept: ((INFO && INFO.file_formats) || []).map((f) => "." + f).join(","), onchange: () => { addFiles(native.files); native.value = ""; }});
  const attach = h("button", {type: "button", class: "btn chat-tool", "aria-label": S("chat_attach"), title: S("chat_attach"), onclick: () => native.click()}, icon("clip"));
  const clock = h("button", {type: "button", class: "btn chat-tool", "aria-label": S("chat_schedule"), title: S("chat_schedule"), onclick: chatScheduleForm}, icon("clock"));

  const status = h("p", {class: "small chat-status", role: "status", "aria-live": "polite"});
  const say = (message, bad) => { status.textContent = message; status.className = "small chat-status " + (bad ? "warn-text" : "muted"); status.hidden = !message; };
  say("");
  const send = h("button", {type: "button", class: "btn primary chat-send", "aria-label": S("chat_send"), onclick: () => { chatSend(); text.focus(); }},
    icon("send"), h("span", {}, S("chat_send")));
  const stop = h("button", {type: "button", class: "btn danger chat-send", hidden: true, onclick: async (e) => {
    await act(e.currentTarget, () => api("POST", `/api/chat/${chat.id}/cancel`, {}));
  }}, "■ " + S("chat_stop"));
  // Both buttons stay in the page: the one that is shown takes the focus of the one that is hidden.
  const drawSend = () => {
    const held = document.activeElement === send || document.activeElement === stop;
    send.hidden = chat.running;
    stop.hidden = !chat.running;
    send.disabled = chat.sending;
    if (held) (chat.running ? stop : send).focus();
  };

  const box = h("div", {class: "card chat-box"}, fileList, text,
    h("div", {class: "chat-bar"}, attach, native, picker, access, h("span", {class: "chat-acts"}, clock, send, stop)),
    folderRow, status);
  box.addEventListener("dragover", (e) => {
    if (![...(e.dataTransfer.items || [])].some((i) => i.kind === "file")) return;
    e.preventDefault();
    box.classList.add("drop-on");
  });
  box.addEventListener("dragleave", (e) => { if (!box.contains(e.relatedTarget)) box.classList.remove("drop-on"); });
  box.addEventListener("drop", (e) => {
    box.classList.remove("drop-on");
    if (!(e.dataTransfer.files || []).length) return;
    e.preventDefault();
    addFiles(e.dataTransfer.files);
  });
  chat.ui = {text, picker, sync, say, drawSend, drawFiles, grow,
    settings: () => ({access: access.value, folder: access.value === "chat" ? "" : folder.value.trim(), privacy: local.checked ? "local" : ""})};
  fill($("#chat-composer"), box, h("div", {class: "chat-foot"},
    h("label", {class: "check small chat-local", title: S("chat_local_hint")}, local, icon("kalkan"), h("span", {}, S("privacy_local_label"))),
    where, setup, hint, h("span", {class: "small muted chat-keys"}, S("chat_keys"))),
    INFO && !(INFO.providers || []).length ? h("p", {class: "small warn-text"}, S("no_providers")) : null);
  sync();
  drawFiles();
  drawSend();
  grow();
}

function chatFilesProblem() {
  const max = Math.min(CHAT_MAX_FILES, INFO.max_files);
  if (chat.files.length > max) return S("files_too_many", {max});
  const big = chat.files.find((f) => f.size > INFO.upload_limit_mb * 1024 * 1024);
  if (big) return S("file_too_large_ui", {name: big.name, limit: INFO.upload_limit_mb});
  if (chat.files.reduce((sum, f) => sum + f.size, 0) > INFO.files_limit_mb * 1024 * 1024) return S("files_too_large_ui", {limit: INFO.files_limit_mb});
  return null;
}

// The conversation of this screen on the server, with the composer's settings: made with the first message.
async function chatEnsure(model, epoch) {
  const want = chat.ui.settings();
  if (!chat.id) {
    const conv = await api("POST", "/api/chat", {model, ...want});
    if (epoch !== chat.epoch) return conv.id;  // the user left meanwhile: the message still goes to it
    chat.drafts.delete("");
    Object.assign(chat, {id: conv.id, conv});
    history.replaceState(null, "", "#chat/" + conv.id);  // no route(): the screen stays as it is
    state.hash = "chat/" + conv.id;
    chatDrawHead();
    return conv.id;
  }
  const conv = chat.conv, id = chat.id;
  if (want.access !== (conv.access || "chat") || want.folder !== (conv.folder || "") || want.privacy !== (conv.privacy || "")) {
    const saved = await api("PUT", `/api/chat/${id}`, want);
    if (epoch === chat.epoch) Object.assign(chat.conv, saved);
  }
  return id;
}

async function chatSend() {
  const ui = chat.ui;
  if (!ui || chat.sending || chat.running) return;
  const text = ui.text.value.trim(), model = ui.picker.read(), files = chat.files.slice();
  if (!text && !files.length) return;
  const problem = chatFilesProblem();
  if (problem) return ui.say(problem, true);
  const epoch = chat.epoch;
  if (!(await chatCloudOk(model)) || epoch !== chat.epoch) return;
  chat.sending = true;
  ui.drawSend();
  ui.say("");
  chatMarkLast();
  const made = !chat.id;
  let id = null;
  try {
    id = await chatEnsure(model, epoch);
    const ids = [];
    for (const file of files) {
      if (epoch === chat.epoch) ui.say(S("uploading", {name: file.name}));
      ids.push((await api("PUT", `/api/uploads?file=${encodeURIComponent(file.name)}`, undefined, file)).upload);
    }
    await api("POST", `/api/chat/${id}/messages`, {text, model, files: ids});
    remember("mehteran.chatModel", model);
    chat.drafts.delete(id);
    if (epoch !== chat.epoch) return;
    ui.text.value = "";
    ui.grow();
    chat.files = [];
    ui.drawFiles();
    ui.say("");
    chat.follow = true;
    chat.sending = false;
    chat.fastUntil = Date.now() + 3000;
    chatSetRunning(true);
    chatPollSoon(0);
    chatLoadList();
    pollActivity();
  } catch (err) {
    if (made && id) {  // the conversation was made for this message, which was refused: it is not left behind empty
      let gone = false;
      try { await api("DELETE", `/api/chat/${id}`, {}); gone = true; } catch { /* it stays, with what it holds */ }
      if (gone && epoch === chat.epoch && chat.id === id) {
        Object.assign(chat, {id: null, conv: null});
        history.replaceState(null, "", "#chat");
        state.hash = "chat";
        chat.drafts.delete(id);
        chat.drafts.set("", ui.text.value);
        chatDrawHead();
      }
    }
    if (epoch === chat.epoch) ui.say(err.message, true);
  } finally {
    chat.sending = false;
    if (chat.ui) chat.ui.drawSend();
    if (epoch === chat.epoch) chatMarkLast();
  }
}

// The clock: this message is sent to this conversation at set times (a schedule of the kind "prompt").
function chatScheduleForm() {
  const ui = chat.ui, prompt = ui.text.value.trim(), model = ui.picker.read(), epoch = chat.epoch;
  if (!prompt) { ui.say(S("chat_schedule_empty"), true); ui.text.focus(); return; }
  if (chat.files.length) { ui.say(S("chat_schedule_no_files"), true); return; }
  const dialog = $("#confirm-dialog");
  const rule = scheduleRule();  // history.js
  const name = h("input", {type: "text", id: "chat-sched-name", maxlength: 120, placeholder: prompt.slice(0, 60)});
  const status = h("p", {class: "small warn-text", role: "alert"});
  fill(dialog, h("form", {onsubmit: async (e) => {
    e.preventDefault();
    const button = $("button[type=submit]", e.currentTarget);
    status.textContent = "";
    let item;
    button.disabled = true;
    try {
      const body = {kind: "prompt", prompt, model, rule: rule.read(), name: name.value.trim()};
      // The composer's access, folder and privacy go with it: saved to this conversation, or given to the new one.
      if (chat.id && epoch === chat.epoch) body.conversation = await chatEnsure(model, epoch);
      else Object.assign(body, ui.settings());
      item = await api("POST", "/api/schedules", body);
    } catch (err) { status.textContent = err.message; return; }
    finally { button.disabled = false; }
    dialog.close();
    toast(S("schedule_saved", {when: fmtTime(item.next_at)}));
    if (epoch !== chat.epoch) return;
    ui.text.value = "";
    chat.drafts.delete(chat.id || "");
    ui.grow();
    if (!chat.id && item.conversation) go("chat/" + item.conversation); else chatLoadList();
  }},
  h("div", {class: "dialog-head"}, h("h3", {id: "confirm-title"}, S("chat_schedule_title"))),
  h("div", {class: "layout-body stack"},
    h("p", {class: "small muted"}, S("chat_schedule_lede", {model: chatModelName(model)})),
    h("blockquote", {class: "chat-quote", dir: "auto"}, prompt),
    h("div", {class: "stack sched-box"}, rule),
    h("label", {class: "fld-label", for: "chat-sched-name"}, S("schedule_name")), name,
    h("p", {class: "small muted"}, S("chat_schedule_hint")), status),
  h("div", {class: "dialog-foot row"}, h("button", {type: "button", class: "btn", onclick: () => dialog.close()}, S("cancel_action")),
    h("button", {type: "submit", class: "btn primary"}, icon("clock"), h("span", {}, S("schedule_save"))))));
  dialog.showModal();
}

// --- the memory: facts that every model gets ----------------------------------------------------------------------
// A suggested fact (a model proposed it after its turn read a file or a folder) waits for the user: it is listed
// first, with its tag and "Save".
async function openMemory() {
  const list = h("ul", {class: "memory-list"});
  const status = h("p", {class: "small warn-text", role: "alert"});
  const auto = h("input", {type: "checkbox", onchange: async () => {
    if (!(await act(auto, () => api("PUT", "/api/memory", {auto: auto.checked})))) auto.checked = !auto.checked;
  }});
  const text = h("input", {type: "text", id: "memory-new", maxlength: 500, dir: "auto", autocomplete: "off", placeholder: S("memory_add_placeholder")});
  const load = async () => {
    let data;
    try { data = await api("GET", "/api/memory"); } catch (err) { status.textContent = err.message; return; }
    auto.checked = Boolean(data.auto);
    const facts = data.facts || [];
    fill(list, facts.length ? [...facts.filter((f) => f.suggested === true), ...facts.filter((f) => f.suggested !== true)].map(row)
      : h("li", {class: "small muted"}, S("memory_none")));
  };
  // One change on the server, then the list again; a refusal is shown and nothing is drawn again. The list is new,
  // so the focus goes to what back() finds in it (the same fact's control), else to the field for a new fact.
  const change = async (call, back) => {
    status.textContent = "";
    try { await call(); } catch (err) { status.textContent = err.message; return false; }
    await load();
    ((back && back()) || text).focus();
    return true;
  };
  const control = (fact, name) => () => $(`[data-fact="${fact.id}"] .${name}`, list);
  const row = (fact) => {
    const line = h("span", {class: "memory-text", dir: "auto"}, fact.text);
    const on = h("input", {type: "checkbox", class: "memory-on", checked: fact.enabled !== false, "aria-label": S("memory_use_named", {text: fact.text}), title: S("memory_use"),
      onchange: async () => { if (!(await change(() => api("PUT", `/api/memory/${fact.id}`, {enabled: on.checked}), control(fact, "memory-on")))) on.checked = !on.checked; }});
    const edit = () => {
      const field = h("input", {type: "text", maxlength: 500, dir: "auto", value: fact.text, "aria-label": S("memory_fact")});
      fill(item, h("form", {class: "row memory-edit", onsubmit: (e) => {
        e.preventDefault();
        change(() => api("PUT", `/api/memory/${fact.id}`, {text: field.value.trim()}), control(fact, "memory-edit-open"));
      }}, field, h("button", {type: "submit", class: "btn small primary"}, S("save")),
        h("button", {type: "button", class: "btn small", onclick: load}, S("cancel_action"))));
      field.focus();
    };
    const suggested = fact.suggested === true;
    const item = h("li", {class: "memory-item" + (fact.enabled === false ? " off" : "") + (suggested ? " suggested" : ""), "data-fact": fact.id}, on,
      h("div", {class: "memory-main"}, line,
        h("span", {class: "small muted memory-sub"},
          suggested ? h("span", {class: "memory-tag"}, S("chat_memory_suggested")) : null,
          fact.source === "chat" ? (fact.conversation ? h("button", {type: "button", class: "linkish small", onclick: () => go("chat/" + fact.conversation)}, S("memory_from_chat"))
            : S("memory_from_chat")) : S("memory_from_you"),
          fact.local ? h("span", {class: "local-tag", title: S("memory_local_hint")}, S("memory_local")) : null),
        suggested ? h("div", {}, h("button", {type: "button", class: "btn small primary memory-save", "aria-label": `${S("save")}: ${fact.text}`,
          onclick: () => change(() => api("PUT", `/api/memory/${fact.id}`, {enabled: true}), control(fact, "memory-on"))}, S("save"))) : null),
      h("button", {type: "button", class: "icon-btn line-icon memory-edit-open", "aria-label": S("memory_edit_named", {text: fact.text}), title: S("edit"), onclick: edit}, icon("edit")),
      h("button", {type: "button", class: "icon-btn line-icon danger", "aria-label": S("memory_remove_named", {text: fact.text}), title: S("delete"), onclick: async () => {
        if (await askConfirm(S("memory_delete_title"), [fact.text, S("memory_delete_text")], S("delete"), true)) change(() => api("DELETE", `/api/memory/${fact.id}`, {}));
      }}, icon("trash")));
    return item;
  };
  openDrawer(
    h("div", {class: "drawer-head"}, h("h2", {id: "drawer-title"}, S("memory_title")),
      h("button", {type: "button", class: "icon-btn line-icon drawer-x", "aria-label": S("close"), title: S("close"), onclick: closeDrawer}, icon("close"))),
    h("p", {class: "drawer-desc"}, S("memory_about")),
    h("label", {class: "check"}, auto, h("span", {}, S("memory_auto"))),
    h("p", {class: "small muted memory-auto-note"}, S("memory_auto_note")),
    h("form", {class: "row memory-add", onsubmit: async (e) => {
      e.preventDefault();
      if (!text.value.trim()) return text.focus();
      if (await change(() => api("POST", "/api/memory", {text: text.value.trim()}))) text.value = "";
      text.focus();
    }}, h("label", {class: "visually-hidden", for: "memory-new"}, S("memory_fact")), text, h("button", {type: "submit", class: "btn primary"}, S("memory_add"))),
    status, list);
  await load();
}
