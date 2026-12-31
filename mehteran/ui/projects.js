// Mehteran: the projects of the Chat tab (mehteran/projects.py) and the file changes under a reply (checkpoints.py).
//   #chat/project/<id>   a new chat in a project; its chats are listed under it on the left
// - A project is a folder on the disk: a new one, or one that exists. Its chats take the folder, and at most its rights.
// - The start page of a project: its folder, "Open in VS Code", its rules (AGENTS.md) and status (docs/status.md).
// - Under a reply that changed files: the files, each with its change line by line, "Open in VS Code" at the changed
//   line, and "Undo" (the files as they were before that message) with "Do it again".
// chat.js calls these functions; as chat.js, this file uses app.js's helpers only when called.
"use strict";

const PROJECT_FILES = 8;  // files of a reply that are shown at once; the rest under "more"
const projectById = (id) => (id && (chat.projects || []).find((p) => p.id === id)) || null;
// The project of the chat on the screen, also of one that is not made yet.
const projectNow = () => projectById(chat.conv ? chat.conv.project : chat.id ? (chat.list.find((c) => c.id === chat.id) || {}).project : chat.project);
const projectAccessLabel = (level) => (level === "run" ? S("project_access_run") : level === "edit" ? S("project_access_edit")
  : level === "read" ? S("project_access_read") : S("project_access_chat"));

async function projectsLoad() {
  let data;
  try { data = await api("GET", "/api/projects"); } catch { return; }  // the list of the chats says what is wrong
  Object.assign(chat, {projects: data.projects, projectRoot: data.root, vscode: data.vscode});
}

// VS Code, or the file manager where VS Code is not installed. at: {path, line} of a file.
const projectOpenLabel = () => (chat.vscode ? S("project_open_vscode") : S("project_open_folder"));
const projectOpen = (button, base, at = {}, editor = chat.vscode) => act(button, () => api("POST", `${base}/open`, {...at, editor: Boolean(editor)}));

// --- the list on the left ------------------------------------------------------------------------------------------
// Collapsible projects (like ChatGPT): the "Projects" section and each project's chat list remember their state.
const PROJECT_OPEN_KEY = "mehteran.projects.open";
const PROJECT_FOLD_KEY = "mehteran.projects.folded";
const projectFold = {ready: false, saved: false, folded: false, open: new Set()};

function projectFoldLoad() {
  if (projectFold.ready) return;
  projectFold.ready = true;
  let stored = null;
  try {
    projectFold.folded = localStorage.getItem(PROJECT_FOLD_KEY) === "1";
    stored = localStorage.getItem(PROJECT_OPEN_KEY);
  } catch { /* no storage */ }
  if (stored != null) {
    projectFold.saved = true;
    try {
      const list = JSON.parse(stored);
      if (Array.isArray(list)) list.forEach((id) => { if (typeof id === "string" && id) projectFold.open.add(id); });
    } catch { /* ignore broken value */ }
  }
}

function projectFoldSync() {
  projectFoldLoad();
  if (!projectFold.saved) {
    const active = projectNow();
    if (active) projectFold.open.add(active.id);
  }
}

function projectFoldSave() {
  projectFold.saved = true;
  try {
    localStorage.setItem(PROJECT_FOLD_KEY, projectFold.folded ? "1" : "0");
    localStorage.setItem(PROJECT_OPEN_KEY, JSON.stringify([...projectFold.open]));
  } catch { /* no storage */ }
}

function projectIsOpen(id) {
  projectFoldSync();
  return projectFold.open.has(id);
}

function projectSetOpen(id, on) {
  projectFoldSync();
  if (on) { projectFold.folded = false; projectFold.open.add(id); }
  else projectFold.open.delete(id);
  projectFoldSave();
}

function projectToggle(id) {
  projectFoldSync();
  if (projectFold.open.has(id)) projectFold.open.delete(id);
  else projectFold.open.add(id);
  projectFoldSave();
  chatDrawList();
}

function projectToggleSection() {
  projectFoldSync();
  projectFold.folded = !projectFold.folded;
  projectFoldSave();
  chatDrawList();
}

function projectListKey() {
  projectFoldSync();
  return `${projectFold.folded ? 1 : 0}:${[...projectFold.open].sort().join(",")}`;
}

