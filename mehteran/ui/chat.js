// Mehteran: the Chat tab (mehteran/chat.py, mehteran/chat_routes.py, mehteran/memory.py).
//   #chat           a new conversation: it is made on the server with its first message
//   #chat/<id>      one conversation
//   #chat/project/<id>   a new conversation in a project (projects.js)
// - The list on the left (GET /api/chat): grouped by day (today, yesterday, the last 7 and 30 days, older); a search in
//   the titles and, on the server, in the messages (POST /api/chat/search); a running dot, a clock mark for a
//   scheduled one, rename, delete.
// - The thread: the user's messages as plain text, with "copy", and "Edit" on the last one (POST .../retry with the new
//   text); a model's reply through Markdown.render (a code block gets its language and "copy"), with the model that
//   wrote it, its time, the tools it used, the facts it saved to the memory, "copy" and "Try again with…" on the last
//   one. "Export" downloads the conversation as Markdown.
// - Keys: Esc stops a reply; Ctrl/⌘+Shift+O starts a new chat; Ctrl/⌘+K searches; ↑ in an empty composer edits the
//   last message; a letter typed outside a field goes to the composer. Files can be pasted or dropped on the chat.
// - A reply streams by offset polling (POST /api/chat/<id>/state, every 150 ms while it is written): one element is
//   kept for the text that arrives; it is shown a little more on each frame. The kös player at the end moves when
//   the text pauses. The thread follows the end only while the user is at the end.
// - The look is that of the chat apps people use every day (style.css): a grey side list, one column, grey bubbles for
//   the user, a round composer, the model picker in the head.
// - The composer: the model of this turn, in the head (it can change on every turn: the new model gets the earlier
//   turns; "only models on this computer" is in its panel); "+" for files, the team, a question to other models, a
//   schedule (POST /api/schedules, kind "prompt") and what the tool may do (chat, read a folder, edit it). A choice that
//   is on shows as a pill in the composer.
// - Team mode (chat.py, team.py): with "Team" on, the chosen model is the Mehterbaşı. Its first reply is a plan that
//   waits under the message ("Start the plan": POST /api/chat/<id>/team, which drops it as a retry drops a reply);
//   while the team works, the state gives the phase and each task's state; the answer carries every task's result.
// - The memory drawer (GET/POST/PUT/DELETE /api/memory): facts that every model gets.
// Loaded before app.js; it uses app.js's helpers (h, S, api, ...) only when called. route() calls chatLeave(), which
// stops the timers; every answer that comes later is dropped by its epoch.
"use strict";

// The access levels of a tool (chat.py ACCESS); "run": it can also run commands (providers/command_guard.py).
const CHAT_ACCESS = ["chat", "read", "edit", "run"];
// The modes of the composer's mode picker, from the narrowest, as {access, commands} of a conversation (chat.py COMMAND_MODES):
// plan reads and plans; manual asks for each file change and command; accept changes files and asks for commands; auto asks for
// neither when the command is known to be harmless (command_guard.py known_safe()), and asks for any other.
const CHAT_MODES = ["chat", "read", "plan", "manual", "accept", "auto"];
const CHAT_MODE_RIGHTS = {chat: ["chat", ""], read: ["read", ""], plan: ["read", "plan"], manual: ["edit", "manual"], accept: ["edit", "ask"], auto: ["edit", "auto"]};
// The mode of a conversation or a project ("edit" without commands is "accept": its tool cannot run commands, or may not).
function chatModeOf(conv) {
  if (conv.access === "read") return conv.commands === "plan" ? "plan" : "read";
  if (conv.access === "edit") return {manual: "manual", auto: "auto"}[conv.commands] || "accept";
  return "chat";
}
const CHAT_MAX_FILES = 10;  // chat.py: files per message
const CHAT_MAX_TEXT = 200_000;  // chat.py: characters per message
const CHAT_RENDER_MS = 40;   // the shortest time between two Markdown drawings of a streaming reply
const CHAT_REVEAL_FRAMES = 9;  // a piece that arrives is shown over about this many frames (one poll at 60 fps)

const chat = {id: null, conv: null, list: [], access: {}, listKey: null, query: "", messages: [], lastId: 0,
  queues: new Map(),
  running: false, sending: false, liveInput: "", offset: 0, text: "", shown: 0, stream: null, poll: null, reveal: 0, renderedAt: 0,
  asking: false, again: false, epoch: 0, fastUntil: 0, follow: true, top: 0, files: [], drafts: new Map(), ui: null, col: null, title: null, clock: null, ready: false,
  found: null, foundFor: "", searchTimer: 0, pointerOpen: false, project: null, projects: null, projectRoot: "", vscode: false};

// A time of the server: seconds since 1970, or a date text.
const chatTime = (value) => (typeof value === "number" ? fmtTime(value) : value ? fmtTime(Date.parse(value) / 1000) : "");
const chatAccessLabel = (level) => (level === "run" ? S("chat_access_run") : level === "edit" ? S("chat_access_edit") : level === "read" ? S("chat_access_read") : S("chat_access_chat"));
// The level of a conversation or a project as the page names it ("run" for "edit" with commands).
const chatLevelOf = (conv) => (conv.access === "edit" && conv.commands ? "run" : conv.access);
const chatName = (conv) => conv.title || S("chat_untitled");
// The unsent text of a new conversation is kept for each project on its own.
const chatDraftKey = () => chat.id || (chat.project ? "project/" + chat.project : "");

// The configured provider of a model name ("claude/sonnet@high" -> claude), or null.
function chatProvider(model) {
  const name = canonicalProvider(String(model || "").split("@")[0].split("/")[0]);
  return ((INFO && INFO.providers) || []).find((p) => p.name === name) || null;
}

// Ollama runs a model named "…:cloud" or "…-cloud" on its own servers (providers/ollama.py is_cloud).
const chatCloudName = (model) => /(^|-)cloud$/.test(String(model || "").split("@")[0].split(":").slice(1).pop() || "");
function chatIsLocal(model) {
  const p = chatProvider(model);
  // without a model it is the tool's default one, which the server knows
  return Boolean(p && p.local) && !chatCloudName(model) && (String(model).includes("/") || (providerInfo(p.name) || p).local);
}

// Where a choice of the picker goes now: {provider, local, label}. An `auto` kind is the model it would use now.
function chatTarget(model) {
  if (AUTO_KINDS.includes(model)) {
    const chosen = autoChoice(model);
    const label = S("auto_kind_" + model.replace(":", "_"));
    if (!chosen) return {provider: null, local: model === "auto:local", label, name: ""};
    return {provider: chatProvider(chosen.name), local: Boolean(chosen.local), label: chosen.name, name: chosen.name};
  }
  const provider = chatProvider(model);
  return {provider, local: chatIsLocal(model), label: provider && !(provider.local && chatCloudName(model)) ? provider.label || provider.name : String(model), name: String(model || "")};
}

// A local model that cannot call tools (chat.py can_use_tools) only chats: its name, or "" for any other choice.
function chatNoTools(target) {
  const name = target.name.split("@")[0], full = name.split("/").pop().includes(":") ? name : name + ":latest";
  return (chat.noTools || []).includes(full) ? name.split("/").slice(1).join("/") : "";
}

// What the choice may do with files ("chat", "read", "edit", and "run" where its tool can run commands).
function chatLevels(target) {
  const levels = (target.provider && !chatNoTools(target) && chat.access[target.provider.name]) || ["chat"];
  return levels.includes("edit") && (chat.commandTools || []).includes(target.provider.name) ? [...levels, "run"] : levels;
}

