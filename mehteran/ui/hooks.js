"use strict";

// The hooks (hooks.py): commands that run by themselves at a moment of a chat, for every model. Their part of the Setup page, the window that
// writes one, the window that asks before one is switched on, the card of one that a model drafted, and what ran under a reply.

const HOOK_WHEN = ["start", "changed", "end"];
const hookWhen = (when) => S("hook_when_" + when);

async function loadHooks() {
  const box = $("#hooks");
  if (!box.children.length) fill(box, h("p", {class: "muted"}, S("loading")));
  let data;
  try { data = await api("GET", "/api/hooks"); }
  catch (err) { return fill(box, problemsBox(err), h("button", {type: "button", class: "btn", onclick: loadHooks}, S("retry"))); }
  const card = (id, title, about, run) => h("article", {class: "rec-card", "data-hook-from": id}, h("h3", {}, title), h("p", {class: "small muted"}, about),
    h("button", {type: "button", class: "btn small", "aria-label": `${S("skill_write")}: ${title}`, onclick: run}, S("skill_write")));
  setupStatus("hooks", data.hooks.length ? S("hooks_on", {on: data.hooks.filter((one) => one.enabled).length, count: data.hooks.length}) : S("connections_none"),
    false, data.hooks.length && `${data.hooks.filter((one) => one.enabled).length}/${data.hooks.length}`);
  // The ready hooks that come with Mehteran (addons.LIBRARY), without those that the user has: a click fills the window of a new hook.
  const ready = data.library.map((one) => ({one, id: "mehteran-hooks/" + one.name}))
    .filter(({one}) => !data.hooks.some((mine) => !mine.plugin && mine.command === one.command && mine.when === one.when));
  fill(box, h("p", {class: "muted"}, S("hooks_intro")),
    data.hooks.length ? h("div", {class: "stack"}, data.hooks.map(hookCard)) : null,
    h("div", {class: "rec-grid"}, card("own", S("hook_new"), S("hook_new_about"), () => hookWrite(null)),
      h("article", {class: "rec-card", "data-hook-from": "find"}, h("h3", {}, S("addon_find")), h("p", {class: "small muted"}, S("addon_find_about")),
        h("button", {type: "button", class: "btn small", onclick: () => addonFind("hook")}, S("addon_search")))),
    ready.length ? [h("h3", {}, S("library_hooks")), h("p", {class: "small muted"}, S("library_about")),
      h("div", {class: "rec-grid"}, ready.map(({one, id}) => card(one.name, addonTitle(id, one.title), addonAbout(id, one.description),
        () => hookWrite(null, {...one, name: addonTitle(id, one.title)}))))] : null);
}

const hookCommand = (command) => h("pre", {class: "skill-text hook-command", dir: "ltr", tabindex: "0", "aria-label": S("hook_command")}, command);
const hookFacts = (one) => h("div", {class: "row"}, h("span", {class: "chip"}, hookWhen(one.when)), one.files ? h("span", {class: "chip mono", dir: "ltr"}, one.files) : null,
  one.project ? h("span", {class: "chip", dir: "auto"}, one.project_name || "?") : null, one.plugin ? h("span", {class: "chip"}, S("plugin_of", {name: one.plugin})) : null);

const hookAgain = (one) => (one.feedback && !one.plugin ? [h("p", {class: "small"}, S("hook_feedback")), h("p", {class: "small muted"}, S("hook_feedback_note", {count: 3}))] : null);

