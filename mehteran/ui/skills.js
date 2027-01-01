"use strict";

// The skills (skills.py): instructions for a kind of work that the user adds once for every model. Their part of the Setup
// page, the window that shows what a repository or a folder has before it is added, and the window that writes one.

const skillCount = (n) => S("skills_count", {count: n});

// "~/.claude/skills" -> "On this computer: Claude Code"; a folder of an unknown tool by its own name.
const SKILL_OWNERS = {".claude": "Claude Code", ".codex": "Codex", ".gemini": "Gemini", ".agents": "Agent Skills"};
function skillPlace(path) {
  const parts = path.split(/[\/\\]/), at = parts.findLastIndex((part) => Object.hasOwn(SKILL_OWNERS, part));
  if (at < 0) return S("skill_place");
  return `${S("skill_place")}: ${SKILL_OWNERS[parts[at]]}${parts.at(-1) === "skills" ? "" : ` (${parts.at(-1)})`}`;
}

async function loadSkills() {
  const box = $("#skills");
  if (!box.children.length) fill(box, h("p", {class: "muted"}, S("loading")));
  let data;
  try { data = await api("GET", "/api/skills"); }
  catch (err) { return fill(box, problemsBox(err), h("button", {type: "button", class: "btn", onclick: loadSkills}, S("retry"))); }
  const found = data.skills, card = (id, title, about, label, run) => h("article", {class: "rec-card", "data-skill-from": id}, h("h3", {}, title),
    h("p", {class: "small muted"}, about), h("button", {type: "button", class: "btn small", "aria-label": `${label}: ${title}`, onclick: run}, label));
  setupStatus("skills", found.length ? skillCount(found.length) : S("connections_none"), false, found.length);
  fill(box, h("p", {class: "muted"}, S("skills_intro")),
    found.length ? h("div", {class: "stack"}, found.map(skillCard)) : null,
    h("div", {class: "rec-grid"}, card("own", S("skill_new"), S("skill_new_about"), S("skill_write"), () => skillWrite(null)),
      card("github", "GitHub", S("skill_github_about"), S("skill_look"), () => skillFrom("github")),
      card("folder", S("skill_folder"), S("skill_folder_about"), S("skill_look"), () => skillFrom("folder")),
      card("find", S("addon_find"), S("addon_find_about"), S("addon_search"), () => addonFind("skill")),
      data.lists.map((l) => card(l.local ? "library" : l.source, S("skill_list", {name: l.title}), l.local ? S("library_about") : l.source.replace("https://", ""), S("skill_look"),
        () => skillFrom(l.local ? "folder" : "github", l.source))),
      data.places.map((p) => card(p.path, skillPlace(p.path), `${p.path.replace(/^(\/Users|\/home|[A-Za-z]:\\Users)[\/\\][^\/\\]+/, "~")} · ${skillCount(p.count)}`, S("skill_look"), () => skillFrom("folder", p.path)))));
}

const skillChips = (s) => [s.kind ? h("span", {class: "chip"}, S("skill_kind_" + s.kind)) : null, s.always ? h("span", {class: "chip"}, S("skill_always")) : null,
  s.own ? h("span", {class: "chip"}, S("skill_own")) : null,
  s.plugin ? h("span", {class: "chip"}, S("plugin_of", {name: s.plugin})) : null,
  s.scripts ? h("span", {class: "chip", title: S("skill_scripts_note")}, S("skill_scripts")) : null];

// A text that is read when it is opened. read(): gives it; label: for the summary and the screen reader.
function skillFold(s, label, attrs, read) {
  const pre = h("pre", {class: "skill-text", dir: "auto", tabindex: "0", "aria-label": `${label}: ${s.name}`}, S("loading"));
  let done = false;
  return [h("summary", attrs, label), pre, async (e) => {
    if (!e.currentTarget.open || done) return;
    try { pre.textContent = await read(); done = true; }
    catch (err) { pre.textContent = err.message; }
  }];
}

function skillFile(s, file, read) {
  const [name, inner, open] = skillFold(s, file, {class: "small mono", dir: "ltr"}, read);
  return h("details", {"data-file": file, ontoggle: open}, name, inner);
}

// The instructions and the other files: a model may read them all, so the user can too. read(file): of a skill that is not added yet.
function skillText(s, text, read = async (file) => (await api("POST", "/api/skill-file", {skill: s.name, file})).text) {
  const [summary, pre, ontoggle] = skillFold(s, S("skill_show"), {class: "small"}, async () => text === undefined ? (await api("GET", `/api/skills/${s.name}`)).text : text);
  const others = s.files.filter((f) => f !== "SKILL.md").map((file) => s.problem ? h("p", {class: "small mono", dir: "ltr"}, file)  // it cannot be added
    : skillFile(s, file, () => read(file)));
  return h("details", {ontoggle}, summary, pre, others.length ? h("p", {class: "small muted"}, S("skill_files")) : null, others);
}