// As chatTarget, for a turn that works in a folder: "Automatic" takes a tool that can (chat.py _model does the same).
function chatTargetFor(model, access) {
  const target = chatTarget(model), can = (p) => Boolean(p) && (chat.access[p.name] || []).includes(access);
  if (access === "chat" || !AUTO_KINDS.includes(model) || chatLevels(target).includes(access)) return target;
  const other = ((INFO && INFO.providers) || []).find((p) => {
    const st = providerInfo(p.name);
    return can(p) && p !== target.provider && st && !st.problem && (model !== "auto:local" || p.local);
  });
  return other ? {provider: other, local: Boolean(other.local), label: other.name, name: other.name} : target;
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

// --- the model of a turn: the tools with their models, and the thinking level ------------------------------------
// read(): "auto…" or "<provider>[/<model>][@<effort>]". setLocal(true): only the models on this computer.
// The two selects hold the choice; what the user sees is a button with the tool's tile, and a panel with the
// `auto` kinds, every tool with its models, and the thinking level of the chosen tool.
// onLocal (the composer's picker): the panel starts with the switch "only models on this computer", and the button
// shows the shield while it is on; onLocal(on) is called when the user turns it. setNote(text): a line over the
// panel's choices (the composer's: which tool "Automatic" takes now, and where the text goes).
function chatModelPicker(value, onChange, onLocal) {
  const providers = (INFO && INFO.providers) || [];
  const [startModel, startEffort = ""] = String(value || "auto").split("@");
  const model = h("select", {class: "chat-pick-model", tabindex: "-1"});
  const effort = h("select", {class: "chat-pick-effort", tabindex: "-1"});
  let localOnly = false, marked = "", autos = AUTO_KINDS, tools = providers;
  let beforeLocal = null;  // {model, effort} that "only models on this computer" replaced: given back when it is unticked
  let lead = false;  // the composer's team is on: the choice is the Mehterbaşı, and the button says so
  let note = "";
  // a tool that is not installed or not signed in says so, as in the run form
  const problem = (p) => { const st = providerInfo(p.name); return st && st.problem ? S(st.problem) : ""; };
  const marks = () => LANG + providers.map(problem).join("|");
  const autoLabel = (k) => S("auto_kind_" + k.replace(":", "_"));
  const button = h("button", {type: "button", class: "chat-pick-btn", "aria-haspopup": "dialog", "aria-expanded": "false"});
  const panel = h("div", {class: "chat-pick-panel", role: "dialog", "aria-label": S("model"), hidden: true});
  const wrap = h("span", {class: "chat-pick"}, button, panel, h("span", {hidden: true}, model, effort));
  // the tile of a tool in its colour with its instrument (as over a reply); Mehteran's mark for an `auto` kind
  const tile = (p) => {
    const tone = chatTone(p), label = p ? p.label || p.name : "";
    return h("span", {class: "chat-tile " + (p ? tone || "other" : "auto"), "aria-hidden": "true"},
      !p ? h("img", {src: "/icon.svg", alt: ""}) : CHAT_INSTRUMENTS[tone] ? icon(CHAT_INSTRUMENTS[tone]) : label.charAt(0).toLocaleUpperCase(LANG));
  };
  const drawButton = () => {
    const v = model.value, auto = AUTO_KINDS.includes(v), p = auto ? null : chatProvider(v);
    const name = auto ? autoLabel(v) : p ? p.label || p.name : v;
    const rest = auto ? "" : v.split("/").slice(1).join("/");
    const level = !effort.hidden && effort.value ? S("effort_" + effort.value) : "";
    const shield = onLocal && localOnly;
    fill(button, tile(p), lead ? chatLeadTag() : null, h("span", {class: "chat-pick-name"}, name), rest ? h("span", {class: "mono chat-pick-sub"}, rest) : null,
      level ? h("span", {class: "chat-pick-sub"}, level) : null,
      shield ? h("span", {class: "chat-pick-shield", title: S("privacy_local_label")}, icon("kalkan")) : null,
      h("span", {class: "chat-pick-caret", "aria-hidden": "true"}, "▾"));
    button.setAttribute("aria-label", `${lead ? S("chat_team_lead") : S("model")}: ${[name, rest, level, shield ? S("privacy_local_label") : ""].filter(Boolean).join(", ")}`);
    button.title = [name, rest, level].filter(Boolean).join(" · ");
  };
  const drawModels = (keep) => {
    autos = localOnly ? ["auto:local"] : AUTO_KINDS;
    tools = providers.filter((p) => !localOnly || p.local);
    marked = marks();
    fill(model, autos.map((k) => h("option", {value: k}, autoLabel(k))),
      tools.map((p) => [h("option", {value: p.name}, p.label || p.name), (p.models || []).map((m) => h("option", {value: `${p.name}/${m}`}, m))]));
    // a model the conversation used that the tool does not list (any more): kept as one more choice
    const has = (name) => [...model.options].some((o) => o.value === name);
    if (keep && !has(keep) && tools.includes(chatProvider(keep))) model.appendChild(h("option", {value: keep}, keep));
    model.value = has(keep) ? keep : autos[0];
    drawButton();
  };
  const drawEfforts = (keep) => {
    const p = AUTO_KINDS.includes(model.value) ? null : chatProvider(model.value);
    const efforts = (p && p.efforts) || [];
    fill(effort, h("option", {value: ""}, S("effort_default")), efforts.map((e) => h("option", {value: e}, S("effort_" + e))));
    effort.value = efforts.includes(keep) ? keep : "";
    effort.hidden = !efforts.length;
    drawButton();
  };

  // the panel: one press chooses a model and closes it; the thinking level changes in place
  const choose = (v) => { model.value = v; model.dispatchEvent(new Event("change")); close(true); };
  const option = (v, label, mono) => h("button", {type: "button", class: "chat-pick-opt" + (mono ? " mono" : ""),
    "aria-pressed": String(model.value === v), onclick: () => choose(v)}, label);
  const drawPanel = () => {
    const extra = [...model.options].map((o) => o.value).filter((v) => v.includes("/"));
    const levels = effort.hidden ? [] : [...effort.options].map((o) => o.value);
    // a switch, not a checkbox: the panel's arrow keys walk its buttons
    const local = onLocal ? h("div", {class: "chat-pick-sec chat-pick-local"},
      h("button", {type: "button", role: "switch", class: "chat-pick-switch", "aria-checked": String(localOnly), "aria-describedby": "chat-pick-local-note",
        onclick: () => {
          onLocal(!localOnly);
          drawPanel();
          place();
          panel.querySelector(".chat-pick-switch").focus();
        }}, icon("kalkan"), h("span", {}, S("privacy_local_label")), h("span", {class: "chat-switch", "aria-hidden": "true"})),
      h("p", {class: "small muted", id: "chat-pick-local-note"}, S("chat_local_hint"))) : null;
    fill(panel, note ? h("p", {class: "small muted chat-pick-note"}, note) : null, local,
      h("div", {class: "chat-pick-sec"}, h("div", {class: "chat-pick-head"}, tile(null), h("span", {class: "chat-pick-title"}, S("auto_group"))),
        // under the heading "Automatic", "Automatic · fast" is "fast" (every language writes it so; else as it is)
        h("div", {class: "chat-pick-opts"}, autos.map((k) => {
          const base = autoLabel("auto") + " · ", label = autoLabel(k);
          return option(k, label.startsWith(base) ? label.slice(base.length) : label);
        }))),
      tools.map((p) => {
        const bad = problem(p);
        const models = extra.filter((v) => chatProvider(v) === p);
        return h("div", {class: "chat-pick-sec" + (bad ? " off" : "")},
          h("div", {class: "chat-pick-head"}, tile(p), h("span", {class: "chat-pick-title"}, p.label || p.name),
            p.local ? h("span", {class: "local-tag"}, S("local")) : null, bad ? h("span", {class: "small warn-text"}, bad) : null),
          h("div", {class: "chat-pick-opts"}, option(p.name, S("default")),
            models.map((v) => option(v, v.split("/").slice(1).join("/"), true))));
      }),
      levels.length ? h("div", {class: "chat-pick-sec chat-pick-levels", role: "group", "aria-label": S("effort")},
        h("div", {class: "chat-pick-head"}, h("span", {class: "chat-pick-title"}, S("effort"))),
        h("div", {class: "chat-pick-opts"}, levels.map((e) => h("button", {type: "button", class: "chat-pick-opt", "data-level": e,
          "aria-pressed": String(effort.value === e), onclick: () => {
            effort.value = e;
            effort.dispatchEvent(new Event("change"));
            drawPanel();
            panel.querySelector(`[data-level="${e}"]`).focus();
          }}, e ? S("effort_" + e) : S("default"))))) : null);
  };
  // Fixed on the page next to the button, where there is more room (the composer is at the bottom): the panel is
  // not cut by the thread or a dialog around it.
  const place = () => {
    const r = button.getBoundingClientRect(), width = Math.min(380, innerWidth - 16);
    const rtl = getComputedStyle(button).direction === "rtl";
    const left = Math.max(8, Math.min(rtl ? r.right - width : r.left, innerWidth - width - 8));
    const above = r.top - 14, below = innerHeight - r.bottom - 14, up = above > below;
    Object.assign(panel.style, {width: `${width}px`, left: `${left}px`, maxHeight: `${Math.min(460, up ? above : below)}px`,
      top: up ? "auto" : `${r.bottom + 6}px`, bottom: up ? `${innerHeight - r.top + 6}px` : "auto"});
  };
  const outside = (e) => { if (!wrap.contains(e.target)) close(false); };
  const onResize = () => close(false);
  // the page or the thread scrolled (also by itself, while a reply is written): the panel goes with the button
  const onScroll = (e) => { if (!panel.contains(e.target)) place(); };
  function close(focus) {
    if (panel.hidden) return;
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
    document.removeEventListener("pointerdown", outside, true);
    removeEventListener("resize", onResize);
    document.removeEventListener("scroll", onScroll, true);
    if (focus) button.focus();
  }
  const open = () => {
    drawPanel();
    panel.hidden = false;
    button.setAttribute("aria-expanded", "true");
    place();
    document.addEventListener("pointerdown", outside, true);
    addEventListener("resize", onResize);
    document.addEventListener("scroll", onScroll, true);
    (panel.querySelector('.chat-pick-opt[aria-pressed="true"]') || panel.querySelector("button")).focus();
  };
  button.addEventListener("click", () => (panel.hidden ? open() : close(true)));
  panel.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(true); return; }
    const step = {ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1}[e.key];
    if (!step) return;
    e.preventDefault();
    const all = [...panel.querySelectorAll("button")];
    const rtl = getComputedStyle(panel).direction === "rtl" && (e.key === "ArrowLeft" || e.key === "ArrowRight") ? -1 : 1;
    all[(all.indexOf(document.activeElement) + step * rtl + all.length) % all.length].focus();
  });
  panel.addEventListener("focusout", (e) => { if (e.relatedTarget && !wrap.contains(e.relatedTarget)) close(false); });

  wrap.read = () => model.value + (effort.value && !effort.hidden ? "@" + effort.value : "");
  wrap.isLocal = () => localOnly;
  wrap.setLocal = (on) => {
    if (on === localOnly) return;
    localOnly = on;
    const was = {model: model.value, effort: effort.value}, back = !on && beforeLocal;
    drawModels(back ? back.model : was.model);  // a choice that is no longer in the list falls back to the first `auto`
    drawEfforts(back && model.value === back.model ? back.effort : was.effort);
    beforeLocal = on && model.value !== was.model ? was : null;
    drawButton();
  };
  // the tools' state came or changed: the marks again, the choice stays (not while the panel is open)
  wrap.refresh = () => { if (marks() !== marked && panel.hidden) drawModels(model.value); };
  wrap.setLead = (on) => { if (on !== lead) { lead = on; drawButton(); } };
  wrap.setNote = (text) => { note = text; };  // shown the next time the panel is drawn
  model.addEventListener("change", () => { beforeLocal = null; drawEfforts(effort.value); if (onChange) onChange(); });
  effort.addEventListener("change", () => { beforeLocal = null; drawButton(); if (onChange) onChange(); });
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
  for (const slot of document.querySelectorAll("[data-chat-icon]")) slot.appendChild(icon(slot.dataset.chatIcon));
  $("#chat-new").addEventListener("click", () => go("chat"));
  $("#chat-filter").addEventListener("input", (e) => { chat.query = e.target.value; chatDrawList(); chatSearchSoon(); });
  document.addEventListener("keydown", chatKeys);
  // files dropped anywhere on the chat go to the composer
  const main = $(".chat-main");
  const hasFiles = (e) => [...(e.dataTransfer.items || [])].some((i) => i.kind === "file");
  main.addEventListener("dragover", (e) => {
    if (!chat.ui || !hasFiles(e)) return;
    e.preventDefault();
    chat.ui.box.classList.add("drop-on");
  });
  main.addEventListener("dragleave", (e) => { if (chat.ui && !main.contains(e.relatedTarget)) chat.ui.box.classList.remove("drop-on"); });
  main.addEventListener("drop", (e) => {
    if (!chat.ui) return;
    chat.ui.box.classList.remove("drop-on");
    if (!(e.dataTransfer.files || []).length) return;
    e.preventDefault();
    chat.ui.addFiles(e.dataTransfer.files);
    chat.ui.text.focus();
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

const CHAT_MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
// A shortcut as the user's keyboard writes it: "⌘⇧O" on a Mac, "Ctrl+Shift+O" elsewhere.
const chatKeyName = (key, shift) => (CHAT_MAC ? `⌘${shift ? "⇧" : ""}${key}` : `Ctrl+${shift ? "Shift+" : ""}${key}`);

// The Chat tab's keys, while it is shown and no dialog is open. A key that a field, the model panel or the list's
// drawer uses (Escape there) is theirs: they stop it or handle it before it gets here.
function chatKeys(e) {
  if (state.tab !== "chat" || !chat.ui || e.defaultPrevented || document.querySelector("dialog[open]")) return;
  const mod = CHAT_MAC ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey;
  const key = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if (mod && e.shiftKey && !e.altKey && key === "o") { e.preventDefault(); go("chat"); return; }
  if (mod && !e.shiftKey && !e.altKey && key === "k") {
    e.preventDefault();
    if (sideOver()) sideDrawer(true);  // live.js: the list is in a drawer there
    else if (document.body.classList.contains("side-closed")) $("#side-toggle").click();
    $("#chat-filter").focus();
    $("#chat-filter").select();
    return;
  }
  const field = e.target.closest && e.target.closest("input, textarea, select, [contenteditable], .chat-pick-panel, .chat-menu");
  if (key === "Escape" && chat.running && !document.body.classList.contains("side-open") && (!field || field === chat.ui.text)) {
    e.preventDefault();
    chat.ui.stop();
    return;
  }
  // a letter typed while the page (not a field or a button's own key) has the focus: it is written in the composer
  if (!field && !mod && !e.ctrlKey && !e.metaKey && !e.altKey && e.key.length === 1 && e.key !== " "
      && (e.target === document.body || e.target.closest("#chat-thread"))) chat.ui.text.focus();
}

// The search in the messages: asked once the user stops typing; the titles are searched at once on the page.
function chatSearchSoon() {
  clearTimeout(chat.searchTimer);
  const q = chat.query.trim();
  if (q.length < 2) { chat.found = null; chat.foundFor = ""; return; }
  chat.searchTimer = setTimeout(async () => {
    let data;
    try { data = await api("POST", "/api/chat/search", {q}); } catch { return; }
    if (chat.query.trim() !== q || state.tab !== "chat") return;  // the user typed on meanwhile
    chat.found = new Map((data.found || []).map((f) => [f.id, f.snippet]));
    chat.foundFor = q;
    chatDrawList();
  }, 250);
}

// route() calls it on every change of the address: no timer of the Chat tab goes on, and no late answer is used.
function chatLeave() {
  clearTimeout(chat.poll);
  cancelAnimationFrame(chat.reveal);
  Object.assign(chat, {poll: null, reveal: 0, epoch: chat.epoch + 1, asking: false, again: false, liveInput: "", stream: null, offset: 0, text: "", shown: 0});
}

async function showChat(parts) {
  chatSetUp();
  const project = parts[0] === "project" ? parts[1] || null : null;
  const id = project ? null : parts[0] || null, epoch = chat.epoch;
  // The same screen drawn again (another language, a second click on it): what the composer holds unsent stays.
  const kept = id === chat.id && project === chat.project && chat.ui ? {model: chat.ui.picker.read(), ...chat.ui.settings(), files: chat.files} : null;
  if (kept && chat.wantModel) kept.model = chat.wantModel;  // "Chat" on a model of the Setup tab (setup.js: chatButton)
  chat.wantModel = null;
  Object.assign(chat, {id, project, conv: null, messages: [], lastId: 0, sentId: 0, running: false, files: kept ? kept.files : [], follow: true});
  chatLoadList();  // the list and the thread come on their own
  loadUsage();
  // the composer and the head need the project's name, folder and rights; it may be made in another tab after the last read
  if (!chat.projects || (project && !projectById(project))) await projectsLoad();
  if (epoch !== chat.epoch) return;
  if (project && !projectById(project)) return go("chat");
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
    fill($("#chat-composer"));
    chat.ui = null;
    chatDrawHead();
    $(".chat-main").classList.remove("fresh");
    fill($("#chat-thread"), h("div", {class: "chat-col"}, problemsBox(err),
      h("div", {}, h("button", {type: "button", class: "btn", onclick: () => go("chat")}, S("chat_new")))));
    return;
  }
  const known = await facts;
  if (epoch !== chat.epoch) return;
  chat.conv = data.conversation;
  chat.running = Boolean(data.running);
  chatDrawHead();
  chatDrawList();  // its project is open in the list
  chatDrawComposer(kept);  // first: "Try again with…" under the last reply starts from the composer's model
  chatDrawThread(data.messages || [], known);
  chatPollSoon(0);
  // opened with a click (not with the keyboard in the list, where the user goes on): the next message can be typed
  const at = document.activeElement;
  if (matchMedia("(pointer: fine)").matches && (chat.pointerOpen || !at || at === document.body || !at.closest(".tabs, #chat-side"))) {
    chat.ui.text.focus({preventScroll: true});  // not on a touch screen, where it would open the keyboard
  }
  chat.pointerOpen = false;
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
  try { [data] = await Promise.all([api("GET", "/api/chat"), projectsLoad()]); }
  catch (err) {
    if (state.tab === "chat" && !chat.list.length) fill($("#chat-list"), h("li", {class: "small warn-text chat-list-note"}, err.message));
    return;
  }
  if (state.tab !== "chat") return;
  chat.list = data.conversations || [];
  chat.access = data.access || {};
  chat.commandTools = data.commands || [];
  chat.manualTools = data.manual || [];  // the tools that can wait before each file change ("Manual")
  chat.unaskedTools = data.unasked || [];  // the tools that run commands without a question: they change no files where commands are off
  chat.accessTool = data.access_tool || {};
  chat.sandboxSystem = data.sandbox === true;  // the commands' sandbox is there on this system (macOS)
  chat.noTools = data.no_tools || [];
  chat.connections = data.connections || [];
  chat.connectors = data.tools || [];
  chat.skills = data.skills || [];
  document.querySelectorAll(".chat-skill-draft").forEach((row) => row.look());  // a card can be drawn before this list comes
  chatDrawList();
  const start = $(".project-start"), project = projectNow();  // its files may have changed since the projects were read
  if (start && project) {
    const now = projectStart(project);
    if (now.outerHTML !== start.outerHTML) start.replaceWith(now);
  }
  const mine = chat.list.find((c) => c.id === chat.id);
  if (mine && chat.conv) {  // the title made from the first message; a schedule made for it
    Object.assign(chat.conv, {title: mine.title, schedule: mine.schedule});
    if (chat.title) chat.title.textContent = chatName(mine);
    if (chat.clock) chat.clock.hidden = !mine.schedule;
  }
  if (chat.ui) chat.ui.sync();
}

// Drawn again only when a row changed, so that the keyboard focus in the list stays where it is.
// The group of a conversation in the list, by the day it last changed: today, yesterday, the last 7 or 30 days, older.
function chatGroup(updated) {
  const day = new Date(); day.setHours(0, 0, 0, 0);
  const at = updated * 1000, start = day.getTime(), DAY = 86400000;
  return at >= start ? "today" : at >= start - DAY ? "yesterday" : at >= start - 6 * DAY ? "week" : at >= start - 29 * DAY ? "month" : "older";
}

function chatDrawList() {
  const raw = chat.query.trim(), q = fold(raw);
  // a title matches at once; a message once the server answered for this query (its words, in any order)
  const found = q && chat.foundFor === raw ? chat.found : null;
  const rows = chat.list.filter((c) => !q || fold(chatName(c)).includes(q) || (found && found.has(c.id)));
  const key = [LANG, chat.id, q, found ? found.size : -1, chatGroup(Date.now() / 1000 - 1), (projectNow() || {}).id, projectListKey(), JSON.stringify(chat.projects),
    ...rows.map((c) => [c.id, c.title, c.updated, c.running ? 1 : 0, c.schedule ? 1 : 0].join(":"))].join("|");
  if (key === chat.listKey) return;
  chat.listKey = key;
  const row = (c) => {
    const active = c.id === chat.id, name = chatName(c);
    const snippet = found && found.get(c.id);
    return h("li", {class: "chat-row" + (active ? " active" : ""), "data-id": c.id},
      h("button", {type: "button", class: "chat-row-open", "aria-current": active ? "true" : null, title: chatTime(c.updated),
        onclick: (e) => { chat.pointerOpen = e.detail > 0; go("chat/" + c.id); }},
        h("span", {class: "chat-row-line"}, h("span", {class: "chat-row-title", dir: "auto"}, name),
          c.running ? h("span", {class: "dot", role: "img", "aria-label": S("chat_row_writing"), title: S("chat_row_writing")}) : null,
          c.schedule ? h("span", {class: "chat-clock", role: "img", "aria-label": S("chat_scheduled"), title: S("chat_scheduled")}, icon("clock")) : null),
        snippet ? h("span", {class: "small chat-row-snippet", dir: "auto"}, snippet) : null),
      h("span", {class: "chat-row-acts"},
        h("button", {type: "button", class: "chat-icon", "aria-label": S("chat_rename_named", {name}), title: S("chat_rename"),
          onclick: () => chatRename(c)}, icon("edit")),
        h("button", {type: "button", class: "chat-icon danger", "aria-label": S("chat_delete_named", {name}), title: S("delete"),
          onclick: (e) => chatDelete(e.currentTarget, c)}, icon("trash"))));
  };
  // the focus in a row (its title, toggle, rename or delete) is put back on the same button of the new row
  const headHeld = document.activeElement && document.activeElement.id === "chat-projects-toggle";
  const held = document.activeElement && document.activeElement.closest("#chat-list .chat-row");
  const at = held ? [...held.querySelectorAll("button")].indexOf(document.activeElement) : -1;
  // without a search the rows are grouped under their day; a search lists what it found, newest first
  let last = "";
  const known = new Set((chat.projects || []).map((p) => p.id));
  const free = rows.filter((c) => !known.has(c.project));  // the chats of a project are under it
  const grouped = q ? rows.map(row) : free.map((c) => {
    const group = chatGroup(c.updated), head = group !== last;
    last = group;
    return [head ? h("li", {class: "chat-group", role: "presentation"}, h("h3", {}, S("chat_group_" + group))) : null, row(c)];
  });
  fill($("#chat-list"), q ? null : projectRows(rows, row), rows.length ? grouped
    : h("li", {class: "small muted chat-list-note", role: "status"}, S(q ? "chat_no_match" : "chat_none")));
  if (headHeld) $("#chat-projects-toggle")?.focus();
  else {
    const again = held && held.dataset.id && $(`#chat-list .chat-row[data-id="${held.dataset.id}"]`);
    const target = again && again.querySelectorAll("button")[at];
    if (target) target.focus();
  }
}

// pollActivity (live.js) gives the conversations that are being answered now. The list is read again when it
// marks other ones as "writing…" (a reply ended in a conversation that is not open), and on the slow check, when
// nothing works (a scheduled message came and went in between).
function chatActivity(chats, idle) {
  // a reply that ended in a conversation that is not on the screen; the open one is followed by chatApply
  const writing = chats.map((c) => c.id);
  for (const id of chat.writing || []) if (!writing.includes(id) && !(state.tab === "chat" && chat.id === id)) bandCall(id);
  chat.writing = writing;
  if (state.tab !== "chat" || !chat.ready) return;
  const ids = (rows) => rows.map((c) => c.id).sort().join();
  if (idle || ids(chats) !== ids(chat.list.filter((c) => c.running))) chatLoadList();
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
  chat.queues.delete(conv.id);
  toast(S("chat_deleted"));
  if (conv.id === chat.id) go("chat"); else chatLoadList();
}

// --- the head of the thread: export, rename, delete, the memory ----------------------------------------------------
function chatDrawHead() {
  const conv = chat.conv, project = projectNow();
  $("#chat-new").title = `${S("chat_new")} (${chatKeyName("O", true)})`;
  $("#chat-filter").title = `${S("chat_filter")} (${chatKeyName("K")})`;
  chat.title = h("h2", {class: "chat-title", dir: "auto"}, conv ? chatName(conv) : S("chat_new_title"));
  // a scheduled conversation: its schedules are in the Runs tab's list
  chat.clock = h("button", {type: "button", class: "linkish small chat-head-clock", hidden: !(conv && conv.schedule),
    "aria-label": S("chat_scheduled"), title: S("chat_scheduled"), onclick: () => go("runs")}, icon("clock"), h("span", {}, S("chat_scheduled")));
  fill($("#chat-head"),
    chat.title, project ? projectHead(project) : null, chat.clock, h("span", {class: "grow"}),
    conv ? h("button", {type: "button", class: "chat-icon", "aria-label": S("chat_export"), title: S("chat_export"),
      onclick: chatExport}, icon("download")) : null,
    conv ? h("button", {type: "button", class: "chat-icon", "aria-label": S("chat_rename"), title: S("chat_rename"),
      onclick: () => chatRename(conv)}, icon("edit")) : null,
    conv ? h("button", {type: "button", class: "chat-icon danger", "aria-label": S("chat_delete_named", {name: chatName(conv)}),
      title: S("delete"), onclick: (e) => chatDelete(e.currentTarget, conv)}, icon("trash")) : null,
    h("button", {type: "button", class: "chat-icon chat-memory-open", "aria-label": S("memory_title"), title: S("memory_title"), onclick: openMemory},
      icon("memory"), h("span", {}, S("memory_title"))));
}

// "Export": the conversation as a Markdown file, as it is shown (a reply that is being written is not in it yet).
function chatExport() {
  const conv = chat.conv;
  if (!conv) return;
  const parts = [`# ${chatName(conv)}`];
  for (const m of chat.messages) {
    const files = (m.files || []).map((f) => `- ${f.name}`).join("\n");
    if (m.role === "user") parts.push(`## ${S("chat_you")} · ${chatTime(m.created)}`, m.text, files);
    else if (m.team && (m.team.status === "proposed" || m.team.status === "dismissed")) continue;
    else parts.push(`## ${chatModelName(String(m.model || "").split("@")[0]) || S("chat_model_unknown")} · ${chatTime(m.created)}`,
      m.status === "failed" ? `> ${m.error || S("chat_failed")}` : m.text, files);
  }
  const blob = new Blob([parts.filter(Boolean).join("\n\n") + "\n"], {type: "text/markdown;charset=utf-8"});
  const link = h("a", {href: URL.createObjectURL(blob), download: `${(conv.title || "chat").replace(/[\\/:*?"<>|\x00-\x1f]+/g, " ").trim().slice(0, 80) || "chat"}.md`});
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
}

// --- the thread ---------------------------------------------------------------------------------------------------
// The memory's facts now (id -> fact), or null when they cannot be read: a reply drawn again shows what became of
// the facts it saved since (removed, or saved by the user).
async function chatFacts() {
  try { return new Map(((await api("GET", "/api/memory")).facts || []).map((f) => [f.id, f])); } catch { return null; }
}

function chatDrawThread(messages, facts) {
  Object.assign(chat, {messages: [], lastId: 0, stream: null, offset: 0, text: "", shown: 0});
  chat.col = h("div", {class: "chat-col"});
  fill($("#chat-thread"), chat.col);
  $("#chat-jump").hidden = true;
  $(".chat-main").classList.toggle("fresh", !messages.length);
  if (messages.length) chatAppend(messages, facts);
  else if (projectNow()) chat.col.appendChild(projectStart(projectNow()));
  else chat.col.appendChild(h("div", {class: "chat-empty"}, h("h2", {}, S("chat_empty_title")),
    h("p", {class: "visually-hidden"}, S("chat_empty_text"), " ", S("chat_keys"))));
  if (messages.length) chatFollow(); else $("#chat-thread").scrollTop = 0;  // an empty thread shows its start
}

// facts: the memory now (chatFacts), when the messages are drawn again; a reply that just came shows its own.
function chatAppend(messages, facts) {
  const empty = $(".chat-empty", chat.col);
  if (empty) { empty.remove(); $(".chat-main").classList.remove("fresh"); }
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
  if (chat.follow) {
    thread.scrollTop = thread.scrollHeight;
    chat.top = thread.scrollTop;
  }
}

// The band's instrument that marks a reply of each tool family (live.js ICONS); another tool keeps its initial.
const CHAT_INSTRUMENTS = {claude: "davul", gpt: "zurna", gemini: "boru", local: "kos"};
const INSTRUMENT_NAMES = {davul: "Davul", zurna: "Zurna", boru: "Boru", kos: "Kös"};  // the same in every language

// Who wrote a reply: the tool's tile in its colour with its instrument, its name and the model. lead: the model led
// a team (the Mehterbaşı's mark after its name). said: "<name> said", the line that opens a team member's answer.
// sent: a connection got something of it, so that it does not count as staying on this computer.
function chatWho(model, extra, lead, said, sent) {
  const provider = chatProvider(model), tone = chatTone(provider);
  const label = provider ? provider.label || provider.name : S("chat_model_unknown");
  const rest = String(model || "").split("@")[0].split("/").slice(1).join("/");
  return h("div", {class: "chat-who " + tone},
    CHAT_INSTRUMENTS[tone] && !said ? bandButton(h("span", {class: "chat-tile", "aria-hidden": "true"}, icon(CHAT_INSTRUMENTS[tone])), `${INSTRUMENT_NAMES[CHAT_INSTRUMENTS[tone]]}: ${label}`)  // band.js
      : h("span", {class: "chat-tile", "aria-hidden": "true", title: label}, CHAT_INSTRUMENTS[tone] ? icon(CHAT_INSTRUMENTS[tone]) : label.charAt(0).toLocaleUpperCase(LANG)),
    h("span", {class: "chat-who-name"}, said ? S("chat_team_said", {name: label}) : label), rest ? h("span", {class: "mono chat-who-model"}, rest) : null,
    provider && provider.local && !sent ? h("span", {class: "local-tag", title: S("local_hint")}, S("local")) : null,
    lead ? bandButton(chatLeadTag(), S("player_mehterbasi")) : null,
    extra ? h("span", {class: "small muted chat-who-time"}, extra) : null);
}

// The Mehterbaşı's mark: the player and the word, in the band's brass (on the picker and over its replies).
const chatLeadTag = () => h("span", {class: "chat-lead-tag"}, musician("mehterbasi"), h("span", {}, S("chat_team_lead")));

// "copy" for a text: an icon; the button shows a check, and a toast
// says what was copied.
function chatCopyButton(text, done, label) {
  return h("button", {type: "button", class: "chat-icon", "aria-label": label || S("copy"), title: label || S("copy"),
    onclick: async (e) => {
      const button = e.currentTarget;
      try { await navigator.clipboard.writeText(text()); confirmPop(button); toast(S(done)); }
      catch { toast(S("chat_copy_failed"), true); }
    }}, icon("copy"));
}

// The user's text with its web addresses as links (as in ChatGPT); the rest stays plain text. The end of an address
// is that of markdown.js: a full stop or a closing bracket after it is not part of it.
const CHAT_URL = /https?:\/\/[^\s<>]*[^\s<>.,:;"'!?)\]*_~]/gi;
function chatLinked(text) {
  const out = [];
  let at = 0;
  for (const m of text.matchAll(CHAT_URL)) {
    out.push(text.slice(at, m.index), h("a", {class: "chat-link", href: m[0], target: "_blank", rel: "noopener noreferrer"}, m[0]));
    at = m.index + m[0].length;
  }
  out.push(text.slice(at));
  return out;
}

// "Edit" is shown by chatMarkLast on the last message of the user, while nothing runs.
function chatUserMessage(m) {
  const edit = h("button", {type: "button", class: "chat-icon chat-edit", hidden: true, "aria-label": S("chat_edit"), title: S("chat_edit"),
    onclick: () => chatEdit(m)}, icon("edit"));
  return h("article", {class: "chat-msg user", "data-id": m.id, "aria-label": S("chat_you")},
    h("div", {class: "chat-bubble"},
      m.text ? h("div", {class: "chat-text", dir: "auto"}, chatLinked(m.text)) : null,
      (m.files || []).length ? h("ul", {class: "chat-chips"}, m.files.map((f) => h("li", {class: "chat-chip"},
        h("span", {class: "chat-chip-name"}, f.name), h("span", {class: "small muted"}, fileSize(f.size || 0))))) : null),
    h("div", {class: "small muted chat-meta"},
      m.team === true || m.ask === true ? h("span", {class: "chat-team-mark"}, icon("tug"), S("chat_team")) : null,
      (m.skills || []).map((name) => h("span", {class: "chat-team-mark"}, icon("skill"), name)),
      m.source === "schedule" ? h("span", {class: "chat-from-schedule"}, icon("clock"), S("chat_from_schedule")) : null,
      m.source === "steer" ? h("span", {}, S("chat_live_message")) : null,
      m.edited ? h("span", {}, S("chat_edited")) : null, chatTime(m.created),
      m.text ? chatCopyButton(() => m.text, "chat_message_copied") : null, edit));
}

// The last message of the user, written again: answered with the new text by the model of the composer (as "Try
// again"); the reply after it is replaced. Enter sends, Escape gives the message back as it was.
function chatEdit(m) {
  const node = chat.col && chat.col.querySelector(`.chat-msg.user[data-id="${m.id}"]`);
  if (!node || node.querySelector(".chat-edit-box") || chat.running || chat.sending) return;
  const bubble = node.querySelector(".chat-bubble"), meta = node.querySelector(".chat-meta");
  const field = h("textarea", {class: "chat-input chat-edit-text", rows: 1, dir: "auto", maxlength: 200000, "aria-label": S("chat_edit_label")});
  field.value = m.text || "";
  const grow = () => { field.style.height = "auto"; field.style.height = field.scrollHeight + "px"; };
  const back = () => {
    box.remove();
    bubble.hidden = meta.hidden = false;
    const again = node.querySelector(".chat-edit");
    if (again && !again.hidden) again.focus(); else if (chat.ui) chat.ui.text.focus();
  };
  const send = h("button", {type: "button", class: "btn small primary", onclick: () => {
    if (!field.value.trim() && !(m.files || []).length) return field.focus();
    chatRetry(send, chat.ui ? chat.ui.picker.read() : m.model, field.value);
  }}, S("chat_send"));
  field.addEventListener("input", grow);
  field.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); back(); return; }
    if (e.key !== "Enter" || e.shiftKey || e.isComposing || e.keyCode === 229) return;
    e.preventDefault();
    send.click();
  });
  const box = h("div", {class: "card chat-edit-box"}, field,
    h("div", {class: "row chat-edit-bar"}, h("span", {class: "small muted"}, S("chat_edit_note")), h("span", {class: "grow"}),
      h("button", {type: "button", class: "btn small", onclick: back}, S("cancel_action")), send));
  bubble.hidden = meta.hidden = true;
  node.appendChild(box);
  grow();
  field.focus();
  field.setSelectionRange(field.value.length, field.value.length);
}