// The projects over the days; each project expands and collapses its own chats. row: chat.js's row of a chat.
function projectRows(chats, row) {
  projectFoldSync();
  const open = projectNow(), folded = projectFold.folded;
  const projects = (chat.projects || []).slice().sort((a, b) => a.name.localeCompare(b.name, LANG));
  const ids = new Set(projects.map((p) => p.id));
  const anyRunning = folded && chats.some((c) => ids.has(c.project) && c.running);
  const head = h("li", {class: "project-head"},
    h("button", {type: "button", id: "chat-projects-toggle", class: "project-head-toggle", "aria-expanded": String(!folded),
      onclick: projectToggleSection},
      h("span", {class: "project-chevron", "aria-hidden": "true"}, icon("chevron")),
      h("span", {}, S("projects_title")),
      anyRunning ? h("span", {class: "dot", role: "img", "aria-label": S("chat_row_writing"), title: S("chat_row_writing")}) : null));
  if (folded) return [head];
  const line = (p) => {
    const here = open === p, mine = chats.filter((c) => c.project === p.id);
    const expanded = mine.length > 0 && projectIsOpen(p.id);
    const activeStart = here && !chat.id, hasActive = here && Boolean(chat.id) && !expanded;
    const toggleLabel = S(expanded ? "project_chats_hide" : "project_chats_show", {name: p.name});
    const fresh = S("project_chat_new", {name: p.name});
    return [h("li", {class: "chat-row project-row" + (activeStart ? " active" : hasActive ? " has-active" : ""), "data-id": p.id},
      h("button", {type: "button", class: "project-toggle" + (mine.length ? "" : " empty"),
        disabled: !mine.length, tabindex: mine.length ? null : "-1", "aria-hidden": mine.length ? null : "true",
        "aria-expanded": mine.length ? String(expanded) : null, "aria-label": mine.length ? toggleLabel : null,
        title: mine.length ? toggleLabel : null, onclick: () => projectToggle(p.id)},
        h("span", {class: "project-chevron", "aria-hidden": "true"}, icon("chevron"))),
      h("button", {type: "button", class: "chat-row-open", "aria-current": activeStart ? "true" : null, title: p.folder,
        onclick: () => { if (activeStart && mine.length) projectToggle(p.id); else { projectSetOpen(p.id, true); projectChatNew(p); } }},
        h("span", {class: "chat-row-line"}, icon("folder"), h("span", {class: "chat-row-title", dir: "auto"}, p.name),
          !expanded && mine.some((c) => c.running) ? h("span", {class: "dot", role: "img", "aria-label": S("chat_row_writing"), title: S("chat_row_writing")}) : null,
          !expanded && mine.length ? h("span", {class: "small muted project-count", "aria-hidden": "true"}, String(mine.length)) : null)),
      h("span", {class: "chat-row-acts"},
        h("button", {type: "button", class: "chat-icon", "aria-label": fresh, title: fresh,
          onclick: () => { projectSetOpen(p.id, true); projectChatNew(p); }}, icon("compose")),
        h("button", {type: "button", class: "chat-icon", "aria-label": `${S("project_settings")}: ${p.name}`,
          title: S("project_settings"), onclick: () => projectSettings(p)}, icon("edit")))),
    expanded ? mine.map((c) => { const el = row(c); el.classList.add("in-project"); return el; }) : null];
  };
  return [head,
    h("li", {class: "chat-row project-new"}, h("button", {type: "button", class: "chat-row-open", onclick: projectNew},
      h("span", {class: "chat-row-line"}, icon("plus"), h("span", {class: "chat-row-title"}, S("project_new"))))),
    projects.map(line)];
}

// --- the start page of a project and the head of its chats ----------------------------------------------------------
const projectDay = (at) => new Intl.RelativeTimeFormat(LANG, {numeric: "auto"}).format(
  Math.round((new Date(at * 1000).setHours(0, 0, 0, 0) - new Date().setHours(0, 0, 0, 0)) / 86400000), "day");

// What every model of the project gets from its files, in one line; a missing part is said too.
const projectMemory = ({rules, status, decisions}) => h("p", {class: "small muted project-memory"},
  [rules ? S("project_rules_written") : S("project_rules_none"), status ? S("project_status_at", {when: projectDay(status)}) : S("project_status_none"),
    decisions ? S("project_decisions", {count: decisions}) : null].filter(Boolean).join(" · "));

// The request stands in the field: the user chooses the model, may change the text, and sends it.
function projectRules() {
  const {text} = chat.ui, ask = S("project_rules_ask");
  if (!text.value.includes(ask)) text.value = [text.value.trim(), ask].filter(Boolean).join("\n\n");
  text.dispatchEvent(new Event("input"));
  text.focus();
}