function hookCard(one) {
  const on = h("input", {type: "checkbox", checked: one.enabled, onchange: async () => {
    if (on.checked) { on.checked = false; return hookAllow(one, loadHooks); }
    if (await act(on, () => api("PUT", `/api/hooks/${one.id}`, {allow: ""}))) loadHooks(); else on.checked = true;
  }});
  const remove = async () => {
    if (!(await askConfirm(S("connection_remove_title", {name: one.name}), [S("hook_remove_text")], S("remove"), true))) return;
    if (await act(null, () => api("DELETE", `/api/hooks/${one.id}`, {}))) loadHooks();
  };
  return h("article", {class: "card box connection", "data-hook": one.id}, h("h3", {dir: "auto"}, one.name), hookFacts(one), hookCommand(one.command), hookAgain(one),
    one.project && !one.project_name ? h("p", {class: "small warn-text"}, S("hook_project_gone")) : null,
    one.changed ? h("p", {class: "small warn-text"}, S("hook_was_changed")) : null,
    h("label", {class: "check"}, on, h("span", {}, S("hook_runs"))),
    one.plugin ? null : h("div", {class: "row"}, h("button", {type: "button", class: "btn small", "aria-label": `${S("edit")}: ${one.name}`, onclick: () => hookWrite(one)}, S("edit")),
      h("button", {type: "button", class: "btn small danger", "aria-label": `${S("remove")}: ${one.name}`, onclick: remove}, S("remove"))));
}

// The question before a hook runs by itself: the whole command, when and where it runs, and what it can do. The server takes the
// yes only for the hook as it is shown here (its mark).
function hookAllow(one, done) {
  projectDialog(S("hook_allow_title"), S("hook_allow"), [h("p", {}, h("b", {dir: "auto"}, one.name)), hookFacts(one), hookCommand(one.command), hookAgain(one),
    one.plugin && one.program.length ? pluginFiles({title: one.name, files: one.program}, {plugin: one.plugin}) : null,
    h("p", {class: "warn-text"}, S("hook_allow_text")), h("p", {class: "small"}, S(one.plugin ? "hook_allow_plugin" : "hook_allow_project"))], async () => {
    await api("PUT", `/api/hooks/${one.id}`, {allow: one.mark});
    toast(S("hook_allowed", {name: one.name}));
    if (done) done();
    if (state.tab === "setup") loadHooks();
  });
}

// one: an own hook; null: a new one. draft: its first fields, from an example or from a model (by: "model"). done(): it is saved.
async function hookWrite(one, draft, done) {
  const data = await act(null, () => api("GET", "/api/hooks"));
  if (!data) return;
  const now = one || draft || {};
  const text = (id, value, more) => h("input", {type: "text", id, value: value || "", autocomplete: "off", ...more});
  const name = text("hook-name", now.name, {maxlength: 80, required: true, dir: "auto"});
  const command = h("textarea", {id: "hook-command", rows: 3, maxlength: 2000, required: true, dir: "ltr", spellcheck: "false", class: "mono"});
  command.value = now.command || "";
  command.addEventListener("keydown", (e) => { if (e.key === "Enter") e.preventDefault(); });  // one line
  command.addEventListener("input", () => { if (/[\r\n]/.test(command.value)) command.value = command.value.replace(/\s*[\r\n]+\s*/g, " "); });
  const files = text("hook-files", now.files, {maxlength: 300, dir: "ltr", spellcheck: "false", placeholder: "*.py *.pyi"});
  const when = h("select", {id: "hook-when", onchange: () => draw()}, HOOK_WHEN.map((id) => h("option", {value: id, selected: (now.when || "changed") === id}, hookWhen(id))));
  const here = one ? one.project : (typeof projectNow === "function" && state.tab === "chat" && projectNow() || {}).id || "";
  const project = h("select", {id: "hook-project"}, h("option", {value: ""}, S("hook_everywhere")),
    data.projects.map((p) => h("option", {value: p.id, selected: p.id === here}, p.name)),
    here && !data.projects.some((p) => p.id === here) ? h("option", {value: here, selected: true}, "?") : null);
  const feedback = h("input", {type: "checkbox", id: "hook-feedback", checked: now.feedback === true, "aria-describedby": "hook-feedback-note"});
  const note = h("p", {class: "small muted", id: "hook-when-note"}), only = projectField("hook-files", S("hook_files"), files, S("hook_files_note"));
  const again = h("div", {}, h("label", {class: "check"}, feedback, h("span", {}, S("hook_feedback"))), h("p", {class: "small muted", id: "hook-feedback-note"}, S("hook_feedback_note", {count: 3})));
  const draw = () => {
    note.textContent = S("hook_note_" + when.value, {sign: "{files}"});
    only.hidden = when.value !== "changed";
    again.hidden = when.value === "start";
  };
  draw();
  projectDialog(one ? one.name : S("hook_new"), S("save"), [draft && draft.by === "model" ? h("p", {class: "small"}, S("skill_draft_note")) : null,
    projectField("hook-name", S("hook_name"), name), h("div", {class: "stack project-field"}, h("label", {class: "fld-label", for: "hook-when"}, S("hook_when")), when, note),
    projectField("hook-command", S("hook_command"), command), only, projectField("hook-project", S("hook_where"), project), again], async () => {
    const saved = await (one ? api("PUT", `/api/hooks/${one.id}`, body()) : api("POST", "/api/hooks", body()));
    if (done) done();
    if (state.tab === "setup") loadHooks();
    if (saved.enabled) return true;
    hookAllow(saved, done);  // it is saved and off; this asks for the yes
    return false;
  });
  const body = () => ({name: name.value, when: when.value, command: command.value, files: files.value, feedback: feedback.checked, project: project.value});
  (now.command ? command : name).focus();
}

