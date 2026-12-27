// Mehteran: choosing a folder on this computer (mehteran/folders.py), wherever a page needs one.
// - folderField(id, {value, onpick, note}): a button that shows the chosen folder and opens the picker. It has .value (the
//   path), .focus() and .open().
// - pickFolder(start): the picker. A press opens a folder; the button at the bottom chooses the one that is open. A
//   path can also be pasted. It has its own dialog, because it opens over the project and run windows.
// The other scripts call these functions; this file uses app.js's and live.js's helpers only when called.
"use strict";

// The last part of a path: "/Users/me/book" -> "book"; a drive or the root is shown as it is.
const folderName = (path) => path.split(/[\\/]/).filter(Boolean).pop() || path;

function folderField(id, {value = "", onpick, note = ""} = {}) {
  let path = value;
  const text = h("span", {id: id + "-path", class: "folder-path"});
  const button = h("button", {type: "button", id, class: "btn folder-pick", "aria-describedby": `${id}-path ${note}`.trim(), onclick: () => el.open()},
    icon("folder"), text, h("span", {class: "small folder-change"}, S("folder_change")));
  const el = h("div", {class: "folder-field"}, button);
  const draw = () => {
    text.textContent = path || S("folder_pick");
    text.dir = path ? "ltr" : "auto";
    text.classList.toggle("mono", Boolean(path));
    button.lastChild.hidden = !path;
  };
  Object.defineProperty(el, "value", {get: () => path, set: (next) => { path = next || ""; draw(); }});
  el.focus = () => button.focus();
  el.open = async () => {
    const picked = await pickFolder(path);
    if (picked) { el.value = picked; if (onpick) onpick(picked); }
    button.focus();
  };
  draw();
  return el;
}

function pickFolder(start) {
  const dialog = $("#folder-dialog");
  let now = null, seq = 0;
  const path = h("input", {type: "text", id: "folder-path", class: "mono", spellcheck: "false", autocomplete: "off", dir: "ltr", "aria-label": S("folder_path")});
  const up = h("button", {type: "button", class: "btn folder-up", "aria-label": S("folder_up"), title: S("folder_up"), onclick: () => load(now.parent)}, icon("up"));
  const places = h("div", {class: "row folder-places", role: "group", "aria-label": S("folder_places")});
  const list = h("ul", {class: "folder-list"});
  const status = h("p", {class: "small warn-text", role: "alert"});
  const choose = h("button", {type: "submit", class: "btn primary folder-choose", disabled: true});
  const name = h("input", {type: "text", id: "folder-new-name", maxlength: 80, autocomplete: "off", dir: "auto", "aria-label": S("folder_new_name"), placeholder: S("folder_new_name")});
  const make = async () => {
    status.textContent = "";
    try {
      const made = await api("POST", "/api/folders/new", {path: now.path, name: name.value});
      name.value = "";
      fresh.hidden = true;
      await load(made.path);
    } catch (err) { status.textContent = err.message; name.focus(); }
  };
  const fresh = h("div", {class: "row folder-new", hidden: true}, name, h("button", {type: "button", class: "btn", onclick: make}, S("create")));
  const placeLabel = (p) => (p.id === "home" ? S("folder_home") : p.id === "desktop" ? S("folder_desktop") : p.id === "documents" ? S("folder_documents")
    : p.id === "downloads" ? S("folder_downloads") : p.id === "projects" ? S("projects_title") : p.path);
  // first: the folder that the picker opens with; that it does not exist yet is no news to the user
  async function load(where, first) {
    const mine = ++seq;
    let data;
    try { data = await api("POST", "/api/folders", {path: where}); }
    catch (err) { if (mine === seq) status.textContent = err.message; return false; }
    if (mine !== seq) return false;  // a later press was answered first
    now = data;
    path.value = data.path;
    path.scrollLeft = path.scrollWidth;  // the end of a long path says more than its start
    up.disabled = !data.parent;
    fill(places, data.places.map((p) => h("button", {type: "button", class: "btn small", "aria-pressed": String(p.path === data.path), onclick: () => load(p.path)}, placeLabel(p))));
    fill(list, data.folders.map((f) => h("li", {}, h("button", {type: "button", class: "folder-row", onclick: () => load(f.path)}, icon("folder"), h("span", {dir: "auto"}, f.name)))),
      !data.folders.length && !data.problem ? h("li", {class: "small muted folder-none"}, S("folder_empty")) : null,
      data.more ? h("li", {class: "small muted folder-none"}, S("folder_many", {count: data.folders.length})) : null);
    list.scrollTop = 0;
    status.textContent = data.problem || (data.missing && !first ? S("folder_not_found") : "");
    choose.textContent = S("folder_use", {name: folderName(data.path)});
    choose.disabled = Boolean(data.problem);
    if (dialog.open) ($(".folder-row", list) || (choose.disabled ? path : choose)).focus();
    return !data.missing;
  }
  path.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); load(path.value); } });
  name.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); make(); } });
  return new Promise((resolve) => {
    let picked = "";
    fill(dialog, h("form", {onsubmit: async (e) => {
      e.preventDefault();
      if (path.value.trim() !== now.path && !(await load(path.value))) return;  // a pasted path is opened first
      if (choose.disabled) return;
      picked = now.path;
      dialog.close();
    }}, h("div", {class: "dialog-head"}, h("h3", {id: "folder-title"}, S("folder_pick"))),
    h("div", {class: "layout-body stack"}, places, h("div", {class: "row folder-where"}, up, path), list, fresh, status),
    h("div", {class: "dialog-foot row"},
      h("button", {type: "button", class: "btn folder-make", onclick: () => { fresh.hidden = !fresh.hidden; if (!fresh.hidden) name.focus(); }}, S("folder_new")),
      h("button", {type: "button", class: "btn", onclick: () => dialog.close()}, S("cancel_action")), choose)));
    dialog.addEventListener("close", () => { seq++; resolve(picked); }, {once: true});  // also with Escape
    dialog.showModal();
    path.focus();
    load(start || "", true);
  });
}