function projectStart(p) {
  const base = `/api/projects/${p.id}`, link = (text, at, editor) => h("button", {type: "button", class: "btn small",
    onclick: (e) => projectOpen(e.currentTarget, base, at, editor)}, text);
  return h("div", {class: "chat-empty project-start"}, h("h2", {dir: "auto"}, icon("folder"), h("span", {}, p.name)),
    h("p", {class: "mono small muted project-path", dir: "ltr"}, p.folder),
    p.exists ? projectMemory(p.memory) : null,
    p.exists && !p.memory.rules && p.access === "edit" ? h("button", {type: "button", class: "btn primary project-rules", onclick: projectRules}, S("project_rules_make")) : null,
    p.exists ? h("div", {class: "row project-links"}, chat.vscode ? link(S("project_open_vscode"), {}, true) : null, link(S("project_open_folder"), {}, false),
      p.docs.includes("AGENTS.md") ? link(S("project_rules"), {path: "AGENTS.md"}) : null,
      p.docs.includes("docs/status.md") ? link(S("project_status"), {path: "docs/status.md"}) : null,
      h("button", {type: "button", class: "btn small", onclick: () => projectSettings(p)}, S("project_settings")))
      : h("p", {class: "warn-text small"}, S("project_missing")));
}

// A new chat of the project: its empty page, with the composer ready.
function projectChatNew(p) {
  projectSetOpen(p.id, true);
  go("chat/project/" + p.id);
  chatDrawList();
  requestAnimationFrame(() => chat.ui?.text.focus());
}

function projectHead(p) {
  const fresh = S("project_chat_new", {name: p.name});
  return [h("button", {type: "button", class: "chat-icon project-chip", title: p.folder, onclick: () => go("chat/project/" + p.id)},
    icon("folder"), h("span", {dir: "auto"}, p.name)),
  chat.id ? h("button", {type: "button", class: "chat-icon project-chat-new", "aria-label": fresh, title: fresh, onclick: () => projectChatNew(p)}, icon("compose")) : null,
  p.exists ? h("button", {type: "button", class: "chat-icon", "aria-label": projectOpenLabel(), title: projectOpenLabel(),
    onclick: (e) => projectOpen(e.currentTarget, `/api/projects/${p.id}`)}, icon("developers")) : null];
}

// --- the dialogs -----------------------------------------------------------------------------------------------------
const projectField = (id, label, control, note) => h("div", {class: "stack project-field"}, h("label", {class: "fld-label", for: id}, label), control,
  note ? h("p", {class: "small muted", id: id + "-note"}, note) : null);

// The name of the new folder from the project's name: small letters without accents, with hyphens.
const projectFolderName = (name) => name.trim().toLocaleLowerCase("en").replace(/ı/g, "i").replace(/ß/g, "ss").normalize("NFKD").replace(/\p{M}+/gu, "")
  .replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-+|-+$/g, "").slice(0, 60);

function projectDialog(title, ok, body, submit, extra) {
  const dialog = $("#confirm-dialog");
  const status = h("p", {class: "small warn-text", role: "alert"});
  const button = h("button", {type: "submit", class: "btn primary"}, ok);
  fill(dialog, h("form", {onsubmit: async (e) => {
    e.preventDefault();
    status.textContent = "";
    button.disabled = true;
    try { if ((await submit()) !== false) dialog.close(); }  // false: the window shows something else now
    catch (err) { status.textContent = err.message; }
    finally { button.disabled = false; }
  }}, h("div", {class: "dialog-head"}, h("h3", {id: "confirm-title"}, title)), h("div", {class: "layout-body stack"}, body, status),
  h("div", {class: "dialog-foot row"}, extra || null, h("button", {type: "button", class: "btn", onclick: () => dialog.close()}, S("cancel_action")), button)));
  if (!dialog.open) dialog.showModal();
  return dialog;
}