// A code block of a reply: a bar over it with its language and "copy".
function chatCodeBars(page) {
  for (const pre of page.querySelectorAll("pre.md-code")) {
    const code = pre.querySelector("code"), lang = (code && code.dataset.lang) || "";
    const box = h("div", {class: "chat-code"});
    pre.replaceWith(box);
    box.append(h("div", {class: "chat-code-bar", dir: "ltr"}, h("span", {class: "mono"}, lang),
      chatCopyButton(() => pre.textContent, "chat_code_copied", S("chat_code_copy"))), pre);
  }
  return page;
}

function chatReply(m, facts) {
  const failed = m.status === "failed", now = Date.now() / 1000;
  const team = m.team && typeof m.team === "object" ? m.team : null;
  if (team && (team.status === "proposed" || team.status === "dismissed")) {
    return h("article", {class: "chat-msg assistant", "data-id": m.id}, chatWho(m.model, chatTime(m.created), true), chatHandovers(m.handovers || []), chatPlan(m));
  }
  // a fact removed since is not shown; one the user saved since is no longer suggested
  const memo = (m.memory || []).filter((f) => !facts || facts.has(f.id))
    .map((f) => (facts ? {...f, suggested: facts.get(f.id).suggested === true} : f));
  const copy = m.text ? chatCopyButton(() => m.text, "chat_copied") : null;
  const body = m.text ? chatCodeBars(Markdown.render(chatNoLinks(m))) : null;
  if (body) body.classList.add("chat-md");
  return h("article", {class: "chat-msg assistant" + (failed ? " failed" : ""), "data-id": m.id},
    chatWho(m.model, chatTime(m.created), Boolean(team) || (m.asks || []).length > 0, false, (m.tools || []).some((name) => name.includes(": "))),  // connections.shown
    // a lead that answered alone, or whose plan failed, has no tasks: the header's mark and one line say it
    team && (team.tasks || []).length ? chatTeamSummary(team, team.status === "done" || Boolean(m.text), true) : null,
    (m.asks || []).length ? chatAsks(m.asks, true, m.model, m.status === "ok" ? "ok" : m.status === "stopped" ? "stopped" : "failed") : null,
    team && team.status === "alone" ? h("p", {class: "small muted chat-team-alone"}, musician("mehterbasi"), S("chat_team_alone")) : null,
    // a summary ("/compact"): the models get it instead of the turns before it
    m.compact ? h("p", {class: "small chat-compact-note"}, icon("documents"), h("span", {}, S("chat_compact_done"))) : null,
    m.apart ? chatApart() : null, chatHandovers(m.handovers || []), body,
    m.status === "stopped" ? h("p", {class: "small muted chat-stopped"}, "■ " + S("chat_stopped")) : null,
    failed ? h("div", {class: "notice bad chat-error"}, m.error || S("chat_failed"),
      m.until > now ? h("div", {class: "small"}, h("span", {"data-until": m.until}, S("resets_in", {time: duration(now, m.until)}))) : null,
      chatUnsure(m.unsure)) : null,
    !failed && m.error ? [h("p", {class: "small warn-text"}, S("hook_model_stopped", {error: m.error})), chatUnsure(m.unsure)] : null,  // after a check: the reply stands
    m.live_unconfirmed?.length ? h("p", {class: "small warn-text"}, S("chat_live_unconfirmed", {count: m.live_unconfirmed.length})) : null,
    (m.hooks || []).length ? chatHooks(m.hooks) : null, chatLeft(m.left || []), chatMade(m), chatChanges(m),
    (m.offers || []).map((o) => (o.kind === "packages" ? chatPythonOffer(o.names, m) : o.kind === "tool" && o.id === "python" ? chatPythonOffer(CHAT_PACKAGES, m, true) : o.kind === "tool" ? chatToolOffer(o.id) : o.kind === "connection" ? chatConnectionOffer(o.id) : o.kind === "addon" ? chatAddonOffer(o) : o.kind === "skill" ? chatSkillOffer(o) : o.kind === "hook" ? chatHookOffer(o) : o.kind === "remove" ? chatRemoveOffer(o) : chatWorkflowOffer(o.id, m.id))),
    m.blocked === true && chat.sandboxSystem ? chatSandboxCard(m) : null,
    memo.length ? h("ul", {class: "chat-chips chat-memory"}, memo.map(chatFactChip)) : null,
    m.memory_left > 0 ? h("p", {class: "small muted chat-memory-left"}, S("chat_memory_left", {count: m.memory_left})) : null,
    h("div", {class: "small muted chat-meta"}, copy,
      m.seconds ? h("span", {}, duration(1, 1 + m.seconds)) : null,
      (m.tools || []).length ? h("span", {class: "chat-used"}, S("chat_tools_used"), " ", m.tools.map((name) => h("span", {class: "chip"}, name))) : null));
}

// --- offers under a reply (offers.py): a workflow made for the job, or a tool that is missing. The reply carries only
// the name; every text on the card is Mehteran's own. Nothing starts before the user's click.
const chatOfferCard = (name, label, ...rest) => h("section", {class: "chat-offer", "aria-label": label},
  icon(name), h("div", {class: "chat-offer-main"}, h("p", {class: "small chat-offer-label"}, label), ...rest));

function chatWorkflowOffer(ref, replyId) {
  const main = h("div", {});
  const card = chatOfferCard("documents", S("chat_offer_workflow"), main);
  card.hidden = true;  // until its texts are there; a workflow that was deleted since shows no card
  (state.templates && state.templates.length ? Promise.resolve(state.templates) : loadTemplateList()).then((list) => {
    const item = list.find((x) => x.ref === ref);
    if (!item) return card.remove();
    fill(main, h("p", {class: "chat-offer-title"}, L(item.name)), h("p", {class: "small"}, L(item.description)),
      h("div", {class: "row"}, h("button", {type: "button", class: "btn small primary", onclick: () => { state.fromChat = chatForForm(ref, replyId); go(`workflows/${item.source}/${item.id}/run`); }}, S("chat_offer_open")),
        h("span", {class: "small muted"}, needsLine(item))));
    card.hidden = false;
    chatFollow();
  }).catch(() => card.remove());
  return card;
}

// What the run form gets from the conversation: the message that the reply answers, and its files (none: those of the
// closest message before it that has files).
function chatForForm(ref, replyId) {
  const asked = chat.messages.filter((m) => m.role === "user" && m.id < replyId).reverse();
  const source = asked.find((m) => (m.files || []).length);
  return {ref, conv: chat.id, text: asked.length ? asked[0].text.trim() : "", local: Boolean(chat.conv && chat.conv.privacy === "local"),
    message: source ? source.id : 0, files: source ? source.files.map((f) => f.name) : []};
}

// Which file goes to which file field: by its type, required fields first; a field for one file takes the next one
// that fits, a field for several takes all that are left. Returns [[field, names]] and the names that fit nowhere.
function chatPlaceFiles(fields, names) {
  let left = [...names];
  const places = [];
  const files = fields.filter((f) => f.spec.type === "file");
  for (const field of [...files.filter((f) => f.spec.required !== false), ...files.filter((f) => f.spec.required === false)]) {
    const formats = field.spec.formats || INFO.file_formats;
    const fit = left.filter((name) => formats.includes(name.split(".").pop().toLowerCase())).slice(0, field.spec.multiple ? undefined : 1);
    if (fit.length) places.push([field, fit]);
    left = left.filter((name) => !fit.includes(name));
  }
  return {places, left};
}

// Fills the run form (app.js) and returns the note above its fields. The message goes into the first required text
// field; into another field only when the user chooses it: a request is seldom an "audience" or a "topic".
function chatFillForm(from, fields, privacy, submit) {
  if (from.local && !privacy.setLocal()) return null;  // what stayed on this computer is not put into a form that sends it
  const texts = from.text ? fields.filter((f) => f.spec.type === "text") : [];
  const first = texts.find((f) => f.spec.required !== false && !f.control.read());
  if (first) first.control.write(from.text);
  const {places, left} = chatPlaceFiles(fields, from.files);
  const missing = h("p", {class: "small", "aria-live": "polite"});
  const drawMissing = () => { missing.textContent = left.length ? S("chat_form_left", {names: left.join(", ")}) : ""; };
  drawMissing();
  if (places.length) {
    submit.disabled = true;  // an optional file that is still on its way would be left out of the run
    Promise.all(places.map(async ([field, names]) => {
      for (const name of names) {
        try { field.control.add([await chatFile(from.conv, from.message, name)]); } catch { left.push(name); }
      }
    })).then(() => { submit.disabled = false; drawMissing(); });
  }
  if (!from.text && !from.files.length) return null;
  return h("section", {class: "from-chat", "aria-label": S("chat_form_title")}, h("p", {class: "small"}, h("b", {}, S("chat_form_title"))),
    from.text ? h("p", {class: "small from-chat-text", dir: "auto"}, from.text) : null,
    texts.length ? h("div", {class: "row small"}, h("span", {class: "muted"}, S("chat_form_put")), texts.map(({spec, control}) =>
      h("button", {type: "button", class: "btn small", onclick: () => {
        const now = control.read().trim();  // the workflow's own text gives way, the user's stays
        if (!now.includes(from.text)) control.write(now && now !== (L(spec.default) || "").trim() ? `${now}\n${from.text}` : from.text);
        control.focus({preventScroll: true});
        control.scrollIntoView({block: "center"});  // not behind the bar with "Start the run"
      }}, L(spec.label) || spec.id))) : null,
    missing);
}

async function chatFile(conv, message, name) {
  const res = await fetch(`/api/chat/${conv}/files/${message}/${encodeURIComponent(name)}`, {headers: {"X-Token": TOKEN, "X-Lang": LANG}});
  if (!res.ok) throw new Error(S("request_failed", {status: res.status}));
  return new File([await res.blob()], name);
}

// The text without the pictures that stand under it anyway: a small model writes ![chart](chart.png).
const chatNoLinks = (m) => (m.files || []).reduce((text, f) => ["", "./", "/work/", "sandbox:/work/"].reduce((left, at) =>
  left.replace(/!\[[^\]\n]*\]\(([^)\n]*)\)/g, (all, to) => (to === at + f.name ? "" : all)), text), m.text);
