// The guided first run, and the one-time tips.
// - The tour goes through the real app with the sample document: the user presses the real buttons, and a card beside each
//   says what it is. It never starts by itself: the library offers it before the first run ("Not now" ends the offer for
//   good), and the side panel's foot opens it at any time. Everything on the page stays usable while it is open.
// - A tip is one note in the page's flow, shown the first time a screen opens until the user closes it.
"use strict";

const tour = {at: -1, run: "", el: null, ring: null, timer: null, text: "", opened: false};
const tourSeen = () => { try { return JSON.parse(recall("mehteran.tips") || "[]"); } catch { return []; } };
const tourForget = (...ids) => remember("mehteran.tips", JSON.stringify([...new Set([...tourSeen(), ...ids])]));

// here(): is the user where this step is? go(): brings them there. target: what the ring shows, the first of them that is
// on the page. press: the user presses it, so the card has no "Next". done(): the step is finished.
const onForm = () => /^workflows\/builtin\/[^/]+\/run$/.test(state.hash);
const onRun = () => Boolean(tour.run) && state.hash === "runs/" + tour.run;
const TOUR = [
  {id: "file", go: () => trySample(null), here: onForm, target: ".run-form .run-field"},
  {id: "start", go: () => trySample(null), here: onForm, target: ".run-form button[type=submit]", press: true,
    done: () => { const [, id] = /^runs\/([^/]+)$/.exec(state.hash) || []; if (id) tour.run = id; return Boolean(id); }},
  {id: "work", go: () => go("runs/" + tour.run), here: onRun, target: "#run .run-graph, #run", press: true,
    done: () => onRun() && state.runStatus === "succeeded", text: () => (["failed", "cancelled", "interrupted"].includes(state.runStatus) ? "tour_failed" : "tour_work")},
  {id: "result", go: () => go("runs/" + tour.run), here: onRun, target: "#run .results-box"},
  {id: "chat", go: () => {}, here: () => true, target: ".tab[data-tab=chat]", press: true, done: () => state.tab === "chat"},
  {id: "ask", go: () => go("chat"), here: () => state.tab === "chat", target: ".chat-starters .guide-start, .chat-box"}];

function tourStart() {
  tourForget("offer");
  $("#tour-offer")?.remove();
  tourEnd();
  if (typeof sideOver === "function" && sideOver()) sideDrawer(false);
  if (state.ready === false) {  // no AI tool yet: that comes first
    go("setup");
    return toast(S("tour_setup"));
  }
  tour.run = "";
  tour.el = h("section", {class: "tour-card card", role: "dialog", "aria-labelledby": "tour-text", tabindex: "-1"});
  tour.ring = h("div", {class: "tour-ring", "aria-hidden": "true", hidden: true});
  document.body.append(tour.ring, tour.el);
  tourStep(0);
  tour.timer = setInterval(tourTick, 250);
  document.addEventListener("keydown", tourKeys);
  addEventListener("resize", tourPlace);
  addEventListener("scroll", tourPlace, {capture: true, passive: true});
}

// Escape ends the tour, unless something else on the page used it.
function tourKeys(e) {
  if (e.key === "Escape" && !e.defaultPrevented && !document.querySelector("dialog[open]")) { e.preventDefault(); tourEnd(true); }
}

function tourEnd(focus) {
  clearInterval(tour.timer);
  document.removeEventListener("keydown", tourKeys);
  removeEventListener("resize", tourPlace);
  removeEventListener("scroll", tourPlace, {capture: true});
  tour.el?.remove();
  tour.ring?.remove();
  Object.assign(tour, {at: -1, el: null, ring: null, text: ""});
  if (focus) $("#tour-open")?.focus();
}

function tourStep(n) {
  if (n >= TOUR.length) return tourEnd(true);
  Object.assign(tour, {at: n, text: "", opened: false});
  const step = TOUR[n];
  if (!step.here()) step.go();
  tourTick();
}

const tourTarget = () => TOUR[tour.at].target.split(", ").flatMap((one) => [...document.querySelectorAll(one)]).find((el) => el.getClientRects().length && getComputedStyle(el).visibility !== "hidden") || null;

function tourTick() {
  if (tour.at < 0) return;
  const step = TOUR[tour.at], here = step.here();
  if (step.done && step.done()) return tourStep(tour.at + 1);
  const text = here ? step.text ? step.text() : "tour_" + step.id : tour.opened ? "tour_away" : "loading";
  if (text !== tour.text) { tour.text = text; tourDraw(step, text); }
  if (here && !tour.opened) {
    const target = tourTarget();
    if (!target) return tourPlace();
    tour.opened = true;
    target.scrollIntoView({block: "center", behavior: "auto"});
    // The keyboard goes on where the step is, unless the user is at work elsewhere on the page.
    const at = document.activeElement;
    if (!at || at === document.body || tour.el.contains(at) || !at.isConnected) (step.press && target.matches("button") ? target : tour.el).focus({preventScroll: true});
  }
  tourPlace();
}

