// Mehteran: the tools that a run needs and that are not installed yet (mehteran/needs.py). "Start" and "Resume" ask
// here first: the window names each tool with its size and source, installs them one after the other, and the run goes on.
// The other scripts call ensureNeeds(); this file uses app.js's and setup.js's helpers only when called.
"use strict";

const needTitle = (id) => (id === "pdf" ? S("setup_use_pdf") : TOOL_TEXT[id].use ? S(TOOL_TEXT[id].use) : S(id + "_title"));
const needUrl = (id, what) => `/api/${id === "pdf" ? "tools" : "local-tools"}/${id}/${what}`;

// The connections and skills that the AI steps name (mehteran/step_tools.py). What is not there yet is offered here, then the user allows the
// workflow to read from its connections, once. True: the run may start.
async function ensureStepTools(ask) {
  const load = () => api("POST", "/api/needs", ask);
  let now = await load();
  const open = () => now.connections.length || now.skills.length || now.cards.length;
  if (!open() && !now.allow.length) return true;
  const dialog = $("#confirm-dialog");
  return new Promise((resolve) => {
    let over = false;
    const end = (answer) => { if (!over) { over = true; removeEventListener("focus", again); resolve(answer); if (dialog.open) dialog.close(); } };
    const intro = h("p", {class: "small"}), list = h("ul", {class: "need-list"}), status = h("p", {class: "small", role: "status"});
    const title = h("h3", {id: "confirm-title"}), ok = h("button", {type: "submit", class: "btn primary confirm-ok"});
    const steps = (names) => h("p", {class: "small muted"}, S("needs_for", {steps: names.map((s) => L(s) || s).join(", ")}));
    const again = async () => {
      try { now = await load(); } catch (err) { status.textContent = err.message; return; }
      if (over) return;
      if (!open() && !now.allow.length) return end(true);
      draw();
    };
    const add = async (e, id) => {
      const button = e.currentTarget;
      status.textContent = "";
      button.disabled = true;
      button.textContent = S("connection_connecting");
      try { await api("POST", "/api/connections", {catalogue: id}); await again(); }
      catch (err) { status.textContent = err.message; draw(); }
    };
    const link = (href, label) => h("a", {class: "btn small", href, target: "_blank", rel: "noopener"}, label);
    const draw = () => {
      const asks = !open();
      title.textContent = S(asks ? "step_allow_title" : "step_needs_title");
      intro.textContent = S(asks ? "step_allow_intro" : "step_needs_intro");
      fill(list, asks ? now.allow.map((name) => h("li", {class: "need-row"}, h("b", {}, name))) : [
        ...now.connections.map((c) => h("li", {class: "need-row", "data-id": c.id},
          h("div", {class: "row"}, h("b", {class: "grow"}, c.name), c.add ? h("button", {type: "button", class: "btn small", "aria-label": `${S("connection_add")}: ${c.name}`, onclick: (e) => add(e, c.id)}, S("connection_add"))
            : c.state === "missing" ? link("#setup/add", S("step_needs_open")) : link("#setup/connections", S("step_needs_setup"))),
          h("p", {class: "small"}, S("step_connection_" + c.state)), steps(c.steps))),
        ...now.skills.map((s) => h("li", {class: "need-row", "data-id": s.id},
          h("div", {class: "row"}, h("b", {class: "grow"}, s.id), link("#setup/add", S("step_needs_open"))), h("p", {class: "small"}, S("step_skill_state")), steps(s.steps))),
        // a model of the user's own that the step names and that is not here, is off or cannot be read (cards.py)
        ...now.cards.map((c) => h("li", {class: "need-row"},
          h("div", {class: "row"}, h("b", {class: "grow", dir: "auto"}, L(c.step) || c.step), link("#setup/keys", S("go_setup"))), h("p", {class: "small", dir: "auto"}, c.problem)))]);
      ok.textContent = S(asks ? "step_allow" : "step_needs_again");
    };
    const go = async (e) => {
      e.preventDefault();
      status.textContent = "";
      ok.disabled = true;
      try {
        if (open()) await again();
        else { await api("POST", "/api/needs/allow", {...ask, allow: now.allow}); end(true); }
      } catch (err) { status.textContent = err.message; if (err.status === 409) await again(); }
      ok.disabled = false;
    };
    fill(dialog, h("form", {onsubmit: go}, h("div", {class: "dialog-head"}, title), h("div", {class: "layout-body stack"}, intro, list, status),
      h("div", {class: "dialog-foot row"}, h("button", {type: "button", class: "btn", onclick: () => dialog.close()}, S("cancel_action")), ok)));
    dialog.addEventListener("close", () => end(false), {once: true});
    addEventListener("focus", again);  // back from the other tab, where something was added
    draw();
    dialog.showModal();
    ok.focus();
  });
}