// What Python code of a reply made (chat_code.py): its pictures, then the other files.
const chatFileUrl = (id, name, download) => `/api/chat/${chat.conv.id}/files/${id}/${encodeURIComponent(name)}?token=${encodeURIComponent(TOKEN)}` + (download ? "&download=1" : "");
// Another chat was changing the folder, so this reply worked in a copy; and its changes that were not put in, each with its lines.
// This reply's own version of such a file is among its files (chatMade).
const chatApart = () => h("p", {class: "small chat-compact-note chat-apart"}, icon("documents"), h("span", {}, S("chat_apart")));
// A tool met its usage limit and the next model of the order went on (handover.py): who, and folded under it what the first one had
// done. part: in a task, whose folds stay open when the list is drawn again (chatParts).
function chatHandovers(list, part = false) {
  const now = Date.now() / 1000;
  const name = (model) => {
    const provider = chatProvider(model), rest = String(model || "").split("@")[0].split("/").slice(1).join("/");
    return [provider ? provider.label || provider.name : model, rest].filter(Boolean).join(" · ");
  };
  return list.map((one, i) => {
    const steps = one.steps || [], changed = one.changed || [], did = Boolean(one.text) || steps.length > 0 || changed.length > 0;
    const line = [icon("order"), h("span", {}, one.seconds >= 1 && (did || one.seconds >= 2) ? S("chat_handover", {model: name(one.model), next: name(one.to), time: duration(1, 1 + one.seconds)})
      : S("chat_handover_start", {model: name(one.model), next: name(one.to)}),
    one.until > now ? h("span", {class: "until", "data-until": one.until}, S("resets_in", {time: duration(now, one.until)})) : null)];
    if (!did) return h("p", {class: "small chat-handover"}, line);
    const md = one.text ? chatCodeBars(Markdown.render(one.text)) : null;
    if (md) md.classList.add("chat-md");
    return h("details", {class: "small chat-handover" + (part ? " chat-task-more" : ""), "data-part": part ? "handover" + i : null}, h("summary", {}, line),
      steps.length ? h("ol", {class: "plain chat-steps"}, steps.map((step) => h("li", {class: "chat-step"},
        h("span", {class: "chat-step-mark", "aria-hidden": "true"}, step.seconds == null ? "?" : "✓"), h("b", {}, step.name),
        step.detail ? h("span", {class: "chat-step-detail", dir: "auto"}, step.detail) : null))) : null,
      changed.length ? h("p", {class: "chat-handover-files"}, S("changes_title"), ": ", changed.slice(0, 20).flatMap((f, n) => [n ? ", " : null, h("span", {class: "mono", dir: "ltr"}, f.path)]),
        one.total > 20 ? " · " + S("changes_more", {count: one.total - 20}) : null) : null, md);
  });
}
const chatUnsure = (step) => (step ? h("p", {class: "small chat-unsure"}, S("chat_handover_unsure", {step})) : null);
const chatLeft = (left) => left.map((f, i) => h("details", {class: "chat-task-more chat-task-left", "data-part": "left" + i},
  h("summary", {}, S("chat_task_left"), " ", h("span", {class: "mono", dir: "ltr"}, f.path)),
  h("div", {class: "change-diff"}, projectDiff(f.path, f.diff ? f.diff.split("\n").slice(2) : []))));

function chatMade(m) {
  const files = m.files || [], pictures = files.filter((f) => /\.(png|jpe?g|webp|svg)$/i.test(f.name));
  const save = (f, ...inside) => h("a", {class: "btn small", href: chatFileUrl(m.id, f.name, true), download: f.name, "aria-label": `${S("download")}: ${f.name}`}, ...inside);
  // a drawing may have links: it is only shown as a picture, where they do nothing
  const opens = (f, img) => (/\.svg$/i.test(f.name) ? img : h("a", {href: chatFileUrl(m.id, f.name), target: "_blank", rel: "noopener"}, img, h("span", {class: "visually-hidden"}, ` (${S("opens_new_tab")})`)));
  return files.length ? h("section", {class: "chat-made", "aria-label": S("chat_made")},
    pictures.map((f) => h("figure", {class: "result-image"},
      opens(f, h("img", {src: chatFileUrl(m.id, f.name), alt: f.name, onload: chatFollow})),
      h("figcaption", {}, h("div", {class: "row"}, h("span", {class: "small", dir: "auto"}, f.name), save(f, "↓"))))),
    pictures.length < files.length ? h("div", {class: "row"}, files.filter((f) => !pictures.includes(f)).map((f) =>
      save(f, "↓ ", h("span", {dir: "auto"}, f.name), h("span", {class: "small muted"}, fileSize(f.size || 0))))) : null) : null;
}

// Python for the chat: the sandbox with the usual packages (sandbox), or the packages that a reply's code needs.
const CHAT_PACKAGES = ["matplotlib", "numpy", "openpyxl", "pandas"];  // chat_code.USUAL
function chatPythonOffer(names, m, sandbox) {
  const row = h("div", {class: "row", "aria-live": "polite"});
  const list = h("p", {class: sandbox ? "small" : "chat-offer-title"}, sandbox ? S("needs_packages") + " " : null, h("span", {class: "mono", dir: "ltr"}, names.join(", ")));
  const card = chatOfferCard("data", S(sandbox ? "chat_offer_tool" : "chat_offer_packages"), sandbox ? h("p", {class: "chat-offer-title"}, S("setup_use_python")) : null,
    sandbox ? h("p", {class: "small"}, S("python_about")) : list, sandbox ? list : h("p", {class: "small"}, S("chat_packages_about")), row);
  let started = false;
  const last = () => chat.messages.length && chat.messages.at(-1).id === m.id;
  const install = async (e) => {
    const button = e.currentTarget;
    if (await (sandbox ? installLocalTool((await api("GET", "/api/local-tools")).tools.find((x) => x.id === "python"), button, {packages: [names]})
      : act(button, () => api("POST", "/api/local-tools/python/install", {packages: [names]})))) draw();
  };
  const draw = async () => {
    let tool, ready = false;
    try {
      tool = (await api("GET", "/api/local-tools")).tools.find((x) => x.id === "python");
      ready = (await api("POST", "/api/python-packages", {packages: names})).ready;
    } catch { tool = null; }
    if (tool && tool.job && tool.job.running) {
      started = true;
      if (!row.querySelector(".spinner")) fill(row, h("span", {class: "spinner", "aria-hidden": "true"}), h("span", {class: "small"}, S("installing")));
      setTimeout(() => { if (card.isConnected) draw(); }, 1500);
      return;
    }
    if (ready) {
      return fill(row, h("span", {class: "small"}, "✓ " + S("chat_offer_ready")),
        last() ? h("button", {type: "button", class: "btn small primary", onclick: (e) => { if (last()) chatRetry(e.currentTarget, m.model); else e.currentTarget.remove(); }}, S("chat_retry_go")) : null);
    }
    const why = started && tool && tool.job ? tool.job.log.trim().split("\n").pop().slice(0, 300) : "";
    fill(row, tool ? h("button", {type: "button", class: "btn small primary", onclick: install}, S("install")) : null,
      started || !tool ? h("span", {class: "small warn-text"}, S("chat_offer_failed"), why ? ` ${why}` : null) : null);
  };
  draw();
  return card;
}

// Installed from here as on the Setup tab: the same question first, then the install job, asked for until it ends.
function chatToolOffer(id) {
  const about = h("p", {class: "small"}), row = h("div", {class: "row", "aria-live": "polite"});
  const card = chatOfferCard("other", S("chat_offer_tool"), h("p", {class: "chat-offer-title"}, TOOL_TEXT[id].title || S(id + "_title")), about, row);
  about.textContent = S(TOOL_TEXT[id].about);
  let started = false;
  const draw = async () => {
    let tool;
    try { tool = (await api("GET", "/api/local-tools")).tools.find((x) => x.id === id); } catch { tool = null; }
    const running = Boolean(tool && tool.job && tool.job.running);
    if (running) {
      started = true;
      if (!row.querySelector(".spinner")) fill(row, h("span", {class: "spinner", "aria-hidden": "true"}), h("span", {class: "small"}, S("installing")));
      setTimeout(() => { if (card.isConnected) draw(); }, 1500);
      return;
    }
    if (tool && tool.installed && (id !== "speech" || tool.models.length)) return fill(row, h("span", {class: "small"}, "✓ " + S("chat_offer_ready")));
    fill(row, tool ? h("button", {type: "button", class: "btn small primary", onclick: async (e) => { if (await installLocalTool(tool, e.currentTarget)) draw(); }}, S("install")) : null,
      started || !tool ? h("span", {class: "small warn-text"}, S("chat_offer_failed")) : null,
      started || !tool ? h("button", {type: "button", class: "linkish small", onclick: () => go("setup")}, S("go_setup")) : null);
  };
  draw();
  return card;
}

// The commands' sandbox stopped a command of the reply (docs/decisions/0002): what that means, and a button that turns it off, for the whole
// project where the project has it on. Then "Go on" sends a message. Shown under the last reply only (chatMarkLast).
function chatSandboxCard(m) {
  const project = projectNow(), whole = Boolean(project) && project.sandbox !== false, off = chat.conv.sandbox === false;
  const turnOff = async (e) => {
    const epoch = chat.epoch, id = chat.id;
    const done = await act(e.currentTarget, async () => {
      if (whole) await api("PUT", `/api/projects/${project.id}`, {sandbox: false});
      return api("PUT", `/api/chat/${id}`, {sandbox: false});  // also in a project: the chat may have turned it on itself
    });
    if (whole) await projectsLoad();
    if (!done || epoch !== chat.epoch) return;
    chat.ui.sandboxSaved();
    await route();  // the composer and this card with the new setting; it keeps the draft
    const next = chat.id === id && chat.col.querySelector(".chat-sandbox-off:not([hidden]) .btn");
    if (next) next.focus();
  };
  const goOn = () => {
    const ui = chat.ui, queue = chat.queues.get(chat.id) || [];
    queue.push({body: {text: S("chat_sandbox_go_text"), model: ui.picker.read(), team: false, ask: Boolean(ui.team() && ui.leads()), suggest: ui.suggest(), skills: [], guide: false},
      files: [], settings: ui.settings()});
    chat.queues.set(chat.id, queue);
    ui.drawQueue();
    chatDrain();
  };
  const card = chatOfferCard("terminal", S("chat_sandbox"), h("p", {class: "chat-offer-title"}, S(off ? "chat_sandbox_is_off" : "chat_sandbox_stopped")),
    h("p", {class: "small"}, S(off ? "chat_sandbox_is_off_note" : "chat_sandbox_stopped_note")),
    h("div", {class: "row"}, off ? h("button", {type: "button", class: "btn small primary", onclick: goOn}, S("chat_sandbox_go"))
      : h("button", {type: "button", class: "btn small", onclick: turnOff}, S(whole ? "chat_sandbox_off_project" : "chat_sandbox_off_chat"))));
  card.classList.add("chat-sandbox-off");
  card.dataset.forId = String(m.id);
  card.hidden = true;
  return card;
}