function tourDraw(step, text) {
  const last = tour.at === TOUR.length - 1;
  const inside = tour.el.contains(document.activeElement);
  fill(tour.el, h("div", {class: "tour-head"}, h("span", {class: "small muted"}, S("tour_step", {n: tour.at + 1, count: TOUR.length})),
    h("button", {type: "button", class: "icon-btn", "aria-label": S("tour_end"), title: S("tour_end"), onclick: () => tourEnd(true)}, icon("close"))),
  h("p", {id: "tour-text", role: "status"}, S(text, {name: S("chat_start_guide")})),
  text === "tour_away" ? h("button", {type: "button", class: "btn primary", onclick: () => { tour.opened = false; step.go(); }}, S("tour_back"))
    : text !== "loading" && !step.press ? h("button", {type: "button", class: "btn primary", onclick: () => tourStep(tour.at + 1)}, S(last ? "tour_done" : "tour_next")) : null);
  if (inside) tour.el.focus({preventScroll: true});
}

// The ring around the target; the card under it, else over it, else beside it, else at the end of the window away from it.
function tourPlace() {
  if (tour.at < 0) return;
  const target = TOUR[tour.at].here() ? tourTarget() : null, card = tour.el, gap = 12;
  const W = document.documentElement.clientWidth, H = innerHeight, w = card.offsetWidth, tall = card.offsetHeight;
  tour.ring.hidden = !target;
  let x = W - w - 16, y = H - tall - 16;
  if (target) {
    const r = target.getBoundingClientRect(), top = Math.max(r.top - 4, 4), bottom = Math.min(r.bottom + 4, H - 4);
    Object.assign(tour.ring.style, {left: `${r.left - 4}px`, top: `${top}px`, width: `${r.width + 8}px`, height: `${Math.max(0, bottom - top)}px`});
    const start = document.documentElement.dir === "rtl" ? r.right - w : r.left;
    const middle = Math.min(Math.max(8, start), W - w - 8);
    if (bottom + gap + tall <= H - 8) [x, y] = [middle, bottom + gap];
    else if (top - gap - tall >= 8) [x, y] = [middle, top - gap - tall];
    else if (r.right + gap + w <= W - 8) [x, y] = [r.right + gap, Math.max(8, Math.min(top, H - tall - 8))];
    else if (r.left - gap - w >= 8) [x, y] = [r.left - gap - w, Math.max(8, Math.min(top, H - tall - 8))];
  }
  Object.assign(card.style, {left: `${Math.max(8, x)}px`, top: `${Math.max(8, y)}px`});
}

// --- the offer in the library, and the tips: called after a screen was shown (app.js: route) --------------------------
const TIPS = {  // screen: [where the note stands, before which element]
  chat: () => [$(".chat-main"), $("#chat-thread")],
  run: () => [$(".run-detail"), $("#run")],
  editor: () => [$("#workflow-editor"), $("#workflow-body")],
  setup: () => [$("#setup-layout"), $("#setup-home")]};

function tourScreen() {
  const seen = tourSeen(), parts = state.hash.split("/");
  document.querySelectorAll(".tip").forEach((el) => el.remove());
  if (tour.at >= 0) return;
  if (state.hash === "workflows" && state.ready && !(state.recentRuns || []).length && !seen.includes("offer")) {
    const close = () => { tourForget("offer"); offer.remove(); $("#describe-box textarea")?.focus(); };
    const offer = h("section", {class: "tip tour-offer", id: "tour-offer", "aria-label": S("tour_open")},
      h("div", {class: "grow"}, h("b", {}, S("tour_offer")), h("p", {class: "small muted"}, S("tour_offer_text"))),
      h("div", {class: "row"}, h("button", {type: "button", class: "btn primary", onclick: tourStart}, S("tour_begin")),
        h("button", {type: "button", class: "btn", onclick: close}, S("tour_later"))));
    $("#describe-box").after(offer);
    return;
  }
  const screen = isEditorHash(state.hash) ? "editor" : parts[0] === "runs" && parts[1] ? "run" : parts[0] === "chat" ? "chat" : state.hash === "setup" && state.ready ? "setup" : "";
  if (!screen || seen.includes(screen) || seen.includes("none")) return;
  const [box, before] = TIPS[screen]();
  const close = (...ids) => { tourForget(...ids); tip.remove(); };
  const tip = h("aside", {class: "tip", "aria-label": S("tip")}, icon("info"), h("p", {class: "grow"}, S("tip_" + screen)),
    h("div", {class: "row"}, h("button", {type: "button", class: "btn small", onclick: () => close(screen)}, S("tip_ok")),
      h("button", {type: "button", class: "linkish small", onclick: () => close("none")}, S("tip_none"))));
  box.insertBefore(tip, before);
}