function skillCard(s) {
  const on = h("input", {type: "checkbox", checked: s.enabled, onchange: async () => {
    if (!(await act(on, () => api("PUT", `/api/skills/${s.name}`, {enabled: on.checked})))) on.checked = !on.checked;
  }});
  const always = h("input", {type: "checkbox", id: `skill-${s.name}-always`, checked: s.always, "aria-describedby": `skill-${s.name}-note`, onchange: async () => {
    if (!(await act(always, () => api("PUT", `/api/skills/${s.name}`, {always: always.checked})))) always.checked = !always.checked;
  }});
  const remove = async () => {
    if (!(await askConfirm(S("skill_remove_title", {name: s.name}), [S("skill_remove_text")], S("remove"), true))) return;
    if (await act(null, () => api("DELETE", `/api/skills/${s.name}`, {}))) loadSkills();
  };
  const edit = async (e) => {
    const full = await act(e.currentTarget, () => api("GET", `/api/skills/${s.name}`));
    if (full) skillWrite(full);
  };
  return h("article", {class: "card box connection", "data-skill": s.name}, h("h3", {class: "mono", dir: "ltr"}, s.name),
    h("p", {class: "small", dir: "auto"}, s.description), h("div", {class: "row"}, skillChips({...s, always: false})),
    s.own ? null : h("p", {class: "mono small muted", dir: "ltr"}, s.source),
    h("label", {class: "check"}, on, h("span", {}, S("connection_on"))),
    h("div", {}, h("label", {class: "check"}, always, h("span", {}, S("skill_always"))), h("p", {class: "small muted", id: `skill-${s.name}-note`}, S("skill_always_note"))), skillText(s),
    h("div", {class: "row"}, s.own ? h("button", {type: "button", class: "btn small", "aria-label": `${S("edit")}: ${s.name}`, onclick: edit}, S("edit")) : null,
      h("button", {type: "button", class: "btn small danger", "aria-label": `${S("remove")}: ${s.name}`, onclick: remove}, S("remove"))));
}

// s: a skill that the user wrote; null: a new one. draft: {name, description, text} that a model wrote for the user. done(): it is saved.
function skillWrite(s, draft, done) {
  const name = h("input", {type: "text", id: "skill-name", maxlength: 64, required: true, dir: "ltr", autocomplete: "off", spellcheck: "false", placeholder: "weekly-report"});
  const about = h("input", {type: "text", id: "skill-description", maxlength: 1024, required: true, dir: "auto", autocomplete: "off", value: (draft || s || {}).description || ""});
  const text = h("textarea", {id: "skill-text", rows: 12, required: true, maxlength: 95000, dir: "auto"});
  text.value = (draft || s || {}).text || "";
  if (draft) name.value = draft.name;
  projectDialog(s ? s.name : S("skill_new"), S("save"), [draft ? h("p", {class: "small"}, S("skill_draft_note")) : null, s ? null : projectField("skill-name", S("skill_name"), name, S("skill_name_note")),
    projectField("skill-description", S("skill_description"), about, S("skill_description_note")),
    projectField("skill-text", S("skill_text"), text)], async () => {
    const body = {description: about.value, text: text.value};
    await (s ? api("PUT", `/api/skills/${s.name}`, body) : api("POST", "/api/skills", {name: name.value, ...body}));
    if (done) done();
    if (state.tab === "setup") loadSkills();
  });
  (s ? text : name).focus();
}

// kind: "github" or "folder"; path: a folder that is known already, shown at once.
function skillFrom(kind, path) {
  const status = h("p", {class: "small muted", role: "status"});
  const address = h("input", {type: "text", id: "skill-source", required: true, maxlength: 2000, dir: "ltr", autocomplete: "off", spellcheck: "false", placeholder: "https://github.com/anthropics/skills"});
  const folder = folderField("skill-source", {value: path || ""});
  const field = kind === "github" ? address : folder;
  const look = async () => {
    if (!field.value.trim()) return;
    status.textContent = S("skill_looking");
    try { skillPick(await api("POST", "/api/skill-find", {source: field.value.trim()})); }
    finally { status.textContent = ""; }
  };
  if (path) { address.value = path; return void act(null, look); }
  projectDialog(kind === "github" ? "GitHub" : S("skill_folder"), S("skill_look"),
    [projectField("skill-source", S(kind === "github" ? "skill_address" : "chat_folder"), field), status], async () => { await look(); return false; });
  field.focus();
}

// What was found, before anything is kept: the user reads and chooses.
function skillPick(found, done) {
  const one = found.skills.length === 1;
  const rows = found.skills.map((s) => {
    const box = h("input", {type: "checkbox", value: s.name, checked: one && !s.problem, disabled: Boolean(s.problem)});
    return {box, el: h("article", {class: "card box connection", "data-found": s.name}, h("label", {class: "check"}, box, h("b", {class: "mono", dir: "ltr"}, s.name)),
      h("p", {class: "small", dir: "auto"}, s.description), h("div", {class: "row"}, skillChips(s), s.exists ? h("span", {class: "chip"}, S("skill_replaces")) : null),
      s.problem ? h("p", {class: "small warn-text"}, s.problem) : null, skillText(s, s.text, async (file) => (await api("POST", "/api/skill-file", {token: found.token, skill: s.name, file})).text))};
  });
  projectDialog(skillCount(found.skills.length), S("skill_add"), [h("p", {class: "mono small muted", dir: "ltr"}, found.source), h("p", {class: "small"}, S("skill_warn")),
    h("div", {class: "stack skill-found"}, rows.map((r) => r.el))], async () => {
    const names = rows.filter((r) => r.box.checked).map((r) => r.box.value);
    if (!names.length) throw new Error(S("skill_choose_one"));
    await api("POST", "/api/skill-add", {token: found.token, names});
    toast(S("skill_added", {names: names.join(", ")}));
    if (done) done();
    if (state.tab === "setup") loadSkills();
  });
}