function projectNew() {
  const text = (id, more) => h("input", {type: "text", id, autocomplete: "off", ...more});
  const name = text("project-name", {maxlength: 80, required: true, dir: "auto"});
  const root = folderField("project-root", {value: chat.projectRoot || "", onpick: () => draw()});
  // an existing folder names the project, until the user writes a name
  const folder = folderField("project-folder", {onpick: (path) => { if (!named) name.value = folderName(path); }});
  const purpose = h("textarea", {id: "project-purpose", rows: 2, maxlength: 2000, dir: "auto"});
  const docs = h("input", {type: "checkbox", id: "project-docs", checked: true});
  let kind = "new", named = false;  // named: the user wrote the project's name
  const directory = () => projectFolderName(name.value) || "project";
  const will = h("p", {class: "small muted project-will", dir: "auto"});
  const made = h("div", {class: "stack"}, projectField("project-root", S("project_root"), root), will);
  const found = projectField("project-folder", S("chat_folder"), folder);
  const why = projectField("project-purpose", S("project_purpose"), purpose, S("project_purpose_note"));
  const kinds = h("div", {class: "project-kinds", role: "radiogroup", "aria-label": S("project_where")});
  const draw = () => {
    fill(kinds, [["new", S("project_kind_new")], ["existing", S("project_kind_existing")]].map(([id, label]) => h("label", {class: "check"},
      h("input", {type: "radio", name: "project-kind", value: id, checked: kind === id, onchange: () => {
        kind = id;
        docs.checked = id === "new";  // files are not written into a folder with work in it unless the user asks
        draw();
        kinds.querySelector("input:checked").focus();
      }}), h("span", {}, label))));
    made.hidden = kind !== "new";
    found.hidden = kind === "new";
    why.hidden = !docs.checked;
    will.textContent = name.value.trim() ? S("project_will_make", {path: root.value.replace(/[\\/]$/, "") + (root.value.includes("\\") ? "\\" : "/") + directory()}) : "";
  };
  name.addEventListener("input", () => { named = Boolean(name.value); draw(); });
  docs.addEventListener("change", draw);
  draw();
  projectDialog(S("project_new"), S("project_create"), [kinds, found, projectField("project-name", S("project_name"), name), made,
    h("label", {class: "check"}, docs, h("span", {}, S("project_docs"))), why,
    h("p", {class: "small muted"}, S("project_edit_note"))], async () => {
    const project = await api("POST", "/api/projects", {name: name.value, docs: docs.checked, purpose: docs.checked ? purpose.value : "",
      ...(kind === "new" ? {root: root.value, directory: directory()} : {folder: folder.value})});
    projectSetOpen(project.id, true);
    await projectsLoad();
    go("chat/project/" + project.id);
  });
  name.focus();
}