// The part that a tool needs before it can open a folder (Codex ACP), installed from the composer. True: it is there now.
async function chatInstall(id, button) {
  const look = async () => (await api("GET", "/api/local-tools")).tools.find((x) => x.id === id);
  let tool = await look();
  if (!(tool.job && tool.job.running)) {
    if (!tool.node) { toast(S("codex_acp_no_node"), true); return false; }
    if (!(await installLocalTool(tool, button))) return false;
  }
  button.disabled = true;
  button.textContent = S("installing");
  do {
    await new Promise((next) => setTimeout(next, 1000));
    tool = await look();
  } while (tool.job && tool.job.running);
  button.disabled = false;
  button.textContent = S("install");
  if (!tool.installed) toast(S("chat_offer_failed"), true);
  return tool.installed;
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

// --- team mode: the plan, the tasks, the team's work under its answer ---------------------------------------------
const chatTasksText = (n) => S(n === 1 ? "chat_team_tasks_one" : "chat_team_tasks_many", {count: n});
const chatCallsText = (n) => S(n === 1 ? "needs_call_one" : "needs_calls_many", {count: n});
// A task's state; in a finished reply a task that never started (the team was stopped first) was skipped.
const chatTaskState = (task, ended) => (ended && (!task.status || task.status === "waiting") ? "skipped" : task.status || "waiting");

// The plan the Mehterbaşı proposed: its note, the tasks, what it costs. "Start" and "Dismiss" are shown by
// chatMarkLast, only while the plan is the last message and nothing runs; any other plan says it was not used.
function chatPlan(m) {
  const team = m.team, tasks = team.tasks || [], proposed = team.status === "proposed";
  const titles = new Map(tasks.map((t) => [t.id, t.title]));
  return h("section", {class: "chat-team-box chat-plan" + (proposed ? " proposed" : " unused"), "data-for-id": m.id, "aria-label": S("chat_team_plan")},
    h("div", {class: "chat-plan-head"}, musician("mehterbasi"), h("span", {}, S("chat_team_plan"))),
    team.note ? h("p", {class: "chat-plan-note", dir: "auto"}, team.note) : null,
    h("ol", {class: "chat-tasks"}, tasks.map((t, i) => chatTask(t, titles, {number: i + 1}))),
    h("div", {class: "chat-plan-foot"},
      h("p", {class: "small chat-plan-cost"}, S("chat_team_cost", {tasks: chatTasksText(tasks.length), calls: chatCallsText(tasks.length + 1)})),
      h("div", {class: "chat-plan-acts", hidden: true},
        h("p", {class: "small muted chat-plan-waits"}, S("chat_team_waits")),
        h("div", {class: "row chat-plan-btns"},
          h("button", {type: "button", class: "btn primary chat-plan-start", onclick: (e) => chatTeamAct(e.currentTarget, "start")}, icon("tug"), h("span", {}, S("chat_team_start"))),
          h("button", {type: "button", class: "btn", onclick: (e) => chatTeamAct(e.currentTarget, "dismiss")}, S("chat_team_dismiss")))),
      h("p", {class: "small muted chat-plan-unused", hidden: proposed}, S("chat_team_unused"))));
}

// One task of a team: its state, its title, the model that does it (as over a reply), the tasks it waits for.
// number: a task of a plan (its place instead of a state); results: the team ended. A finished task's model line
// becomes "<name> said", which opens its result, also while the other tasks still work; a failed one shows its error.
function chatTask(task, titles, {number, results, full} = {}) {
  const st = number ? "planned" : chatTaskState(task, results);
  const after = (task.needs || []).map((id) => titles.get(id)).filter(Boolean);
  const label = {waiting: S("chat_team_task_waiting"), running: S("chat_team_task_running"), ok: S("chat_team_task_ok"),
    failed: S("chat_team_task_failed"), skipped: S("chat_team_task_skipped"), stopped: S("chat_team_task_stopped")}[st];
  // a running task's time goes on (live.js updates every data-since); an ended one shows how long it took
  const time = st === "running" && typeof task.started === "number" ? h("span", {"data-since": task.started}, duration(task.started, Date.now() / 1000))
    : typeof task.seconds === "number" && st !== "waiting" ? duration(1, 1 + task.seconds) : null;
  const md = task.text ? chatCodeBars(Markdown.render(task.text)) : null;
  if (md) md.classList.add("chat-md");
  const model = task.ran ? `${task.model.split("/")[0]}/${task.ran}` : task.model;  // the full name of the one that worked, once it is known
  return h("li", {class: "chat-task s-" + st, "data-task": task.id || null},
    h("span", {class: "chat-task-mark", "aria-hidden": "true"}, number ? String(number) : {ok: "✓", failed: "✕", skipped: "–", stopped: "■"}[st] || ""),
    h("div", {class: "chat-task-main"},
      h("div", {class: "chat-task-head"}, h("span", {class: "chat-task-title", dir: "auto"}, task.title),
        task.files === "edit" ? h("span", {class: "small chat-task-edits"}, icon("edit"), S("chat_task_edits")) : null,
        label ? h("span", {class: "small chat-task-state"}, label, time ? [" · ", time] : null) : null),
      task.reason ? h("p", {class: "small muted chat-task-why", dir: "auto"}, task.reason) : null,
      h("div", {class: "chat-task-sub"}, md ? null : chatWho(model),
        after.length ? h("span", {class: "small muted chat-task-after", dir: "auto"}, S("chat_team_after", {tasks: after.join(", ")})) : null,
        task.follows ? h("span", {class: "small muted chat-task-after", dir: "auto"}, S("chat_task_follows", {task: task.follows})) : null),
      md ? h("details", {class: "chat-task-more chat-task-said", "data-part": "said"}, h("summary", {}, chatWho(model, null, false, true)), md) : null,
      st === "running" && typeof task.written === "number" ? h("div", {class: "small muted chat-task-live"}) : null,  // chatTeamLive fills it
      number && task.instruction ? h("details", {class: "chat-task-more"}, h("summary", {}, S("chat_team_instruction")),
        h("p", {class: "small chat-task-text", dir: "auto"}, task.instruction)) : null,
      full ? h("details", {class: "chat-task-more", "data-part": "question"}, h("summary", {}, S("chat_team_instruction")),
        h("p", {class: "small chat-task-text", dir: "auto"}, full)) : null,
      (task.attachments || []).length ? h("p", {class: "small muted chat-task-changed"}, S("chat_task_files"), " ", task.attachments.map((name) =>
        h("span", {class: "chip", dir: "auto"}, name))) : null,
      (task.changed || []).length ? h("p", {class: "small muted chat-task-changed"}, S("chat_task_changed"), " ", task.changed.map((f) =>
        h("span", {class: "chip mono", dir: "ltr"}, f.path))) : null,
      chatHandovers(task.handovers || [], true), chatLeft(task.left || []),
      (results || st === "failed") && task.error ? h("div", {class: "notice bad small chat-error"}, task.error, chatUnsure(task.unsure)) : null));
}

// The answers and questions of a task list that the user opened, and where the keyboard is in them: chatOpenAgain opens
// them in the same list drawn again (a task's state changed, or the reply ended), with the fold around them.
const chatParts = (el) => new Map([...el.querySelectorAll(".chat-tasks .chat-task-more[data-part]")]
  .map((d) => [d.dataset.part + [...d.closest(".chat-tasks").children].indexOf(d.closest(".chat-task")), d]));
const chatOpenParts = (el) => [...chatParts(el)].map(([key, d]) => ({key, open: d.open, held: d.firstChild === document.activeElement}))
  .filter((part) => part.open || part.held);
function chatOpenAgain(el, kept) {
  const parts = chatParts(el);
  for (const {key, open, held} of kept) {
    const part = parts.get(key), fold = part && part.closest(".chat-team-sum");
    if (!part) continue;
    part.open = open;
    if (fold) fold.open = true;
    if (held) part.firstChild.focus({preventScroll: true});
  }
}

// The team's work, folded over its answer: "Team: 3 tasks · 4 model calls", open to each task. answered: the
// Mehterbaşı's answer was (or is being) written, one more call; results: the tasks' results are known.
function chatTeamSummary(team, answered, results) {
  const tasks = team.tasks || [], titles = new Map(tasks.map((t) => [t.id, t.title]));
  const count = (st) => tasks.filter((t) => chatTaskState(t, results) === st).length;
  const ran = count("ok") + count("failed") + count("stopped");
  return h("details", {class: "chat-team-box chat-team-sum"},
    h("summary", {}, icon("tug"), h("span", {}, S("chat_team_summary", {tasks: chatTasksText(tasks.length), calls: chatCallsText(ran + (answered ? 1 : 0))})),
      count("failed") ? h("span", {class: "chat-team-bad"}, S("chat_team_count_failed", {count: count("failed")})) : null,
      count("skipped") ? h("span", {class: "muted"}, S("chat_team_count_skipped", {count: count("skipped")})) : null),
    team.note ? h("p", {class: "small muted chat-plan-note", dir: "auto"}, team.note) : null,
    // a team that still works (its answer is being written) has no status yet
    chatGraph(team.lead, {failed: "failed", stopped: "stopped", done: "ok", alone: "ok"}[team.status] || "running",
      tasks.map((t) => ({id: t.id, model: t.model, title: t.title, status: chatTaskState(t, results), needs: t.needs || []}))),
    h("ol", {class: "chat-tasks"}, tasks.map((t) => chatTask(t, titles, {results}))));
}

// The tasks that the model gave to other models while it answered (asks.py), folded over the reply. done: the reply ended.
// A question of an older version has no title.
// The graph of the agents of a reply (graph.js): the lead over the tasks it gave, with their state. lead: the lead's model.
function chatGraph(lead, leadStatus, tasks) {
  return typeof agentGraph === "function" && tasks.length ? agentGraph({model: lead || "", status: leadStatus}, tasks, {live: leadStatus === "running"}) : null;
}

function chatAsks(asks, done, lead = "", leadStatus = done ? "ok" : "running") {
  const title = (a) => a.title || (a.question.length > 160 ? a.question.slice(0, 160) + "…" : a.question);
  return h("details", {class: "chat-team-box chat-team-sum"},
    h("summary", {}, icon("tug"), h("span", {}, S("chat_tasks_summary", {count: asks.length})),
      done && asks.some((a) => a.status === "failed") ? h("span", {class: "chat-team-bad"}, S("chat_team_count_failed", {count: asks.filter((a) => a.status === "failed").length})) : null),
    chatGraph(lead, leadStatus, asks.map((a, i) => ({id: i + 1, model: a.model, title: title(a), status: a.status, continues: a.continues || null}))),
    h("ol", {class: "chat-tasks"}, asks.map((a, i) => chatTask({...a, id: i + 1, title: title(a), follows: a.continues ? title(asks[a.continues - 1]) : ""}, new Map(),
      {results: done, full: a.question}))));
}

// "Start the plan" runs it: the server drops the plan's message and answers again, as a retry does, so the thread is
// read again. "Dismiss" keeps the plan, marked as not used.
async function chatTeamAct(button, action) {
  const epoch = chat.epoch;
  // as a retry: the composer's privacy is saved first, so the tasks run with what the user sees
  const done = await act(button, async () => api("POST", `/api/chat/${action === "start" && chat.ui ? await chatEnsure(chat.ui.picker.read(), epoch) : chat.id}/team`, {action}));
  if (!done || epoch !== chat.epoch) return;
  if (chat.ui) chat.ui.text.focus();  // the button goes with the old thread
  chatReload();
}

// "Try again with…" under the last message (not while a turn runs): open at once under a failed reply, and under
// a message of the user that got no reply (the server ended during its turn).
// A plan that waits at the end has its own buttons instead.
function chatMarkLast() {
  const last = chat.messages[chat.messages.length - 1];
  const want = last && !chat.running && !chat.sending ? String(last.id) : "";
  // a plan can be started while it is the last message and nothing runs; one that is no longer last was not used
  for (const card of chat.col ? chat.col.querySelectorAll(".chat-plan.proposed") : []) {
    const isLast = Boolean(last) && card.dataset.forId === String(last.id);
    card.querySelector(".chat-plan-acts").hidden = !(isLast && want);
    card.querySelector(".chat-plan-unused").hidden = isLast;
  }
  // "Edit" on the last message of the user (the server answers it again with the new text), while nothing runs
  const n = chat.messages.length, mine = last && (last.role === "user" ? last : n > 1 && chat.messages[n - 2].role === "user" ? chat.messages[n - 2] : null);
  for (const button of chat.col ? chat.col.querySelectorAll(".chat-edit") : []) {
    button.hidden = !(want && mine && button.closest(".chat-msg").dataset.id === String(mine.id));
  }
  // "Update the status" of the project, where the chat may write it
  for (const button of chat.col ? chat.col.querySelectorAll(".change-status") : []) {
    button.hidden = !(want && button.closest(".chat-msg").dataset.id === want && chat.ui && chat.ui.settings().access === "edit");
  }
  for (const card of chat.col ? chat.col.querySelectorAll(".chat-sandbox-off") : []) card.hidden = card.dataset.forId !== want;
  const old = $(".chat-retry", chat.col);
  if (old && old.dataset.forId === want) return;  // nothing changed: the focus in it stays
  if (old) old.remove();
  if (!want || (last.team && last.team.status === "proposed")) return;
  const node = chat.col.querySelector(`.chat-msg[data-id="${want}"]`);
  if (!node) return;
  // a team stopped or failed after some tasks ended: the Mehterbaşı can answer from their results, no task runs again
  const team = last.team && typeof last.team === "object" ? last.team : null;
  const answer = team && (team.status === "stopped" || team.status === "failed") && (team.tasks || []).some((t) => t.status === "ok")
    ? h("button", {type: "button", class: "btn small primary chat-team-answer", onclick: (e) => chatTeamAct(e.currentTarget, "answer")},
      icon("tug"), h("span", {}, S("chat_team_write_answer"))) : null;
  const open = !answer && (last.role === "user" || last.status !== "ok");
  const pick = chatModelPicker(chat.ui ? chat.ui.picker.read() : last.model);
  // what the composer shows now, also when it is not saved yet: the retry saves it first
  pick.setLocal((chat.ui ? chat.ui.settings().privacy : chat.conv && chat.conv.privacy) === "local");
  const box = h("div", {class: "row chat-retry-pick", hidden: !open}, pick,
    h("button", {type: "button", class: "btn small" + (open ? " primary" : ""), onclick: (e) => chatRetry(e.currentTarget, pick.read())}, S("chat_retry_go")));
  const toggle = h("button", {type: "button", class: "linkish small", "aria-expanded": String(open), onclick: () => {
    box.hidden = !box.hidden;
    toggle.setAttribute("aria-expanded", String(!box.hidden));
  }}, "↻ " + S("chat_retry"));
  node.appendChild(h("div", {class: "chat-retry", "data-for-id": want}, answer, toggle, box));
}

// text: the last message of the user, edited (chatEdit).
async function chatRetry(button, model, text) {
  const epoch = chat.epoch;
  const asked = [...chat.messages].reverse().find((m) => m.role === "user");
  if (!(await chatCloudOk(model, Boolean(asked && (asked.ask || asked.team)))) || epoch !== chat.epoch) return;
  // the composer's access, folder and privacy are saved first: the new reply is made with what the user sees
  const body = {model, ...(typeof text === "string" ? {text} : {}), last: chat.lastId};  // refused when another message is there by then
  const sent = await act(button, async () => {
    const id = await chatEnsure(model, epoch);
    try {
      const done = await api("POST", `/api/chat/${id}/retry`, body);
      chatRetryOut(id);  // one that waited would replace this answer
      return done;
    } catch (err) {
      if (err.status !== 423) throw err;
      chatRetryWaits(id, body, asked);  // another chat changes files in the folder
      return {waits: true};
    }
  });
  if (!sent || epoch !== chat.epoch) return;
  if (chat.ui) chat.ui.text.focus();  // the button goes with the old thread
  chatReload();
}

// A retry waits as a message does (chatFolderTry), before all messages that wait: it is about what was said before them. One for a chat.
function chatRetryWaits(id, body, asked) {
  chatRetryOut(id);
  const queue = chat.queues.get(id) || [];  // changed in place: a message of it may be on its way, and is taken out after that
  const label = body.text || (asked && (asked.text || (asked.files || []).map((file) => file.name).join(", "))) || "";
  queue.unshift({body, files: [], settings: null, retry: true, label: "↻ " + label, waits: true});
  chat.queues.set(id, queue);
  if (chat.id === id && chat.ui) chat.ui.drawQueue();
  chatFolderSoon();
}

function chatRetryOut(id) {
  const queue = chat.queues.get(id) || [], old = queue.findIndex((entry) => entry.retry);
  if (old < 0) return;
  queue.splice(old, 1);
  if (!queue.length) chat.queues.delete(id);
  if (chat.id === id && chat.ui) chat.ui.drawQueue();
}

// Earlier turns that stayed on this computer would now go to a cloud model: asked first, as switchBox does. team: the
// chosen model can give tasks to the other models, also when it is a local one itself.
async function chatCloudOk(model, team, localOnly = chat.ui?.picker.isLocal()) {
  const last = [...chat.messages].reverse().find((m) => m.role === "assistant" && m.status === "ok");
  if (!last || !chatIsLocal(last.model)) return true;
  const target = chatTarget(model);
  if (!target.local) return askConfirm(S("chat_cloud_title"), [S("chat_cloud_confirm", {provider: target.label})], S("chat_cloud_go"));
  if (!team || localOnly) return true;
  // the team of the last reply was outside already: only a task that ended well was surely sent
  if ([...(last.asks || []), ...((last.team && last.team.tasks) || [])].some((t) => t.status === "ok" && !chatIsLocal(t.model))) return true;
  const outside = (p) => !(providerInfo(p.name) || {}).problem && (!p.local || (p.models || []).some(chatCloudName));
  const other = ((INFO && INFO.providers) || []).find(outside);
  return !other || askConfirm(S("chat_cloud_title"), [S("chat_cloud_team", {provider: other.label || other.name})], S("chat_cloud_go"));
}

for (const type of ["click", "keydown"]) addEventListener(type, bandAudioOpen, true);  // band.js: the sound of a ready reply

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
  chatPollSoon(again ? 0 : !st ? 2000 : busy ? (document.hidden ? 1000 : 150) : (document.hidden ? 20000 : 5000));
}

function chatApply(st) {
  const messages = st.messages || [];
  // A state request made before a send was acknowledged can finish after it.
  if (chat.sentId > chat.lastId && !messages.some((message) => message.id >= chat.sentId)) return;
  const running = Boolean(st.running);
  const liveInput = running && st.live_input || "";
  if (liveInput !== chat.liveInput) {
    chat.liveInput = liveInput;
    chat.ui?.drawSend();
  }
  const started = running && !chat.stream;
  const kept = !running && chat.stream ? chatOpenParts(chat.stream.el) : [];
  if (!running && chat.stream) chatStreamEnd(messages);
  if (messages.length) chatAppend(messages);
  if (kept.length) chatOpenAgain(chat.col.lastElementChild, kept);
  if (running) chatStreamUpdate(st);
  if (running !== chat.running) chatSetRunning(running);
  if (started || messages.length) chatFollow();
  if (!running) chatDrain();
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
    const body = h("div", {class: "chat-stream-body"}, marchingBand());
    const tools = h("div", {class: "small muted chat-meta", hidden: true});
    const who = h("div", {class: "chat-who-slot"});
    const handed = h("div", {class: "chat-handed", hidden: true});
    const phase = h("p", {class: "chat-team-phase", hidden: true});
    const team = h("div", {class: "chat-team-run", hidden: true});
    const asks = h("div", {class: "chat-team-run", hidden: true});
    const hooks = h("div", {class: "chat-team-run", hidden: true});
    const approvals = h("div", {class: "chat-approvals", hidden: true});
    chat.stream = {el: h("article", {class: "chat-msg assistant streaming", "aria-busy": "true"}, who, handed, phase, team, asks, body, hooks, tools, approvals),
      who, handed, overs: 0, phase, team, asks, hooks, body, tools, approvals, waiting: bandThinking(), model: null, lead: false, used: "", step: "", teamKey: "", asksKey: "", hooksKey: "",
      approvalsKey: ""};
    chat.col.appendChild(chat.stream.el);
  }
  const s = chat.stream;
  // a team's turn, or one that gave tasks: its model is the Mehterbaşı
  const lead = (Boolean(st.phase) && st.phase !== "checkpoint") || (st.asks || []).length > 0;
  if (st.model !== s.model || lead !== s.lead) {  // an `auto` choice is known once the turn started
    Object.assign(s, {model: st.model, lead});
    fill(s.who, chatWho(st.model, typeof st.started === "number" ? h("span", {"data-since": st.started}, duration(st.started, Date.now() / 1000)) : null, lead));
    if (st.apart) s.who.append(chatApart());
    if (!lead) $("#chat-live").textContent = S("chat_writing", {model: st.model || S("chat_model_unknown")});
  }
  const overs = st.handovers || [], fresh = overs.length !== s.overs;
  if (fresh) {
    s.overs = overs.length;
    s.handed.hidden = false;
    fill(s.handed, chatHandovers(overs));
    $("#chat-live").textContent = s.handed.lastElementChild.querySelector("span").textContent;
  }
  chatTeamUpdate(s, st);
  const asks = st.asks || [], asksKey = asks.map((a) => a.status + (a.handovers || []).length).join("|");
  if (asksKey !== s.asksKey) {  // open while a question waits for its answer, then as the user left it
    const box = s.asks.firstChild, open = box ? box.open : true, kept = chatOpenParts(s.asks);
    s.asksKey = asksKey;
    s.asks.hidden = !asks.length;
    fill(s.asks, asks.length ? chatAsks(asks, false, st.model) : null);
    if (asks.length) s.asks.firstChild.open = open;
    chatOpenAgain(s.asks, kept);
    const works = asks.filter((a) => a.status === "running").map((a) => a.model);
    if (works.length) $("#chat-live").textContent = S("chat_tasks_running", {model: works.join(", ")});
  }
  chatTeamLive(s.asks, asks.map((a, i) => ({...a, id: i + 1})));
  const hooks = st.hooks || [], hooksKey = hooks.map((one) => one.status).join("|");
  if (hooksKey !== s.hooksKey) {
    const box = s.hooks.firstChild, open = Boolean(box && box.open), runs = hooks.find((one) => one.status === "running");
    s.hooksKey = hooksKey;
    s.hooks.hidden = !hooks.length;
    fill(s.hooks, chatHooks(hooks), runs ? h("p", {class: "job-line small muted"}, h("span", {class: "spinner", "aria-hidden": "true"}), S("chat_hook_runs", {name: runs.name})) : null);
    s.hooks.firstChild.open = open;
    if (runs) $("#chat-live").textContent = S("chat_hook_runs", {name: runs.name});
  }
  const approvals = st.approvals || [], approvalsKey = approvals.map((q) => q.id).join("|");
  if (approvalsKey !== s.approvalsKey) {
    const fresh = approvals.length && !approvals.every((q) => s.approvalsKey.includes(q.id));
    s.approvalsKey = approvalsKey;
    s.approvals.hidden = !approvals.length;
    fill(s.approvals, approvals.map(chatApproval));
    if (fresh) {
      $("#chat-live").textContent = S(approvals.some((q) => q.kind === "edit") ? "chat_edit_title" : "chat_command_waits");
      chatFollow();
    }
  }
  const steps = st.steps || [];
  const used = JSON.stringify([st.activity || [], steps.map((step) => [step.name, step.detail, step.seconds, step.tail || ""])]);
  if (used !== s.used) {
    s.used = used;
    s.tools.hidden = !(st.activity || []).length && !steps.length;
    fill(s.tools, chatSteps(st.activity || [], steps, Boolean(s.tools.querySelector("details")?.open)));
  }
  // The turn started again on the server (a session that could not be resumed, or another model took over): its text from the start.
  if (st.offset < chat.offset || fresh && chat.offset) {
    Object.assign(chat, {offset: 0, text: "", shown: 0});
    fill(s.body, marchingBand());
    return;
  }
  chat.offset = st.offset;
  if (!st.text) return;
  s.waiting.classList.remove("playing");
  chat.text += st.text;
  if (!chat.reveal) chat.reveal = requestAnimationFrame(chatReveal);
}

// A team's turn over its reply: what the Mehterbaşı does now, and the tasks with their state (a list while they run,
// folded as under the finished reply while the answer is written). Drawn again only when a phase or a state changes;
// a new phase is said to a screen reader, the ticking time of a task and its growing text are not.
function chatTeamUpdate(s, st) {
  const tasks = (st.team && st.team.tasks) || [], titles = new Map(tasks.map((t) => [t.id, t.title]));
  const key = [st.phase, ...tasks.map((t) => t.status + (t.handovers || []).length)].join("|");
  if (key === s.teamKey) { chatTeamLive(s.team, tasks); return; }
  s.teamKey = key;
  const done = tasks.filter((t) => t.status !== "waiting" && t.status !== "running").length;
  const line = st.phase === "plan" ? S("chat_team_planning") : st.phase === "tasks" ? S("chat_team_working", {done, total: tasks.length})
    : st.phase === "answer" ? S("chat_team_answering") : "";
  const saving = st.phase === "checkpoint" && Date.now() / 1000 - st.started > 1;  // a large folder takes a moment
  s.phase.hidden = !line && !saving;
  s.el.insertBefore(s.phase, st.phase === "answer" ? s.body : s.team);  // over the tasks; over the answer's text once it is written
  // "Answer now": once a task has a result, the Mehterbaşı need not wait for the slow ones
  const now = st.phase === "tasks" && tasks.some((t) => t.status === "ok") && done < tasks.length
    ? h("button", {type: "button", class: "btn small chat-team-now", onclick: async (e) => {
      const button = e.currentTarget;
      if (await act(button, () => api("POST", `/api/chat/${chat.id}/team`, {action: "now"}))) button.disabled = true;
    }}, S("chat_team_answer_now")) : null;
  if (saving) { s.teamKey = ""; fill(s.phase, h("span", {}, S("project_saving")), h("span", {class: "chat-dots", "aria-hidden": "true"}, h("i"), h("i"), h("i"))); return; }
  fill(s.phase, line ? [musician("mehterbasi"), h("span", {}, line),
    st.phase !== "answer" ? h("span", {class: "chat-dots", "aria-hidden": "true"}, h("i"), h("i"), h("i"))
      : typeof st.phase_started === "number" ? h("span", {class: "small muted", "data-since": st.phase_started}, duration(st.phase_started, Date.now() / 1000)) : null,
    now, st.phase === "answer" && st.quiet ? h("span", {class: "small muted chat-team-quiet"}, S("chat_team_quiet_answer")) : null] : null);
  s.body.hidden = st.phase === "plan" || st.phase === "tasks";  // its dots wait for the answer's text
  if (st.phase !== s.step) {
    s.step = st.phase;
    if (line) $("#chat-live").textContent = line;
  }
  const kept = chatOpenParts(s.team);
  s.team.hidden = !tasks.length;
  fill(s.team, !tasks.length ? null : st.phase === "answer" ? chatTeamSummary(st.team, true, false)
    : [chatGraph(st.team.lead, "running", tasks.map((t) => ({id: t.id, model: t.model, title: t.title, status: chatTaskState(t, false), needs: t.needs || []}))),
      h("ol", {class: "chat-team-box chat-tasks"}, tasks.map((t) => chatTask(t, titles)))]);
  chatOpenAgain(s.team, kept);
  chatTeamLive(s.team, tasks);
}