// The draft of a hook that a model wrote: the user reads it, saves it and allows it.
function chatHookOffer(draft) {
  const row = h("div", {class: "row"});
  const find = async () => (await api("GET", "/api/hooks")).hooks.find((one) => !one.plugin && one.name === draft.name && one.command === draft.command);
  const look = async () => {
    const saved = await find().catch(() => null);
    fill(row, saved && saved.enabled ? h("span", {class: "small", role: "status"}, "✓ " + S("hook_runs"))
      : h("button", {type: "button", class: "btn small primary", onclick: () => (saved ? hookAllow(saved, look) : hookWrite(null, {...draft, by: "model"}, look))}, S(saved ? "hook_allow" : "skill_draft_open")));
  };
  look();
  return chatOfferCard("hook", S("hook_draft"), h("p", {class: "chat-offer-title", dir: "auto"}, draft.name), h("div", {class: "row"}, h("span", {class: "chip"}, hookWhen(draft.when))),
    h("p", {class: "small mono plugin-where", dir: "ltr"}, draft.command), row);
}

// What ran during a reply, folded; a failed one is named in the line.
const HOOK_MARKS = {ok: "✓", failed: "✕", timeout: "✕", stopped: "■", running: "…"};
const hookState = (one) => S({ok: "chat_team_task_ok", failed: "chat_team_task_failed", stopped: "chat_team_task_stopped", running: "chat_team_task_running", timeout: "hook_timeout"}[one.status] || "chat_team_task_ok");
function chatHooks(list) {
  const bad = list.filter((one) => one.status === "failed" || one.status === "timeout").length;
  return h("details", {class: "chat-team-box chat-team-sum chat-hooks"},
    h("summary", {}, icon("hook"), h("span", {}, S("chat_hooks", {count: list.length})), bad ? h("span", {class: "chat-team-bad"}, S("chat_team_count_failed", {count: bad})) : null),
    h("ol", {class: "chat-tasks"}, list.map((one) => h("li", {class: "chat-task s-" + (one.status === "timeout" ? "failed" : one.status)},
      h("span", {class: "chat-task-mark", "aria-hidden": "true"}, HOOK_MARKS[one.status] || ""),
      h("div", {class: "chat-task-main"}, h("div", {class: "chat-task-head"}, h("span", {class: "chat-task-title", dir: "auto"}, one.name),
        h("span", {class: "small chat-task-state"}, [hookWhen(one.when), hookState(one), one.seconds >= 1 ? duration(1, 1 + one.seconds) : null].filter(Boolean).join(" · "))),
      one.output ? h("pre", {class: "skill-text", dir: "auto", tabindex: "0", "aria-label": `${S("hook_output")}: ${one.name}`}, one.output) : null)))));
}