// auto: opened from the mode "Auto" of a chat, which the project does not allow yet: its box is shown, and once it is saved the
// chat takes that mode. The user ticks the box.
function projectSettings(p, auto = false) {
  const name = h("input", {type: "text", id: "project-name", maxlength: 80, required: true, value: p.name, dir: "auto", autocomplete: "off"});
  const access = h("select", {id: "project-access"}, ["run", "edit", "read"].map((a) => h("option", {value: a, selected: (auto ? "run" : chatLevelOf(p)) === a}, projectAccessLabel(a))));
  // Commands (command_guard.py): "Run simple commands without asking", and the patterns that the user allowed for always in its chats.
  const unasked = h("input", {type: "checkbox", id: "project-unasked", checked: p.commands === "auto"});
  let kept = [...(p.allowed_commands || [])];
  const keptList = h("ul", {class: "plain project-allowed"});
  const drawKept = () => fill(keptList, kept.length ? kept.map((pattern) => h("li", {class: "row"}, h("code", {dir: "ltr"}, pattern),
    h("button", {type: "button", class: "chat-icon", "aria-label": `${S("remove")}: ${pattern}`, title: S("remove"), onclick: () => {
      kept = kept.filter((x) => x !== pattern);
      drawKept();
      access.focus();
    }}, icon("close")))) : h("li", {class: "small muted"}, S("project_allowed_none")));
  drawKept();
  // The commands' sandbox (docs/decisions/0002): on unless the user turned it off; only on macOS for now (chat.sandboxSystem).
  const sandboxed = h("input", {type: "checkbox", id: "project-sandbox", "aria-describedby": "project-sandbox-note",
    checked: chat.sandboxSystem && p.sandbox !== false, disabled: !chat.sandboxSystem});
  const commands = h("div", {class: "stack project-field"},
    h("label", {class: "check"}, unasked, h("span", {}, S("chat_commands_auto"))),
    h("p", {class: "small warn-text"}, S("chat_commands_auto_warn")),
    h("label", {class: "check"}, sandboxed, h("span", {}, S("chat_sandbox"))),
    h("p", {class: "small muted", id: "project-sandbox-note"}, S(chat.sandboxSystem ? "chat_sandbox_note" : "chat_sandbox_unavailable")),
    h("span", {class: "fld-label"}, S("project_allowed")), keptList);
  const drawCommands = () => { commands.hidden = access.value !== "run"; };
  access.addEventListener("change", drawCommands);
  drawCommands();
  const local = h("input", {type: "checkbox", checked: p.privacy === "local"});
  const shared = h("input", {type: "checkbox", id: "project-chats", checked: p.shared_chats !== false});
  const searched = h("input", {type: "checkbox", id: "project-documents", checked: p.search_documents !== false});
  const mapped = h("input", {type: "checkbox", id: "project-code-map", checked: p.code_map !== false});
  const model = chatModelPicker(p.model || "auto");
  const connected = connectionChoice(p.tools_off || []);
  const remove = h("button", {type: "button", class: "btn danger project-remove", onclick: async () => {
    dialog.close();
    if (!(await askConfirm(S("project_remove_title", {name: p.name}), [S("project_remove_text"), p.folder], S("project_remove"), true))) return;
    if (!(await act(null, () => api("DELETE", `/api/projects/${p.id}`, {})))) return;
    projectSetOpen(p.id, false);
    const here = projectNow() === p, id = chat.id;
    await projectsLoad();
    if (here) { if (id) route(); else go("chat"); } else chatLoadList();
  }}, S("project_remove"));
  const dialog = projectDialog(S("project_settings"), S("save"), [h("p", {class: "mono small muted project-path", dir: "ltr"}, p.folder),
    projectField("project-name", S("project_name"), name),
    projectField("project-access", S("project_access"), access, S("project_access_note")), commands,
    h("div", {class: "stack project-field"}, h("span", {class: "fld-label"}, S("project_model")), model),
    h("label", {class: "check"}, local, h("span", {}, S("privacy_local_label"))),
    h("div", {class: "stack"}, h("label", {class: "check"}, shared, h("span", {}, S("project_chats"))),
      h("p", {class: "small muted"}, S("project_chats_note"))),
    h("div", {class: "stack"}, h("label", {class: "check"}, searched, h("span", {}, S("project_documents"))),
      h("p", {class: "small muted"}, S("project_documents_note"))),
    h("div", {class: "stack"}, h("label", {class: "check"}, mapped, h("span", {}, S("project_code_map"))),
      h("p", {class: "small muted"}, S("project_code_map_note"), p.code_map_ready ? null : [" ", h("a", {href: "#setup/tools", onclick: () => dialog.close()}, S("code_map_install_title"))])), connected.el], async () => {
    const run = access.value === "run";
    await api("PUT", `/api/projects/${p.id}`, {name: name.value, access: run ? "edit" : access.value, commands: !run ? "" : unasked.checked ? "auto" : "ask",
      allowed_commands: kept, ...(chat.sandboxSystem && run ? {sandbox: sandboxed.checked} : {}), privacy: local.checked ? "local" : "", model: model.read(),
      tools_off: connected.read(), shared_chats: shared.checked, search_documents: searched.checked, code_map: mapped.checked});
    await projectsLoad();
    await route();  // the page and the composer show the new rights
    if (auto && run && unasked.checked && chat.ui) chat.ui.setMode("auto");
  }, remove);
  (auto ? unasked : name).focus();
}

// --- the files that a reply changed -----------------------------------------------------------------------------------
const PROJECT_MARKS = {added: "+", deleted: "−", changed: "~"};
const projectKind = (kind) => (kind === "added" ? S("changes_added") : kind === "deleted" ? S("changes_deleted") : S("changes_changed"));

const projectDiff = (path, lines) => (lines && lines.length ? h("pre", {class: "mono", dir: "ltr", tabindex: "0", "aria-label": path}, lines.map((line) =>
  h("span", {class: line[0] === "+" ? "add" : line[0] === "-" ? "del" : line.startsWith("@@") ? "hunk" : null}, line || " ")))
  : h("p", {class: "small muted"}, S("changes_no_lines")));