// Under each running task: how much it has written and the end of its text; or why there is nothing to see yet.
function chatTeamLive(box, tasks) {
  for (const task of tasks) {
    const el = task.status === "running" ? box.querySelector(`[data-task="${task.id}"] .chat-task-live`) : null;
    if (!el || el.dataset.written === String(task.written)) continue;
    el.dataset.written = String(task.written);
    fill(el, h("span", {}, task.written ? S("chat_team_written", {count: task.written.toLocaleString(LANG)}) : S(task.quiet ? "chat_team_quiet" : "chat_team_no_text")),
      task.written ? h("p", {class: "chat-task-tail", dir: "auto"}, (task.written > task.tail.length ? "… " : "") + task.tail) : null);
  }
}

// A command that waits for the user (command_guard.py): the command and its folder, "Allow", "Always allow" (its pattern is kept
// by the project, or by this chat) and "Deny". The model learns a refusal and goes on without it.
function chatApproval(q) {
  const project = projectNow();
  const choose = async (button, choice) => {
    if (!(await act(button, () => api("POST", `/api/chat/${chat.id}/approve`, {id: q.id, choice})))) return;
    for (const b of button.parentElement.querySelectorAll("button")) b.disabled = true;
    chat.ui?.text.focus({preventScroll: true});
    chatPollSoon(0);
  };
  const button = (choice, cls, label) => h("button", {type: "button", class: "btn small " + cls, onclick: (e) => choose(e.currentTarget, choice)}, label);
  const edit = q.kind === "edit";  // "Manual": a file change; "always" allows the other changes of this reply
  const title = S(edit ? "chat_edit_title" : "chat_command_title");
  return h("section", {class: "chat-approval" + (edit ? " edit" : ""), "aria-label": title},
    h("p", {class: "chat-approval-head"}, icon(edit ? "edit" : "terminal"), h("strong", {}, title)),
    h("pre", {class: "mono chat-approval-command", dir: "ltr", tabindex: "0"}, q.command),
    edit && q.preview ? h("pre", {class: "mono chat-approval-preview", dir: "ltr", tabindex: "0", "aria-label": S("chat_edit_preview")},
      q.preview.split("\n").map((line) => h("span", {class: line.startsWith("+ ") ? "add" : line.startsWith("- ") ? "del" : null}, line + "\n"))) : null,
    !edit && q.cwd ? h("p", {class: "small muted chat-approval-where"}, S("chat_command_where"), " ", h("span", {class: "mono", dir: "ltr"}, q.cwd)) : null,
    h("div", {class: "row chat-approval-acts"},
      button("once", "primary", S("chat_command_once")),
      edit ? button("always", "", S("chat_edit_always"))
        : q.pattern ? button("always", "", S(project ? "chat_command_always_project" : "chat_command_always_chat", {pattern: q.pattern})) : null,
      button("deny", "danger", S("chat_command_deny"))));
}

// What a turn does with its tools while the user waits: the running step with its time, over the steps so far (folded,
// under the names of the tools used). A step: {name, detail, at, seconds, tail}; seconds is null while it runs; tail: the end
// of a finished command's output.
function chatSteps(names, steps, open) {
  const now = Date.now() / 1000;
  const line = (step) => {
    const runs = step.seconds == null;
    return h("li", {class: "chat-step" + (runs ? " runs" : "")},
      runs ? h("span", {class: "spinner", "aria-hidden": "true"}) : h("span", {class: "chat-step-mark", "aria-hidden": "true"}, "✓"),
      h("b", {}, step.name), step.detail ? h("span", {class: "chat-step-detail", dir: "auto"}, step.detail) : null,
      h("span", {class: "small muted chat-step-time"}, runs ? (typeof step.at === "number" ? h("span", {"data-since": step.at}, duration(step.at, now)) : null)
        : duration(1, 1 + step.seconds)),
      step.tail ? h("pre", {class: "mono chat-step-tail", dir: "ltr"}, step.tail) : null);
  };
  const running = steps.filter((step) => step.seconds == null);
  const chips = h("span", {class: "chat-used"}, S("chat_tools_using"), " ", names.map((name) => h("span", {class: "chip"}, name)));
  if (!steps.length) return chips;
  return [running.length ? h("ul", {class: "plain chat-steps now"}, running.map(line)) : null,
    h("details", {class: "chat-steps-box", open: open || null}, h("summary", {}, chips),
      h("ol", {class: "plain chat-steps"}, steps.map(line)))];
}

// One frame of a streaming reply: a part of the text that waits is added (more when more waits, so it keeps up with
// the tool), at once with reduced motion. The whole text is parsed again: at most every CHAT_RENDER_MS, less often
// for a long reply, and always when all of it is shown.
function chatReveal(now) {
  chat.reveal = 0;
  if (!chat.stream) return;
  const total = chat.text.length;
  const instant = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let shown = instant ? total : Math.min(total, chat.shown + Math.max(2, Math.ceil((total - chat.shown) / CHAT_REVEAL_FRAMES)));
  if (shown < total && /[\uD800-\uDBFF]/.test(chat.text[shown - 1])) shown++;  // not between the two halves of a character
  chat.shown = shown;
  if (shown === total || now - chat.renderedAt >= Math.max(CHAT_RENDER_MS, total / 400)) chatRender(now);
  if (shown < total) chat.reveal = requestAnimationFrame(chatReveal);
}

// A streaming reply without the MEMORY: and SUGGEST: lines at its end (chat.py takes them off the saved reply), also
// one that is still being written ("MEM").
function chatWithoutMemory(text) {
  const lines = text.split("\n");
  while (lines.length) {
    const last = lines[lines.length - 1].trim();
    if (last && !["MEMORY:", "SUGGEST:"].some((mark) => last.startsWith(mark) || (lines.length > 1 && mark.startsWith(last)))) break;
    lines.pop();
  }
  return lines.join("\n");
}

function chatRender(now) {
  chat.renderedAt = now;
  if (!chat.stream || !chat.shown) return;
  const page = chatCodeBars(Markdown.render(chatWithoutMemory(chat.text.slice(0, chat.shown))));
  page.classList.add("chat-md");
  // The drummer follows the last piece of text and plays only after the stream pauses.
  const waiting = chat.stream.waiting;
  waiting.classList.toggle("playing", chat.shown === chat.text.length);
  const spots = page.querySelectorAll("p, li, h1, h2, h3, h4, h5, h6, th, td, pre code");
  (spots[spots.length - 1] || page).appendChild(waiting);
  fill(chat.stream.body, page);
  chatFollow();
}

// messages: those that came with the end (a plan that waits is said as such).
function chatStreamEnd(messages) {
  cancelAnimationFrame(chat.reveal);
  chat.stream.el.remove();
  Object.assign(chat, {stream: null, reveal: 0, offset: 0, text: "", shown: 0});
  const plan = (messages || []).some((m) => m.team && m.team.status === "proposed");
  $("#chat-live").textContent = S(plan ? "chat_team_plan_ready" : "chat_reply_ready");
  if ((messages || []).some((m) => m.status === "stopped")) bandCalled.set(chat.id, Date.now());  // band.js: no call for it
  else bandCall(chat.id);
}