// ask: the body of POST /api/needs. True: the run may start (nothing is missing, all is installed, or the user goes on
// without it). resume: the words of a run that goes on after a failed step, which cannot do without the tool.
async function ensureNeeds(ask, resume) {
  const load = async () => (await api("POST", "/api/needs", ask)).tools;
  let items = await load();
  if (!items.length) return true;
  const dialog = $("#confirm-dialog");
  return new Promise((resolve) => {
    const states = new Map(), done = [];  // id -> "running" | "failed"; the titles of what this window installed
    let over = false, current = "";
    const list = h("ul", {class: "need-list"}), status = h("p", {class: "small", role: "status"});
    const end = (answer) => { if (!over) { over = true; resolve(answer); if (dialog.open) dialog.close(); } };
    const blockers = (t) => (t.id === "browser" ? [!t.node && "browser_no_node", !t.chrome && "browser_no_chrome"].filter(Boolean) : []);
    const ok = h("button", {type: "submit", class: "btn primary confirm-ok"});
    const draw = () => {
      fill(list, done.map((title) => h("li", {class: "need-row"}, h("div", {class: "row"}, h("b", {class: "grow"}, title), h("span", {class: "badge good"}, S("installed"))))),
        items.map((t) => {
          const state = states.get(t.id), text = TOOL_TEXT[t.id], steps = t.steps.map((s) => L(s) || s).join(", ");
          return h("li", {class: "need-row", "data-id": t.id},
            h("div", {class: "row"}, h("b", {class: "grow"}, needTitle(t.id)), state === "running" ? [h("span", {class: "spinner", "aria-hidden": "true"}), h("span", {class: "small"}, S("installing"))]
              : state === "failed" ? h("span", {class: "badge bad"}, S("needs_failed")) : t.download_size ? h("span", {class: "small muted"}, gb(t.download_size)) : null),
            steps ? h("p", {class: "small muted"}, S("needs_for", {steps})) : null,
            t.packages && t.packages.length ? h("p", {class: "small"}, S("needs_packages"), " ", h("span", {class: "mono", dir: "ltr"}, [...new Set(t.packages.flat())].join(", "))) : null,
            blockers(t).map((key) => h("p", {class: "small warn-text"}, S(key))),
            t.id === "image" && t.low_memory ? h("p", {class: "small warn-text"}, S("image_low_memory")) : null,
            state === "failed" && t.job ? h("pre", {class: "log"}, t.job.log.slice(-1500))
              : text ? h("details", {class: "small muted"}, h("summary", {}, S("needs_source")), h("p", {}, S(text.what, {version: t.pinned_version, ffmpeg: t.ffmpeg_version || ""})),
                h("p", {}, S(text.source)), t.disk_free ? h("p", {}, S("disk_free_line", {free: gb(t.disk_free)})) : null) : null);
        }));
      ok.textContent = S(resume ? "needs_resume" : "needs_start");
      ok.disabled = Boolean(current) || items.every((t) => blockers(t).length);
    };
    // One tool: the install job is started (or found running) and asked for until it ends.
    const install = async (id) => {
      current = id;
      states.set(id, "running");
      draw();
      const running = (t) => Boolean(t && t.job && t.job.running);
      const wanted = items.find((t) => t.id === id);
      if (!running(wanted)) await api("POST", needUrl(id, "install"), wanted && wanted.packages ? {packages: wanted.packages} : undefined);
      let mine;
      do {
        await new Promise((next) => setTimeout(next, 1000));
        if (over) return;
        items = await load();
        mine = items.find((t) => t.id === id);
      } while (running(mine));
      if (mine) { items = await load(); mine = items.find((t) => t.id === id); }  // it may have ended between the server's two looks
      if (mine) states.set(id, "failed"); else done.push(needTitle(id));
    };
    const start = async (e) => {
      e.preventDefault();
      if (current) return;
      status.textContent = "";
      states.clear();
      try {
        for (const id of items.filter((t) => !blockers(t).length).map((t) => t.id)) {
          if (!over && items.some((t) => t.id === id)) await install(id);  // one install may bring another tool too
        }
      } catch (err) { states.set(current, "failed"); status.textContent = err.message; }
      current = "";
      if (over) return;
      if (!items.length) return end(true);
      draw();
      ok.focus();
    };
    fill(dialog, h("form", {onsubmit: start}, h("div", {class: "dialog-head"}, h("h3", {id: "confirm-title"}, S("needs_title"))),
      h("div", {class: "layout-body stack"}, h("p", {class: "small"}, S("needs_intro")), list, status),
      h("div", {class: "dialog-foot row"}, h("button", {type: "button", class: "btn", onclick: () => dialog.close()}, S("cancel_action")),
        resume ? null : h("button", {type: "button", class: "btn", onclick: () => { stop(); end(true); }}, S("needs_skip")), ok)));
    const stop = () => { if (current && current !== "pdf") api("POST", needUrl(current, "cancel")).catch(() => {}); };
    dialog.addEventListener("close", () => { if (!over) { stop(); end(false); } }, {once: true});  // Cancel and Escape also stop the install
    draw();
    dialog.showModal();
    ok.focus();
  });
}