function chatChanges(m) {
  const c = m.changes;
  if (!c) return null;
  if (c.unknown) return h("p", {class: "small warn-text"}, S("changes_unknown"));
  const base = `/api/chat/${chat.id}`;
  const file = (f) => {
    const box = h("div", {class: "change-diff", hidden: true});
    const toggle = h("button", {type: "button", class: "change-open", "aria-expanded": "false", onclick: async () => {
      if (!box.hidden) { box.hidden = true; toggle.setAttribute("aria-expanded", "false"); return; }
      if (!box.firstChild) {
        const data = await act(toggle, () => api("POST", `${base}/diff`, {message: c.message, path: f.path}));
        if (!data) return;
        fill(box, projectDiff(f.path, data.lines));
      }
      box.hidden = false;
      toggle.setAttribute("aria-expanded", "true");
      toggle.focus();
    }}, h("span", {class: "change-mark " + f.kind, role: "img", "aria-label": projectKind(f.kind), title: projectKind(f.kind)}, PROJECT_MARKS[f.kind]),
    h("span", {class: "mono change-path", dir: "ltr"}, f.path));
    return h("li", {}, h("div", {class: "change-row"}, toggle,
      f.kind === "deleted" || c.undone ? null : h("button", {type: "button", class: "chat-icon", "aria-label": `${projectOpenLabel()}: ${f.path}`, title: projectOpenLabel(),
        onclick: (e) => projectOpen(e.currentTarget, base, {path: f.path, line: f.line})}, icon("developers"))),
    f.path === "AGENTS.md" && !c.undone ? h("p", {class: "small warn-text change-note"}, S("changes_rules")) : null, box);
  };
  const more = c.files.slice(PROJECT_FILES), unseen = c.total - c.files.length;
  return h("section", {class: "chat-changes" + (c.undone ? " undone" : ""), "aria-label": S("changes_title")},
    h("div", {class: "row change-head"}, icon("folder"), h("strong", {}, c.undone ? S("changes_undone") : S(c.total === 1 ? "changes_one" : "changes_many", {count: c.total})),
      h("span", {class: "grow"}),
      c.undo ? h("button", {type: "button", class: "btn small change-undo", onclick: (e) => chatUndo(e.currentTarget, c, false)}, S("changes_undo")) : null,
      c.redo ? h("button", {type: "button", class: "btn small change-undo", onclick: (e) => chatUndo(e.currentTarget, c, true)}, S("changes_redo")) : null),
    h("ul", {class: "change-list"}, c.files.slice(0, PROJECT_FILES).map(file)),
    more.length ? h("details", {}, h("summary", {class: "small"}, S("changes_more", {count: c.total - PROJECT_FILES})), h("ul", {class: "change-list"}, more.map(file)),
      unseen > 0 ? h("p", {class: "small muted"}, S("changes_more", {count: unseen})) : null) : null,
    // chat.js shows it under the last reply only (chatMarkLast)
    projectNow() && !c.undone && !c.files.some((f) => f.path === "docs/status.md") ? h("button", {type: "button", class: "btn small change-status", hidden: true,
      onclick: (e) => { e.currentTarget.disabled = true; chatAsk(S("project_status_ask")); }}, S("project_status_make")) : null);
}

// The files that would change are named first; the server does it only while the folder is still as the user saw it.
async function chatUndo(button, c, redo) {
  const url = `/api/chat/${chat.id}/undo`, epoch = chat.epoch;
  const plan = await act(button, () => api("POST", url, {message: c.message, redo}));
  if (!plan || epoch !== chat.epoch) return;
  const names = (files) => files.slice(0, 8).map((f) => f.path).join(", ") + (files.length > 8 ? ", " + S("changes_more", {count: files.length - 8}) : "");
  const back = plan.files.filter((f) => !f.left), since = back.filter((f) => f.since), left = plan.files.filter((f) => f.left);
  const lines = [back.length ? `${S(redo ? "changes_redo_files" : "changes_undo_files")} ${names(back)}` : S("changes_nothing"),
    !redo && plan.messages > 1 ? S("changes_later", {count: plan.messages - 1, others: plan.others}) : "",
    since.length ? `${S("changes_since")} ${names(since)}` : "", left.length ? `${S("changes_left")} ${names(left)}` : ""];
  if (!(await askConfirm(S(redo ? "changes_redo_title" : "changes_undo_title"), lines, S(redo ? "changes_redo" : "changes_undo"), !redo))) return;
  const done = await act(button, () => api("POST", url, {message: c.message, redo, mark: plan.mark}));
  if (!done) return;
  if (done.failed.length) toast(`${S("changes_failed")} ${done.failed.slice(0, 5).join(", ")}`, true);
  else toast(S(redo ? "changes_redone" : "changes_undone"));
  if (epoch === chat.epoch) chatReload();
}