// --- the composer -------------------------------------------------------------------------------------------------
// kept: {model, access, folder, privacy} that the composer held before it is drawn again (showChat).
function chatDrawComposer(kept) {
  const project = projectNow();
  const conv = chat.conv || (project ? {access: project.access, commands: project.commands || "", sandbox: project.sandbox !== false, privacy: project.privacy, model: project.model} : {}), key = chatDraftKey(), from = kept || conv;
  const text = h("textarea", {id: "chat-input", class: "chat-input", rows: 1, dir: "auto", maxlength: CHAT_MAX_TEXT,
    placeholder: project ? S("project_placeholder", {name: project.name}) : S("chat_placeholder"), "aria-label": S("chat_message")});
  text.value = chat.drafts.get(key) || "";
  text.addEventListener("input", () => { chat.drafts.set(chatDraftKey(), text.value); grow(); });
  text.addEventListener("keydown", (e) => {
    // ↑ in an empty field: the last message of the user is edited (where "Edit" is shown)
    if (e.key === "ArrowUp" && !text.value && !e.shiftKey && !e.altKey && !e.ctrlKey && !e.metaKey) {
      const edit = [...chat.col.querySelectorAll(".chat-edit")].find((b) => !b.hidden);
      if (edit) { e.preventDefault(); edit.click(); }
      return;
    }
    // Enter sends; Shift+Enter is a new line; an Enter that ends an IME composition is not a send
    if (e.key !== "Enter" || e.shiftKey || e.isComposing || e.keyCode === 229) return;
    e.preventDefault();
    chatSend();
  });
  // pasted files (a screenshot, files copied in the file manager) are attached; a paste that has text stays text
  text.addEventListener("paste", (e) => {
    const data = e.clipboardData;
    if (!data || !data.files.length || data.getData("text/plain")) return;
    e.preventDefault();
    const stamp = new Date().toTimeString().slice(0, 8).replace(/:/g, "");
    // a screenshot is called "image.png" every time: it gets the time, so a second one is not taken for the first
    addFiles([...data.files].map((f, i) => (/^image\.\w+$/.test(f.name)
      ? new File([f], `${S("chat_pasted_image")}-${stamp}${i ? "-" + (i + 1) : ""}.${f.name.split(".").pop()}`, {type: f.type}) : f)));
  });

  // The model of the next message: its picker stands in the message box, beside "send".
  // "only models on this computer" is the first row of its panel; the button shows its shield.
  const picker = chatModelPicker(from.model || recall("mehteran.chatModel") || "auto", () => sync(), (on) => {
    picker.setLocal(on);
    sync();
    const retry = $(".chat-retry", chat.col);  // "Try again with…" offers the same models as the composer
    if (retry) { retry.remove(); chatMarkLast(); }
  });
  // What the tool may do: the user's wish, and what the chosen tool allows (chat.access).
  // The mode (CHAT_MODES): the user's wish, and what the chosen tool and the project allow. `level` is the mode in force.
  let wanted = chatModeOf(from), allowed = ["chat"], level = "chat";
  const wantedAccess = () => CHAT_MODE_RIGHTS[wanted][0];
  const folder = folderField("chat-folder", {value: from.folder || "", note: "chat-folder-note"});
  const folderNote = h("p", {class: "small muted", id: "chat-folder-note"});
  const folderRow = h("div", {class: "stack chat-folder", hidden: true}, h("label", {class: "fld-label", for: "chat-folder"}, S("chat_folder")), folder, folderNote);
  // The commands' sandbox (chat.py, docs/decisions/0002): in the modes that run commands. A project with it on keeps it on.
  const sandboxKept = Boolean(kept && "sandbox" in kept);  // turned by the user and not sent yet
  let sandboxWanted = (sandboxKept ? kept : conv).sandbox !== false, sandboxTouched = sandboxKept;  // untouched: the chat keeps what it has (or its project's)
  const sandboxBox = h("input", {type: "checkbox", id: "chat-sandbox", "aria-describedby": "chat-sandbox-note", onchange: () => { sandboxWanted = sandboxBox.checked; sandboxTouched = true; }});
  const sandboxNote = h("p", {class: "small muted", id: "chat-sandbox-note"});
  const sandboxRow = h("div", {class: "stack chat-sandbox", hidden: true}, h("label", {class: "check"}, sandboxBox, h("span", {}, S("chat_sandbox"))), sandboxNote);
  // "Auto" is in the list also when the project does not allow it yet. Where the project runs commands, choosing it is the user's
  // word for the project too; where commands are off or its files are only read, it opens the project's settings (closed by sync()).
  let autoClosed = false;
  const autoAsks = () => { const now = projectNow() || project; return !(now.access === "edit" && now.commands === "ask"); };
  const setLevel = async (a) => {
    if (a === "auto" && autoClosed) {
      const now = projectNow() || project;
      sync();
      if (autoAsks()) { projectSettings(now, true); return; }
      if (!(await act(null, () => api("PUT", `/api/projects/${now.id}`, {commands: "auto"})))) return;
      await projectsLoad();
      await route();  // the composer with the new rights; it keeps the draft
      if (chat.ui) chat.ui.setMode("auto");
      return;
    }
    wanted = a; sync(); if (level !== "chat" && !project && !folder.value) folder.open(); else text.focus();
  };
  // What "Auto" means, until the user has read it once.
  const autoWarn = h("div", {class: "small warn-text chat-auto-warn", role: "note", hidden: true}, icon("terminal"), h("span", {}, S("chat_commands_auto_warn")),
    h("button", {type: "button", class: "btn small", onclick: () => { remember("mehteran.autoSeen", "1"); autoWarn.hidden = true; text.focus(); }}, S("tip_ok")));
  // The mode picker, in the box beside the model (as in the desktop apps): a native select, so keys and screen readers work as usual.
  const modePick = h("select", {class: "chat-mode-select", "aria-label": S("chat_mode"), onchange: () => setLevel(modePick.value)});
  const modeBox = h("label", {class: "chat-mode", title: S("chat_mode")}, icon("terminal"), modePick);
  const modeLabel = (m) => S("chat_mode_" + m);
  picker.setLocal(from.privacy === "local");
  const where = h("span", {class: "small warn-text"});
  const setup = h("button", {type: "button", class: "linkish small", hidden: true, onclick: () => go("setup")}, S("go_setup"));
  // Codex opens files only with a part of its own: named in a project, and in the menu of any other chat.
  const addonOf = (p) => (p && chat.accessTool && chat.accessTool[p.name]) || "";
  const addAddon = async (button) => {
    const id = addonOf(chatTargetFor(picker.read(), wantedAccess()).provider);
    try { if (!id || !(await chatInstall(id, button))) return; await chatLoadList(); }
    catch (err) { toast(err.message, true); return; }
    if (project && wanted === "chat") wanted = chatModeOf(project);
    if (addon.isConnected) { sync(); text.focus(); }
  };
  const addon = h("button", {type: "button", class: "linkish small", id: "chat-addon", hidden: true, onclick: (e) => addAddon(e.currentTarget)}, S("install"));
  const hint = usageHint();  // live.js: what is left of the tool's usage limit

  // Team: the chosen model is the Mehterbaşı. It works at once and gives tasks to other models (asks.py); one that cannot
  // use tools makes a plan that waits for the user (team.py), and only with "Chat only": elsewhere the team stays chosen,
  // says why, and the message goes alone. Kept in this browser.
  let teamWanted = recall("mehteran.chatTeam") === "1", teamWhy = false;  // why: chosen while it is off
  const teamNote = h("p", {class: "small chat-team-note", id: "chat-team-note", hidden: true});
  const leads = () => {
    const target = chatTargetFor(picker.read(), wantedAccess());
    return Boolean(target.provider) && (chat.connectors || []).includes(target.provider.name) && !chatNoTools(target);
  };
  const teamOff = () => !leads() && (level !== "chat" || Boolean(project));
  const teamOn = () => teamWanted && !teamOff();
  const setTeam = (on) => {
    teamWanted = on;
    remember("mehteran.chatTeam", on ? "1" : "");
    sync();
  };
  const toggleTeam = () => {
    if (teamOff()) {
      teamWhy = true;
      sync();
      $("#chat-live").textContent = S("chat_team_needs_tool");
      return;
    }
    setTeam(!teamWanted);
  };

  // The connections (connections.py) of this chat: all that are on, without those that the project or this chat left out, and in a chat
  // without a folder without those that work in one.
  let toolsOff = from.tools_off || [];
  const connected = () => (chat.connections || []).filter((c) => !(project && (project.tools_off || []).includes(c.id)) && !(c.project && level === "chat"));
  const toolsBlocked = () => {
    const target = chatTargetFor(picker.read(), wantedAccess()), p = target.provider;
    if (chatNoTools(target)) return S("model_no_tools", {name: chatNoTools(target)});
    return p && !(chat.connectors || []).includes(p.name) ? S(addonOf(p) ? "connection_codex" : "connection_tool_no", {name: p.label || p.name}) : "";
  };
  const toggleTool = (id) => {
    const why = toolsBlocked();
    if (why && addonOf(chatTargetFor(picker.read(), wantedAccess()).provider)) return addAddon(addon);
    if (why) return say(why, true);
    toolsOff = toolsOff.includes(id) ? toolsOff.filter((x) => x !== id) : [...toolsOff, id].sort();
    sync();  // the note on where the text goes
  };

  // The skills (skills.py) that the user chose for the message in the field; the models find a fitting one by themselves too.
  let skills = [];
  const toggleSkill = (name) => {
    if (!skills.includes(name) && skills.length >= 3) return say(S("skill_most", {count: 3}), true);
    skills = skills.includes(name) ? skills.filter((x) => x !== name) : [...skills, name];
    sync();
  };

  // Offers of workflows and missing tools (offers.py), kept in this browser: on at first, but off for the models on this
  // computer (a small one was measured to name none, and to write about the line instead).
  const suggestKey = () => (chatTarget(picker.read()).local ? "mehteran.chatSuggestLocal" : "mehteran.chatSuggest");
  const suggestOn = () => (recall(suggestKey()) || (suggestKey() === "mehteran.chatSuggest" ? "1" : "0")) === "1";

  // "+": files, the team, a schedule, and what the tool may do (when it may do more than chat). A choice that is
  // on shows as a pill in the composer, with its "×". The menu is fixed over the button: the composer may scroll.
  const native = h("input", {type: "file", multiple: true, class: "file-native", tabindex: "-1", "aria-hidden": "true",
    accept: ((INFO && INFO.file_formats) || []).map((f) => "." + f).join(","), onchange: () => { addFiles(native.files); native.value = ""; }});
  const plus = h("button", {type: "button", class: "chat-icon chat-plus", "aria-label": S("chat_more"), title: S("chat_more"),
    "aria-haspopup": "menu", "aria-expanded": "false", "aria-controls": "chat-menu"}, icon("plus"));
  const menu = h("div", {class: "chat-menu", id: "chat-menu", role: "menu", "aria-label": S("chat_more"), hidden: true});
  // checked: a choice that is on (a check after it); why: it cannot be on now (it says why when chosen)
  const item = (name, label, run, {role = "menuitem", checked, why} = {}) => h("button", {type: "button", class: "chat-menu-item", role, tabindex: "-1",
    "aria-checked": role === "menuitem" ? null : String(Boolean(checked)), "aria-disabled": why ? "true" : null, title: why || null,
    onclick: () => { closeMenu(true); run(); }},
  name ? icon(name) : h("span", {class: "chat-menu-space"}), h("span", {}, label), h("span", {class: "chat-menu-check", "aria-hidden": "true"}, "✓"));
  const drawMenu = () => fill(menu,
    item("clip", S("chat_attach"), () => native.click()),
    item("tug", S("chat_team"), toggleTeam, {role: "menuitemcheckbox", checked: teamOn(), why: teamOff() ? S("chat_team_needs_tool") : ""}),
    item("documents", S("chat_suggest"), () => remember(suggestKey(), suggestOn() ? "0" : "1"), {role: "menuitemcheckbox", checked: suggestOn()}),
    item("zurna", S("chat_sound"), () => { remember("mehteran.chatSound", bandCallOn() ? "0" : "1"); bandCall(); }, {role: "menuitemcheckbox", checked: bandCallOn()}),
    item("clock", S("chat_schedule"), chatScheduleForm),
    h("div", {class: "chat-menu-group chat-menu-skills", role: "group", "aria-label": S("skills_title")},
      h("div", {class: "chat-menu-label", "aria-hidden": "true"}, S("skills_title")),
      (chat.skills || []).map((s) => item("skill", s.name, () => toggleSkill(s.name), {role: "menuitemcheckbox", checked: skills.includes(s.name)})),
      item("plus", S("skill_more"), () => go("setup/add"))),
    h("div", {class: "chat-menu-group", role: "group", "aria-label": S("connections_title")},
      h("div", {class: "chat-menu-label", "aria-hidden": "true"}, S("connections_title")),
      connected().map((c) => item("plug", c.name, () => toggleTool(c.id), {role: "menuitemcheckbox", checked: !toolsBlocked() && !toolsOff.includes(c.id), why: toolsBlocked()})),
      item("plus", S("connection_more"), () => go("setup/add"))),
    addonOf(chatTargetFor(picker.read(), wantedAccess()).provider) ? item("folder", S("codex_acp_menu"), () => addAddon(addon)) : null);
  const items = () => [...menu.querySelectorAll(".chat-menu-item")];
  const outside = (e) => { if (!menu.contains(e.target) && !plus.contains(e.target)) closeMenu(false); };
  const onResize = () => closeMenu(false);
  function closeMenu(focus) {
    if (menu.hidden) return;
    menu.hidden = true;
    plus.setAttribute("aria-expanded", "false");
    document.removeEventListener("pointerdown", outside, true);
    removeEventListener("resize", onResize);
    if (focus) plus.focus();
  }
  const openMenu = () => {
    drawMenu();
    menu.hidden = false;
    plus.setAttribute("aria-expanded", "true");
    const r = plus.getBoundingClientRect(), rtl = getComputedStyle(plus).direction === "rtl";
    const width = Math.min(menu.offsetWidth, innerWidth - 16);
    Object.assign(menu.style, {left: `${Math.max(8, Math.min(rtl ? r.right - width : r.left, innerWidth - width - 8))}px`,
      bottom: `${innerHeight - r.top + 8}px`, maxHeight: `${Math.max(160, r.top - 16)}px`});
    document.addEventListener("pointerdown", outside, true);
    addEventListener("resize", onResize);
    items()[0].focus();
  };
  plus.addEventListener("click", () => (menu.hidden ? openMenu() : closeMenu(true)));
  menu.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); closeMenu(true); return; }
    if (e.key === "Tab") { closeMenu(false); return; }
    const all = items(), at = all.indexOf(document.activeElement);
    const next = {ArrowDown: at + 1, ArrowUp: at - 1, Home: 0, End: all.length - 1}[e.key];
    if (next === undefined) return;
    e.preventDefault();
    all[(next + all.length) % all.length].focus();
  });
  menu.addEventListener("focusout", (e) => { if (e.relatedTarget && !menu.contains(e.relatedTarget) && e.relatedTarget !== plus) closeMenu(false); });

  // A question about Mehteran: the model gets the parts of the user guide that fit (guide_help.py).
  let guided = false;
  const setGuide = (on) => { guided = on; sync(); };

  const pills = h("div", {class: "chat-pills"});
  const pill = (name, label, off, why) => h("span", {class: "chat-pill" + (why ? " off" : ""), title: why || null},
    name ? icon(name) : null, h("span", {}, label),
    h("button", {type: "button", class: "chat-pill-x", "aria-label": `${S("remove")}: ${label}`, title: S("remove"),
      onclick: () => { off(); text.focus(); }}, icon("close")));

  // What the chosen tool may do, and where the text goes: drawn again when the model changes or the tools' state comes.
  const sync = () => {
    picker.refresh();
    const model = picker.read(), target = chatTargetFor(model, wantedAccess());
    const p = target.provider;
    // A mode needs its tool's level ("run" for the modes that run commands) and the project's rights: chat.py limits the same.
    // "manual" is allowed in any edit project (chat.py: a project without commands only asks for its file changes)
    const levels = chatLevels(target), byProject = {accept: ["", "ask", "auto"], auto: ["auto"]};
    const shut = Boolean(project && project.access === "edit" && !project.commands && p && (chat.unaskedTools || []).includes(p.name));
    allowed = CHAT_MODES.filter((m) => levels.includes(m === "manual" || m === "auto" ? "run" : CHAT_MODE_RIGHTS[m][0])
      && (m !== "manual" || (p && (chat.manualTools || []).includes(p.name)))
      && !(shut && CHAT_MODE_RIGHTS[m][0] === "edit")
      && !(project && project.access === "read" && CHAT_MODE_RIGHTS[m][0] === "edit")
      && !(project && byProject[m] && !byProject[m].includes(project.commands || "")));
    // what is not allowed falls back to the nearest narrower mode, but never to "plan": that is a way to answer, which the user chooses
    level = allowed.includes(wanted) ? wanted : [...CHAT_MODES.slice(0, CHAT_MODES.indexOf(wanted))].reverse().find((m) => m !== "plan" && allowed.includes(m)
      && (CHAT_MODE_RIGHTS[m][0] !== "edit" || CHAT_MODE_RIGHTS[wanted][0] === "edit")) || "chat";
    autoClosed = Boolean(project) && levels.includes("run") && !allowed.includes("auto");
    fill(modePick, [...allowed, ...(autoClosed ? ["auto"] : [])].map((m) => h("option", {value: m, selected: m === level, title: S("chat_mode_" + m + "_note")},
      modeLabel(m) + (m === "auto" && autoClosed && autoAsks() ? "…" : ""))));
    modeBox.hidden = allowed.length < 2;
    modeBox.title = `${S("chat_mode")}: ${modeLabel(level)} · ${S("chat_mode_" + level + "_note")}`;
    modeBox.dataset.mode = level;
    autoWarn.hidden = level !== "auto" || recall("mehteran.autoSeen") === "1";
    const blocked = teamOff();
    picker.setLead(teamOn());
    teamWhy = teamWhy && blocked;
    teamNote.hidden = !((teamWanted && blocked) || teamWhy);  // why it is off; when on, its pill says it
    teamNote.classList.toggle("warn-text", blocked);
    fill(teamNote, icon("tug"), h("span", {}, S("chat_team_needs_tool")));
    fill(pills, teamWanted ? pill("tug", S("chat_team"), () => { teamWhy = false; setTeam(false); }, blocked ? S("chat_team_needs_tool") : "") : null,
      // in a project the files are what the user expects: that they are closed is said, and one press opens them
      level === "chat" && project && allowed.length > 1 ? h("button", {type: "button", class: "chat-pill project-closed",
        onclick: () => setLevel(allowed.includes(chatModeOf(project)) ? chatModeOf(project) : allowed.filter((m) => m !== "auto").pop())},
        icon("folder"), h("span", {}, projectAccessLabel("chat"))) : null,
      // the project's settings allow no commands: the mode alone would promise them
      (CHAT_MODE_RIGHTS[level][0] === "edit" || (shut && level !== "chat")) && project && !project.commands && levels.includes("run") ? h("button", {type: "button",
        class: "chat-pill project-closed", onclick: () => projectSettings(project)}, icon("terminal"), h("span", {}, S("project_commands_off"))) : null,
      guided ? pill("book", S("chat_start_guide"), () => setGuide(false)) : null,
      skills.map((name) => pill("skill", name, () => toggleSkill(name))));
    folderRow.hidden = level === "chat" || Boolean(project);
    const own = p && ["ollama", "openai-local"].includes(p.name);  // Mehteran runs the tools of these (local_agent.py)
    const runs = levels.includes("run");  // the tool can run commands: the modes that change files ask for them
    const projectSandbox = Boolean(project) && project.sandbox !== false;
    sandboxRow.hidden = !runs || !["manual", "accept", "auto"].includes(level) || Boolean(project && !project.commands);
    sandboxBox.disabled = !chat.sandboxSystem || projectSandbox;
    sandboxBox.checked = chat.sandboxSystem && (projectSandbox || sandboxWanted);
    sandboxNote.textContent = !chat.sandboxSystem ? S("chat_sandbox_unavailable")
      : [S("chat_sandbox_note"), projectSandbox ? S("chat_sandbox_project") : ""].filter(Boolean).join(" ");
    // "auto": its own note says it once (autoWarn), and the mode picker's tooltip
    folderNote.textContent = level === "auto" ? "" : ["manual", "plan"].includes(level) ? S("chat_mode_" + level + "_note")
      : level === "accept" ? (runs ? S("chat_access_run_note") : S(own ? "folder_local_edit" : "chat_access_edit_note"))
        : S(own ? "folder_local_read" : "chat_access_read_note");
    const st = p ? providerInfo(p.name) : null;
    const auto = AUTO_KINDS.includes(model);
    const none = auto && providerStates.data && !autoChoice(model);
    // which tool "Automatic" takes and where the text goes: in the picker's panel; a problem: under the box
    const asked = target.local && !picker.isLocal() && !toolsBlocked() ? connected().filter((c) => !toolsOff.includes(c.id)).map((c) => c.name) : [];
    picker.setNote([auto && autoChoice(model) ? S("auto_now", {name: target.label}) : "",
      st && !st.problem ? S(st.local ? "sent_to_local" : "sent_to", {vendor: st.vendor}) : "",
      asked.length ? S("connections_leave", {names: asked.join(", ")}) : "", teamOn() && leads() ? S("chat_team_hint") : ""].filter(Boolean).join(" · "));
    where.textContent = [none ? S(model === "auto:local" ? "auto_none_local_ui" : "auto_none_ui") : "",
      st && st.problem ? S(st.problem) : "",
      project && !project.exists ? S("project_missing") : "",
      project && p && Object.keys(chat.access).length && allowed.length < 2 ? chatNoTools(target) ? S("model_no_tools", {name: chatNoTools(target)}) : S(addonOf(p) ? "codex_acp_project" : "project_model_closed", {name: p.label || p.name}) : ""].filter(Boolean).join(" · ");
    where.hidden = !where.textContent;
    addon.hidden = !(project && addonOf(p) && allowed.length < 2);
    setup.hidden = !(st && st.problem);  // the tool is not installed or not signed in: that is done on the Setup tab
    hint.show(p ? p.name : "");
    hint.hidden = hint.hidden || !usageLevel(usageOf(p ? p.name : ""));  // the header shows the usage; here only near a limit
    grow();
  };

  // files: added several at a time, pasted or dropped on the chat, removed one by one
  const fileList = h("ul", {class: "chat-chips chat-files"});
  const drawFiles = () => {
    fill(fileList, chat.files.map((f, i) => h("li", {class: "chat-chip"},
      h("span", {class: "chat-chip-name"}, f.name), h("span", {class: "small muted"}, fileSize(f.size)),
      h("button", {type: "button", class: "icon-btn line-icon danger", "aria-label": `${S("remove")}: ${f.name}`, title: S("remove"),
        onclick: () => {
          chat.files.splice(i, 1);
          drawFiles();
          say(chatFilesProblem() || "", true);  // "too many files" or a refusal no longer holds
          (fileList.querySelectorAll(".icon-btn")[i] || text).focus();  // the button is gone: the next file's, else the field
        }}, icon("close")))));
    drawSend();
  };
  const addFiles = (files) => {
    for (const f of files) if (!chat.files.some((c) => c.name === f.name && c.size === f.size)) chat.files.push(f);
    drawFiles();
    say(chatFilesProblem() || "", true);
  };

  const status = h("p", {class: "small chat-status", role: "status", "aria-live": "polite"});
  const say = (message, bad) => { status.textContent = message; status.className = "small chat-status " + (bad ? "warn-text" : "muted"); status.hidden = !message; };
  say("");
  const send = h("button", {type: "button", class: "chat-send", "aria-label": S("chat_send"), title: `${S("chat_send")} (Enter)`, onclick: () => { chatSend(); text.focus(); }},
    icon("up"));
  const stop = h("button", {type: "button", class: "chat-send chat-stop", "aria-label": S("chat_stop"), title: `${S("chat_stop")} (Esc)`, onclick: async (e) => {
    await act(e.currentTarget, () => api("POST", `/api/chat/${chat.id}/cancel`, {}));
  }}, h("span", {class: "chat-stop-mark", "aria-hidden": "true"}));
  const steer = h("button", {type: "button", class: "btn small chat-steer", hidden: true, onclick: () => chatSteer()}, S("chat_live_send"));
  // Keep the stop button's space so the other controls stay in place when a reply begins or ends.
  const drawSend = () => {
    const held = document.activeElement === stop;
    stop.classList.toggle("inactive", !chat.running);
    send.disabled = chat.sending && !chat.queues.get(chat.id)?.length;
    send.classList.toggle("idle", !text.value.trim() && !chat.files.length);
    steer.hidden = !chat.liveInput;
    steer.disabled = chat.sending || !text.value.trim() || Boolean(chat.files.length);
    if (steer.hidden && document.activeElement === steer) text.focus({preventScroll: true});
    if (held && !chat.running) send.focus();  // the hidden button's focus
  };
  function grow() {
    if (CSS.supports("field-sizing", "content")) return;
    const scroll = text.scrollTop;
    text.style.height = "auto";
    text.style.height = text.scrollHeight + "px";
    text.scrollTop = scroll;
  }
  text.addEventListener("input", drawSend);
  // "/" at the start of the field: the commands that begin with what is written, over the box. Tab takes the first one.
  const slashList = h("ul", {class: "chat-slash", id: "chat-slash", role: "list", "aria-label": S("chat_slash_title"), hidden: true});
  const slashFound = () => {
    const typed = text.value.match(/^\/(\S*)$/), word = typed ? typed[1].toLowerCase() : "";
    return typed && !CHAT_SLASH.includes(word) ? CHAT_SLASH.filter((c) => c.startsWith(word)) : [];  // a whole command: the list closes
  };
  const takeSlash = (name) => {
    text.value = `/${name}${["compact", "mode"].includes(name) ? " " : ""}`;
    text.dispatchEvent(new Event("input"));
    text.focus();
  };
  function drawSlash() {
    const found = slashFound();
    slashList.hidden = !found.length;
    fill(slashList, found.map((name) => h("li", {}, h("button", {type: "button", class: "chat-slash-item", onclick: () => takeSlash(name)},
      h("b", {class: "mono"}, "/" + name), h("span", {class: "small muted"}, S("chat_slash_" + name))))));
  }
  text.addEventListener("input", drawSlash);
  text.addEventListener("keydown", (e) => {
    if (e.key !== "Tab" || e.shiftKey || slashList.hidden) return;
    const found = slashFound();
    if (!found.length) return;
    e.preventDefault();
    takeSlash(found[0]);
  });

  const box = h("div", {class: "chat-box"}, slashList, fileList, text, h("div", {class: "chat-lead"}, plus, native), pills,
    h("div", {class: "chat-acts"}, modeBox, h("span", {class: "chat-box-pick", id: "chat-head-pick"}, picker), steer, stop, send), h("div", {class: "chat-more"}, teamNote, autoWarn, folderRow, sandboxRow, status), menu);
  // a file dropped on the chat (chatSetUp) is added here
  chat.ui = {text, picker, sync, sandboxSaved: () => { sandboxTouched = false; }, say, drawSend, drawFiles, grow, drawSlash, setMode: (m) => { const later = m === "auto" && autoClosed; setLevel(m); return later ? "" : level; }, team: teamOn, leads, suggest: suggestOn, skills: () => skills, guide: () => guided, setGuide, clearSkills: () => { skills = []; guided = false; sync(); }, box, addFiles, drawQueue,
    stop: () => { if (chat.running && !stop.disabled) stop.click(); },
    settings: () => ({access: CHAT_MODE_RIGHTS[level][0], commands: CHAT_MODE_RIGHTS[level][1],
      folder: project ? project.folder : level === "chat" ? "" : folder.value, project: project ? project.id : "", privacy: picker.isLocal() ? "local" : "",
      ...(sandboxBox.disabled || !sandboxTouched ? {} : {sandbox: sandboxWanted}), tools_off: toolsOff})};  // only a switch that the user turned is sent
  // under the box, only when there is one: a tool's problem, a usage limit
  // Under the box of an empty chat (style.css shows them only there): a start for a few usual requests.
  const starter = (key, attach) => h("button", {type: "button", class: "btn small", onclick: () => {
    if (!text.value.trim()) { text.value = S(key) + ": "; text.dispatchEvent(new Event("input")); }
    text.focus();
    if (attach) native.click();
  }}, S(key));
  const starters = project ? null : h("div", {class: "chat-starters"}, starter("chat_start_summary", true), starter("chat_start_fix"), starter("chat_start_mail"),
    h("button", {type: "button", class: "btn small guide-start", onclick: chatAskGuide}, S("chat_start_guide")));
  const queueList = h("ul", {class: "chat-queue", "aria-live": "polite"});
  function drawQueue() {
    const queue = chat.queues.get(chat.id) || [];
    queueList.hidden = !queue.length;
    fill(queueList, queue.map((entry) => h("li", {},
      h("span", {class: "small muted"}, entry.error || S(entry.waits ? "chat_queue_folder" : "status_queued")),
      h("span", {class: "chat-queued-text", dir: "auto"}, entry.label || entry.body.text || entry.files.map((file) => file.name).join(", ")),
      entry.paused ? h("button", {type: "button", class: "btn small", onclick: () => {
        entry.paused = false;
        entry.error = "";
        drawQueue();
        chatDrain();
      }}, S("retry")) : null,
      h("button", {type: "button", class: "chat-icon", disabled: entry.sending, "aria-label": S("remove"), title: S("remove"), onclick: () => {
        queue.splice(queue.indexOf(entry), 1);
        if (!queue.length) chat.queues.delete(chat.id);
        drawQueue();
        chatDrain();
      }}, icon("close")))));
  }
  fill($("#chat-composer"), queueList, box, starters, h("div", {class: "chat-foot"}, where, addon, setup, hint),
    INFO && !(INFO.providers || []).length ? h("p", {class: "small warn-text"}, S("no_providers"), " ", h("button", {type: "button", class: "btn small", onclick: () => go("setup")}, S("go_setup"))) : null);
  sync();
  drawFiles();
  drawSend();
  drawQueue();
  grow();
}

