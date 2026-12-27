// Mehteran: the tools that a run needs and that are not installed yet (mehteran/needs.py). "Start" and "Resume" ask
// here first: the window names each tool with its size and source, installs them one after the other, and the run goes on.
// The other scripts call ensureNeeds(); this file uses app.js's and setup.js's helpers only when called.
"use strict";

const needTitle = (id) => (id === "pdf" ? S("setup_use_pdf") : TOOL_TEXT[id].use ? S(TOOL_TEXT[id].use) : S(id + "_title"));
const needUrl = (id, what) => `/api/${id === "pdf" ? "tools" : "local-tools"}/${id}/${what}`;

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
      if (!running(items.find((t) => t.id === id))) await api("POST", needUrl(id, "install"));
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