// "Ask about Mehteran", under an empty chat and in the guide: the message in the field is about the app itself.
async function chatAskGuide() {
  if (sideOver()) sideDrawer(false);  // the guide was opened from the panel over the page
  if (state.tab !== "chat") {
    location.hash = "chat";
    for (let n = 0; n < 40 && !(state.tab === "chat" && chat.ui?.text.isConnected); n++) await new Promise((done) => setTimeout(done, 100));
  }
  if (!chat.ui) return;
  chat.ui.setGuide(true);
  chat.ui.text.focus();
}

function chatFilesProblem(files = chat.files) {
  const max = Math.min(CHAT_MAX_FILES, INFO.max_files);
  if (files.length > max) return S("files_too_many", {max});
  const big = files.find((f) => f.size > INFO.upload_limit_mb * 1024 * 1024);
  if (big) return S("file_too_large_ui", {name: big.name, limit: INFO.upload_limit_mb});
  if (files.reduce((sum, f) => sum + f.size, 0) > INFO.files_limit_mb * 1024 * 1024) return S("files_too_large_ui", {limit: INFO.files_limit_mb});
  return null;
}

// The conversation of this screen on the server, with the composer's settings: made with the first message.
async function chatEnsure(model, epoch, settings = chat.ui.settings()) {
  const {project, ...want} = settings;
  if (!chat.id) {
    if (project) Object.assign(want, {project});
    const conv = await api("POST", "/api/chat", {model, ...want});
    if (epoch !== chat.epoch) return conv.id;  // the user left meanwhile: the message still goes to it
    chat.drafts.delete(chatDraftKey());
    Object.assign(chat, {id: conv.id, conv});
    history.replaceState(null, "", "#chat/" + conv.id);  // no route(): the screen stays as it is
    state.hash = "chat/" + conv.id;
    chatDrawHead();
    return conv.id;
  }
  const conv = chat.conv, id = chat.id;
  if (want.access !== (conv.access || "chat") || want.folder !== (conv.folder || "") || want.privacy !== (conv.privacy || "")
      || want.commands !== (conv.commands || "") || ("sandbox" in want && want.sandbox !== (conv.sandbox !== false)) || want.tools_off.join() !== (conv.tools_off || []).join()) {
    const saved = await api("PUT", `/api/chat/${id}`, want);
    if (epoch === chat.epoch) Object.assign(chat.conv, saved);
  }
  return id;
}

function chatDrain() {
  const queue = chat.queues.get(chat.id);
  if (!chat.ui || chat.running || chat.sending || !queue?.length || queue[0].paused || queue[0].waits) return;
  if (queue[0].retry) { queue[0].waits = true; chatFolderTry(); return; }
  chatSend(chatBatch(queue));
}

// What goes together as the next message of a queue.
function chatBatch(queue) {
  const [first, ...waiting] = queue;
  if (first.retry) return {entries: [first], body: first.body, files: [], settings: null};
  const options = ({body, settings}) => JSON.stringify({...body, text: "", settings});
  const firstOptions = options(first);
  const entries = [first];
  let text = first.body.text, files = first.files;
  // Use consecutive messages only. A changed model or permission starts a new request.
  for (const entry of waiting) {
    if (entry.paused || options(entry) !== firstOptions) break;
    const combinedText = [text, entry.body.text].filter(Boolean).join("\n\n");
    const combinedFiles = [...files, ...entry.files];
    if (combinedText.length > CHAT_MAX_TEXT || chatFilesProblem(combinedFiles)) break;
    entries.push(entry);
    text = combinedText;
    files = combinedFiles;
  }
  return {entries, body: {...first.body, text}, files, settings: first.settings};
}

// A message that waits because another chat changes files in its folder (423): it is sent when that one ends, also while a third
// chat is on the screen. The settings of its conversation were saved with the first try.
const CHAT_FOLDER_MS = 3000;
let chatFolderTimer = 0;
const chatUploaded = new WeakMap();  // file -> the id of its upload, so that a new try does not send it again
function chatFolderSoon() {
  clearTimeout(chatFolderTimer);
  if ([...chat.queues.values()].some((queue) => queue[0]?.waits)) chatFolderTimer = setTimeout(chatFolderTry, CHAT_FOLDER_MS);
}
async function chatFolderTry() {
  for (const [id, queue] of [...chat.queues]) {
    if (!queue[0]?.waits || queue[0].sending || (chat.id === id && (chat.running || chat.sending))) continue;
    const batch = chatBatch(queue);
    for (const entry of batch.entries) entry.sending = true;
    let sent = null;
    try {
      const ids = [];
      for (const file of batch.files) {
        if (!chatUploaded.has(file)) chatUploaded.set(file, (await api("PUT", `/api/uploads?file=${encodeURIComponent(file.name)}`, undefined, file)).upload);
        ids.push(chatUploaded.get(file));
      }
      sent = batch.entries[0].retry ? await api("POST", `/api/chat/${id}/retry`, batch.body)
        : await api("POST", `/api/chat/${id}/messages`, {...batch.body, files: ids});
      for (const entry of batch.entries) if (queue.includes(entry)) queue.splice(queue.indexOf(entry), 1);  // one may have been removed meanwhile
      if (!queue.length) chat.queues.delete(id);
    } catch (err) {
      if (err.status !== 423 && err.status !== 409) {  // 409: a reply runs there, or too many run
        for (const file of batch.files) chatUploaded.delete(file);
        Object.assign(batch.entries[0], {waits: false, paused: true, error: err.message});
      }
    } finally {
      for (const entry of batch.entries) entry.sending = false;
    }
    if (chat.id === id && chat.ui && !queue[0]?.waits) chat.ui.drawQueue();
    if (!sent) continue;
    if (chat.id === id && batch.entries[0].retry) chatReload();  // the reply before it is gone
    else if (chat.id === id) {
      chat.sentId = sent.id;
      chat.follow = true;
      chat.fastUntil = Date.now() + 3000;
      chatSetRunning(true);
      chatPollSoon(0);
    }
    chatLoadList();
    pollActivity();
  }
  chatFolderSoon();
}

// The commands of the composer, as in the desktop apps: "/" at the start of the field lists them. compact goes to the model
// (chat.py send compact=True); the others are done here.
const CHAT_SLASH = ["compact", "clear", "plan", "manual", "accept", "auto", "mode", "status", "help"];

// A command written in the field: true when it was done here (the field is emptied), {compact: true} for a message that the
// model answers, null for any other text (it goes as it is).
function chatSlash(text) {
  const ui = chat.ui, [word, ...rest] = text.slice(1).split(/\s+/), name = word.toLowerCase(), arg = rest.join(" ").trim();
  if (!CHAT_SLASH.includes(name)) return null;
  const done = (message, bad) => {
    ui.text.value = "";
    chat.drafts.delete(chatDraftKey());
    ui.grow();
    ui.drawSlash();
    ui.drawSend();
    ui.say(message || "", bad);
    return true;
  };
  if (name === "compact") {
    if (!chat.id || !chat.messages.some((m) => m.role === "assistant" && m.status === "ok")) return done(S("chat_compact_nothing"), true);
    return {compact: true};
  }
  if (name === "clear") {
    const project = projectNow();
    done();
    go(project ? "chat/project/" + project.id : "chat");
    return true;
  }
  if (name === "status") {
    if (!projectNow()) return done(S("chat_slash_project_only"), true);
    done();
    chatAsk(S("project_status_ask"));
    return true;
  }
  if (name === "help") return done(CHAT_SLASH.map((c) => `/${c} — ${S("chat_slash_" + c)}`).join(" · "));
  const mode = name === "mode" ? CHAT_MODES.find((m) => m === arg.toLowerCase() || S("chat_mode_" + m).toLocaleLowerCase(LANG) === arg.toLocaleLowerCase(LANG)) : name;
  if (!mode) return done(S("chat_slash_modes", {modes: CHAT_MODES.join(", ")}), true);
  const now = ui.setMode(mode);
  if (!now) return done();  // the project allows "Auto" first, or its settings open
  return done(now === mode ? S("chat_mode_now", {mode: S("chat_mode_" + mode)}) : S("chat_mode_unavailable", {mode: S("chat_mode_" + mode)}), now !== mode);
}

// A message from a button: it goes as a waiting one does, and what the user has written stays in the field.
function chatAsk(text) {
  const ui = chat.ui, queue = chat.queues.get(chat.id) || [];
  queue.push({body: {text, model: ui.picker.read(), team: false, ask: false, suggest: false, skills: [], guide: false}, files: [], settings: ui.settings()});
  chat.queues.set(chat.id, queue);
  ui.drawQueue();
  chatDrain();
}

async function chatSteer() {
  const ui = chat.ui, token = chat.liveInput, epoch = chat.epoch, id = chat.id;
  if (!ui || !token || !id || chat.sending || chat.files.length) return;
  const draft = ui.text.value, text = draft.trim();
  if (!text) return;
  chat.sending = true;
  ui.drawSend();
  ui.say("");
  try {
    await api("POST", `/api/chat/${id}/steer`, {token, text});
    if (epoch !== chat.epoch) return;
    if (ui.text.value === draft) {
      ui.text.value = "";
      chat.drafts.delete(chatDraftKey());
      ui.grow();
    }
    chatPollSoon(0);
  } catch (err) {
    if (epoch === chat.epoch) ui.say(err.message, true);
  } finally {
    chat.sending = false;
    chat.ui?.drawSend();
    if (epoch === chat.epoch) ui.text.focus({preventScroll: true});
  }
}

async function chatSend(queued) {
  const ui = chat.ui;
  const queue = chat.queues.get(chat.id) || [];
  if (!ui || (chat.sending && (queued || !queue.length))) return;
  const ask = ui.team() && ui.leads(), team = ui.team() && !ask;
  const body = queued ? queued.body : {text: ui.text.value.trim(), model: ui.picker.read(), team, ask,
    suggest: ui.suggest(), skills: ui.skills(), guide: ui.guide()};
  const {text, model} = body, files = queued ? queued.files : chat.files.slice();
  const settings = queued ? queued.settings : ui.settings();
  if (!text && !files.length) return;
  const problem = !queued && chatFilesProblem();
  if (problem) return ui.say(problem, true);
  const epoch = chat.epoch;
  const clearDraft = () => {
    if (ui.text.value.trim() === text) {
      ui.text.value = "";
      chat.drafts.delete(chatDraftKey());
      ui.clearSkills();
      ui.grow();
      ui.drawSlash();
    }
    chat.files = chat.files.filter((file) => !files.includes(file));
    ui.drawFiles();
  };
  if (!queued && !files.length && text.startsWith("/")) {  // a command of the composer (CHAT_SLASH)
    const done = chatSlash(text);
    if (done === true) return;
    if (done) Object.assign(body, done, {team: false, ask: false, suggest: false, guide: false});
  }
  if (!queued && !files.length && ADDON_COMMAND.test(text)) {  // an install command: no model is needed for it
    if (chat.sending) return;
    chat.sending = true;
    ui.say(S("plugin_looking"));
    try {
      if (await addonOpen({command: text}, () => { if (ui.text.value.trim() === text) { ui.text.value = ""; ui.grow(); } chatLoadList(); })) return ui.say("");
    } catch (err) { return ui.say(err.message, true); }
    finally { chat.sending = false; }
    if (epoch !== chat.epoch) return;
  }
  if (!queued && (chat.running || queue.length)) {
    queue.push({body, files, settings});
    chat.queues.set(chat.id, queue);
    clearDraft();
    ui.drawQueue();
    chatDrain();
    return;
  }
  chat.sending = true;
  if (queued) {
    for (const entry of queued.entries) entry.sending = true;
    ui.drawQueue();
  }
  ui.drawSend();
  ui.say("");
  chatMarkLast();
  const made = !chat.id;
  let id = null;
  try {
    if (!(await chatCloudOk(model, body.ask || body.team, settings.privacy === "local")) || epoch !== chat.epoch) {
      if (queued && epoch === chat.epoch) queued.entries[0].paused = true;
      return;
    }
    id = await chatEnsure(model, epoch, settings);
    const ids = [];
    for (const file of files) {
      if (epoch === chat.epoch) ui.say(S("uploading", {name: file.name}));
      ids.push((await api("PUT", `/api/uploads?file=${encodeURIComponent(file.name)}`, undefined, file)).upload);
    }
    const sent = await api("POST", `/api/chat/${id}/messages`, {...body, files: ids});
    remember("mehteran.chatModel", model);
    if (queued) {
      for (const entry of queued.entries) if (queue.includes(entry)) queue.splice(queue.indexOf(entry), 1);  // a retry may stand before them now
      if (!queue.length) chat.queues.delete(id);
    }
    if (epoch !== chat.epoch) return;
    chat.sentId = sent.id;
    if (!queued) clearDraft();
    ui.say("");
    chat.follow = true;
    chat.sending = false;
    chat.fastUntil = Date.now() + 3000;
    chatSetRunning(true);
    chatPollSoon(0);
    chatLoadList();
    pollActivity();
  } catch (err) {
    if (err.status === 423 && id) {  // another chat changes files in the folder: the message waits for it
      if (queued) for (const entry of queued.entries) entry.waits = true;
      else {
        chat.queues.set(id, [...(chat.queues.get(id) || []), {body, files, settings, waits: true}]);
        if (epoch === chat.epoch) { clearDraft(); ui.say(""); }
      }
      chatFolderSoon();
      return;
    }
    if (made && id) {  // the conversation was made for this message, which was refused: it is not left behind empty
      let gone = false;
      try { await api("DELETE", `/api/chat/${id}`, {}); gone = true; } catch { /* it stays, with what it holds */ }
      if (gone && epoch === chat.epoch && chat.id === id) {
        Object.assign(chat, {id: null, conv: null});
        state.hash = chat.project ? "chat/project/" + chat.project : "chat";
        history.replaceState(null, "", "#" + state.hash);
        chat.drafts.delete(id);
        chat.drafts.set(chatDraftKey(), ui.text.value);
        chatDrawHead();
      }
    }
    if (queued) Object.assign(queued.entries[0], {paused: true, error: err.message});
    else if (epoch === chat.epoch) ui.say(err.message, true);
  } finally {
    if (queued) for (const entry of queued.entries) entry.sending = false;
    chat.sending = false;
    if (chat.ui) { chat.ui.drawSend(); chat.ui.drawQueue(); }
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
    chat.drafts.delete(chatDraftKey());
    ui.grow();
    if (!chat.id && item.conversation) go("chat/" + item.conversation); else chatLoadList();
  }},
  h("div", {class: "dialog-head"}, h("h3", {id: "confirm-title"}, S("chat_schedule_title"))),
  h("div", {class: "layout-body stack"},
    h("p", {class: "small muted"}, S("chat_schedule_lede", {model: chatModelName(model)})),
    h("blockquote", {class: "chat-quote", dir: "auto"}, prompt),
    h("div", {class: "stack sched-box"}, rule),
    h("label", {class: "fld-label", for: "chat-sched-name"}, S("schedule_name")), name,
    h("p", {class: "small muted"}, S("chat_schedule_hint")), backgroundNote(), status),  // history.js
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
    local.disabled = !auto.checked;
  }});
  // models on this computer: a second choice, off at first (a small model suggests after many replies)
  const local = h("input", {type: "checkbox", onchange: async () => {
    if (!(await act(local, () => api("PUT", "/api/memory", {auto_local: local.checked})))) local.checked = !local.checked;
  }});
  const text = h("input", {type: "text", id: "memory-new", maxlength: 500, dir: "auto", autocomplete: "off", placeholder: S("memory_add_placeholder")});
  const load = async () => {
    let data;
    try { data = await api("GET", "/api/memory"); } catch (err) { status.textContent = err.message; return; }
    auto.checked = Boolean(data.auto);
    local.checked = Boolean(data.auto_local);
    local.disabled = !auto.checked;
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
          fact.source === "chat" ? (fact.conversation ? h("button", {type: "button", class: "linkish small", onclick: () => go("chat/" + fact.conversation)}, S(suggested ? "memory_suggested_in_chat" : "memory_from_chat"))
            : S(suggested ? "memory_suggested_in_chat" : "memory_from_chat")) : S("memory_from_you"),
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
    h("label", {class: "check memory-auto-local"}, local, h("span", {}, S("memory_auto_local"))),
    h("p", {class: "small muted memory-auto-note"}, S("memory_auto_local_note")),
    h("form", {class: "row memory-add", onsubmit: async (e) => {
      e.preventDefault();
      if (!text.value.trim()) return text.focus();
      if (await change(() => api("POST", "/api/memory", {text: text.value.trim()}))) text.value = "";
      text.focus();
    }}, h("label", {class: "visually-hidden", for: "memory-new"}, S("memory_fact")), text, h("button", {type: "submit", class: "btn primary"}, S("memory_add"))),
    status, list);
  await load();
}
