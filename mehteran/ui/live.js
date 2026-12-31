// Mehteran web interface: what runs now and what the AI tools have used. Loaded before app.js and called by it; it
// uses app.js's helpers (S, h, fill, api, act, toast, fmtTime, duration, go, state, INFO) when its functions run.
//   - usage of each tool (GET /api/usage, POST /api/usage/probe/<provider>): the remaining usage in the side panel's foot,
//     Setup cards and the tool table, hints next to model pickers
//   - switching the model of a step (POST /api/runs/<run>/nodes/<node>/switch)
//   - a step's live log (GET /api/runs/<run>/log?node=&offset=), elapsed timers
//   - the header's activity indicator (GET /api/activity): workflow runs and chat replies
//   - favorites and the run form's last values
//   - stopping a workflow run, and the cards' icons
//   - the side panel (at the end of this file)
"use strict";

// --- icons: one line drawing (24x24, stroked) per name, in the hand of the mark (icon.svg): the mehter band's world
// where its picture still says what the thing is (a scroll, a reed pen, a sword with scales, an hourglass, an
// arrow, a seal), the plain picture where a themed one would be a riddle (chart, code, globe, magnifier, clip).
const ICONS = {
  plug: ["M9 3v5", "M15 3v5", "M6.5 8h11v3.5a5.5 5.5 0 0 1-11 0Z", "M12 17v4"],
  business: ["M4 8h16v11H4Z", "M9 8V5.5h6V8", "M4 13h16"],
  data: ["M4 20h16", "M6.5 20v-7", "M11 20V6", "M15.5 20v-10", "M20 20V9"],
  documents: ["M5 3.5h14a1 1 0 0 1 0 2H5a1 1 0 0 1 0-2Z", "M5 18.5h14a1 1 0 0 1 0 2H5a1 1 0 0 1 0-2Z", "M6.5 5.5v13", "M17.5 5.5v13",
    "M9.5 9h5", "M9.5 12h5", "M9.5 15h3"],  // a ferman: a scroll on two rods
  education: ["M3.5 5.5c3-1 5.8-.6 8.5 1.2 2.7-1.8 5.5-2.2 8.5-1.2v7c-3-1-5.8-.6-8.5 1.2-2.7-1.8-5.5-2.2-8.5-1.2Z", "M12 6.7v7.5",
    "M9 16.5l6 4", "M15 16.5l-6 4"],  // an open book on a rahle, the folding reading stand
  developers: ["M8.5 8 4 12l4.5 4", "M15.5 8 20 12l-4.5 4", "M13.5 5.5l-3 13"],
  terminal: ["M3.5 5h17v14h-17Z", "M7 9.5l3 2.5-3 2.5", "M12.5 15h4.5"],  // a command that a chat runs (command_guard.py)
  exams: ["M6 3.5h12v17H6Z", "M9 8.5l1.5 1.5L13.5 7", "M9 14.5l1.5 1.5 3-3", "M15 9h1.5", "M15 15h1.5"],
  everyday: ["M5 10h11v2.5a5.5 5.5 0 0 1-11 0Z", "M16 11.2h1.3a2.1 2.1 0 0 1 0 4.2h-2", "M3.5 20.5h14", "M8.5 3.5c-.9 1.1.9 1.9 0 3.2",
    "M12.5 3.5c-.9 1.1.9 1.9 0 3.2"],  // a cup of coffee
  legal: ["M12 2.8v2.7", "M10.4 5.5h3.2", "M4 8.2c2.5-.9 5.2-1.4 8-1.4s5.5.5 8 1.4", "M10.8 8.2v8.8L12 21l1.2-4V8.2",
    "M4.5 8.6 2.5 14c1.4 1.3 3.3 1.3 4.7 0Z", "M19.5 8.6 17 14c1.4 1.3 3.3 1.3 4.7 0Z"],  // the scales hang from a sword's guard
  research: ["M11 5a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z", "M20 20l-4.7-4.7"],
  writing: ["M19.5 3.5 7.6 15.4", "M20.5 6 9.1 17.4", "M19.5 3.5l1 2.5", "M7.6 15.4 5.5 19.5l3.6-2.1", "M6.5 17.6l.9.9",
    "M3.5 21c2.4-.4 4.8-.2 7 .5s4.8.8 7 .2"],  // a reed pen and a stroke of ink
  web: ["M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Z", "M3 12h18", "M12 3c2.5 2.6 3.7 5.6 3.7 9s-1.2 6.4-3.7 9", "M12 3c-2.5 2.6-3.7 5.6-3.7 9s1.2 6.4 3.7 9"],
  mine: ["M9.4 7.9c.1-3 1.2-5 2.6-5s2.5 2 2.6 5", "M9 8.1c2 .5 4 .5 6 0", "M12 9.6a2.9 2.9 0 1 0 0 5.8 2.9 2.9 0 0 0 0-5.8Z",
    "M4.8 21c.9-2.6 3.8-4.2 7.2-4.2s6.3 1.6 7.2 4.2"],  // a person in the band's tall cap
  other: ["M4 4h7v7H4Z", "M13 4h7v7h-7Z", "M4 13h7v7H4Z", "M13 13h7v7h-7Z"],
  // the Chat tab (chat.js): the list of conversations, the memory (a seal), a schedule (an hourglass), a file, send (an
  // arrow), "only models on this computer" (a shield)
  sidebar: ["M4 5h16v14H4Z", "M9.5 5v14"],
  folder: ["M3.5 6h6l2 2.5h9V19h-17Z"],  // a project (projects.js)
  memory: ["M12 3a2.3 2.3 0 1 0 0 4.6A2.3 2.3 0 0 0 12 3Z", "M10.6 7.2 9.8 12h4.4l-.8-4.8", "M5.5 12h13v4.2h-13Z", "M7.5 20.5h9"],
  clock: ["M6 3.5h12", "M6 20.5h12", "M8 3.5v2.3c0 2.4 4 3.8 4 6.2s-4 3.8-4 6.2v2.3", "M16 3.5v2.3c0 2.4-4 3.8-4 6.2s4 3.8 4 6.2v2.3", "M10.2 18.6h3.6"],
  clip: ["M19 11.5l-6.8 6.8a4 4 0 0 1-5.7-5.7l7.1-7.1a2.7 2.7 0 0 1 3.8 3.8l-7 7a1.3 1.3 0 0 1-1.9-1.9l6.4-6.4"],
  send: ["M12 20.5V4", "M7.5 8.5 12 4l4.5 4.5", "M9.5 21 12 18.5l2.5 2.5", "M9.5 17.5 12 15l2.5 2.5"],
  kalkan: ["M12 3 19 5.8v5.4c0 4.6-3 8-7 9.8-4-1.8-7-5.2-7-9.8V5.8Z", "M12 9.8a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8Z"],
  // the small buttons of a row: rename or edit (a pencil), delete (a bin), close or take out of a list (a cross)
  edit: ["M15.8 4.2a2 2 0 0 1 2.9 0l1.1 1.1a2 2 0 0 1 0 2.9L8.5 19.5 3.8 20.2l.7-4.7Z", "M14 6l4 4"],
  hook: ["M12 3.2a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8Z", "M12 7v9a4 4 0 0 1-8 0v-2.5", "M2 15.5l2-2.5 2.3 2.3"],
  trash: ["M4.5 6.5h15", "M9.5 6.5V4h5v2.5", "M6.5 6.5l.9 13.5h9.2l.9-13.5", "M10.2 10.5v6", "M13.8 10.5v6"],
  close: ["M6.5 6.5l11 11", "M17.5 6.5l-11 11"],
  // a conversation saved as a file (an arrow into a tray)
  download: ["M12 4v11", "M7.5 10.5 12 15l4.5-4.5", "M5 19.5h14"],
  // the chat: "more" (a plus), send (an arrow up), the end of the thread (an arrow down), copy (two sheets), a new
  // conversation (a pencil over a sheet), a search (a lens)
  plus: ["M12 5v14", "M5 12h14"],
  chevron: ["M9 6l6 6-6 6"],
  up: ["M12 19V5", "M6 11l6-6 6 6"],
  down: ["M12 5v14", "M6 13l6 6 6-6"],
  copy: ["M9 9h10.5v11.5H9Z", "M15 9V3.5H4.5V15H9"],
  compose: ["M11 4.5H5.5a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1V13", "M17.2 3.8a1.9 1.9 0 0 1 2.7 2.7L12 14.4l-3.6.9.9-3.6Z"],
  search: ["M10.5 4.5a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z", "M19.5 19.5l-4.7-4.7"],
  // the band's instruments: the marker of a reply, one per tool family (chat.js chatWho)
  davul: ["M4 9c0-1.6 3.6-2.8 8-2.8s8 1.2 8 2.8-3.6 2.8-8 2.8S4 10.6 4 9Z", "M4 9v7.5c0 1.6 3.6 2.8 8 2.8s8-1.2 8-2.8V9",
    "M6 11.3l2.4 7.2 2.4-6.9 2.4 6.9 2.4-6.9 2.4 6.1", "M14.5 7.5 20 2.5"],
  zurna: ["M5.5 5.5l1.6 1.6", "M6.5 7.7l5.4 6.3", "M7.7 6.5l6.3 5.4", "M11.9 14c1.7 2.3 2.3 4.6 2 6.9", "M14 11.9c2.3 1.7 4.6 2.3 6.9 2",
    "M13.9 20.9c.6.7 2.7-.4 4.6-2.4 2-1.9 3.1-4 2.4-4.6-.6-.7-2.6.4-4.6 2.4s-3.1 4-2.4 4.6Z", "M9.8 9.8h.01"],
  boru: ["M3 10.5h1.5", "M4.5 9v3", "M4.5 10.5h9.5", "M14 10.5l6.5-4.2v10.4l-6.5-4.2", "M7 10.5v4c0 1.1.9 2 2 2h4.5"],
  kos: ["M3.5 12c0-1.4 3.8-2.5 8.5-2.5s8.5 1.1 8.5 2.5-3.8 2.5-8.5 2.5S3.5 13.4 3.5 12Z", "M3.5 12c.4 4.8 4 8.5 8.5 8.5s8.1-3.7 8.5-8.5",
    "M8.2 14.3l1.3 5.6", "M15.8 14.3l-1.3 5.6", "M6.5 3.5l3.8 6", "M17.5 3.5l-3.8 6"],
  // the side panel (live.js): the four areas, the parts of Setup, the guide, the version
  flow: ["M3.5 4.5h6v5h-6Z", "M14.5 14.5h6v5h-6Z", "M9.5 7h4a2 2 0 0 1 2 2v5.5"],
  runs: ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17Z", "M10 8.5v7l5.5-3.5Z"],
  chat: ["M4 5h16v11.5h-9L6.5 20v-3.5H4Z"],
  sliders: ["M4 7h9", "M17 7h3", "M15 5a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z", "M4 17h3", "M11 17h9", "M9 15a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z"],
  chip: ["M7 7h10v10H7Z", "M10 3.5V7", "M14 3.5V7", "M10 17v3.5", "M14 17v3.5", "M3.5 10H7", "M3.5 14H7", "M17 10h3.5", "M17 14h3.5"],
  order: ["M9 6h11", "M9 12h11", "M9 18h11", "M4 6h1", "M4 12h1", "M4 18h1"],
  media: ["M4 5h16v14H4Z", "M4 16l4.5-4.5 4 4 2.5-2.5 5 5", "M15.5 8.2a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6Z"],
  puzzle: ["M4 8.5h4.2a2.1 2.1 0 1 1 3.6 0H16v4.2a2.1 2.1 0 1 1 0 3.6v4.2H4Z"],
  wrench: ["M20 7.5a4.7 4.7 0 0 1-6.2 4.4L7 18.8a2 2 0 0 1-2.8-2.8l6.9-6.8A4.7 4.7 0 0 1 15.5 3l-2.4 2.6.5 2.3 2.3.5Z"],
  key: ["M8 11.5a4 4 0 1 0 0 8 4 4 0 0 0 0-8Z", "M11 12.7 19.5 4", "M16 7.5l2.7 2.7"],
  gauge: ["M4 17a8.5 8.5 0 1 1 16 0", "M12 15.5l3.8-5"],
  info: ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17Z", "M12 11v5", "M12 7.8h.01"],
  walk: ["M6 20.5a2 2 0 1 0 0-4 2 2 0 0 0 0 4Z", "M18 7.5a2 2 0 1 0 0-4 2 2 0 0 0 0 4Z", "M8 18.5h7.5a3.25 3.25 0 0 0 0-6.5h-7a3.25 3.25 0 0 1 0-6.5H16"],
  book: ["M5 5.5a2 2 0 0 1 2-2h12v14H7a2 2 0 0 0-2 2Z", "M5 19.5a2 2 0 0 0 2 1.5h12v-3.5"],
  skill: ["M12 6.5C10 5 7 4.5 3.5 5v13.5c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5C17 4.5 14 5 12 6.5Z", "M12 6.5V20"],  // an open book
  // the team of a chat (its lead, the Mehterbaşı, is a player: band.js): a tuğ, the horsetail standard carried before the band
  tug: ["M12 2v2.2", "M12 4.2a1.6 1.6 0 1 0 0 3.2 1.6 1.6 0 0 0 0-3.2Z", "M12 7.4v14.1", "M12 7.6c-2.8 2.1-4.9 5.3-6 9.6",
    "M12 7.6c2.8 2.1 4.9 5.3 6 9.6", "M12 7.6c-1.3 2.5-2.2 5.7-2.7 9.4", "M12 7.6c1.3 2.5 2.2 5.7 2.7 9.4"],
};

function icon(name) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  for (const [k, v] of Object.entries({viewBox: "0 0 24 24", width: "20", height: "20", fill: "none", stroke: "currentColor",
    "stroke-width": "1.7", "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true", focusable: "false"})) svg.setAttribute(k, v);
  for (const d of ICONS[name] || ICONS.other) {
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d", d);
    svg.appendChild(path);
  }
  return svg;
}

// The icon tile at the top of a card: the category's icon in the category's colour.
const iconTile = (name) => h("span", {class: `tpl-icon icon-${ICONS[name] ? name : "other"}`}, icon(name));

// --- stopping a workflow run (it can be resumed later) -----------------------------------------------------------
async function stopRun(button, runId, after) {
  if (!confirm(S("confirm_cancel"))) return;
  if (await act(button, () => api("POST", `/api/runs/${runId}/cancel`))) { toast(S("cancel_sent")); pollActivity(); if (after) after(); }
}

const stopButton = (label, onclick) => h("button", {type: "button", class: "icon-btn danger stop-btn", "aria-label": label, title: label,
  onclick: (e) => { e.stopPropagation(); onclick(e.currentTarget); }}, "■");

// --- timers: every element with data-since (elapsed) or data-until (countdown) is updated each second ------------
setInterval(() => {
  const now = Date.now() / 1000;
  document.querySelectorAll("[data-since]").forEach((el) => { el.textContent = duration(Number(el.dataset.since), now); });
  document.querySelectorAll("[data-until]").forEach((el) => {
    const until = Number(el.dataset.until);
    el.textContent = until > now ? S("resets_in", {time: duration(now, until)}) : S("reset_passed");
  });
}, 1000);

// --- usage ----------------------------------------------------------------------------------------------------
const usageState = {data: null, at: 0, loading: null};

async function loadUsage(force) {
  if (!force && usageState.data && Date.now() - usageState.at < 15000) return usageState.data;
  if (!usageState.loading) {
    usageState.loading = api("GET", "/api/usage").then((data) => { usageState.data = data; usageState.at = Date.now(); return data; })
      .catch(() => usageState.data).finally(() => { usageState.loading = null; });
  }
  return usageState.loading;
}

const usageOf = (provider) => ((usageState.data && usageState.data.providers) || []).find((p) => p.provider === provider) || null;

// The windows a tool reports itself, as [{label, percent, resets}] (percent 0-100), or [] when it reports none.
function reportedWindows(entry) {
  const rep = entry && entry.tool_reported;
  if (!rep || !Array.isArray(rep.windows)) return [];
  const name = {primary: "window_5h", secondary: "window_week", five_hour: "window_5h", seven_day: "window_week", seven_day_model: "window_week_model"};
  return rep.windows.map((w) => ({label: S(name[w.name] || "window_other", {name: w.model || w.name}),
    percent: w.used_percent != null ? Number(w.used_percent) : w.utilization != null ? Math.round(Number(w.utilization) * 100) : null,
    resets: typeof w.resets_at === "number" ? w.resets_at : w.resets_at ? Date.parse(w.resets_at) / 1000 : null,
    expired: Boolean(w.expired)})).filter((w) => Number.isFinite(w.percent) && w.percent >= 0 && w.percent <= 100)
    .map((w) => ({...w, expired: w.expired || Boolean(w.resets && w.resets <= Date.now() / 1000)}));
}

// What is left of a window: "%28 kaldı". The tools report the used share; people ask how much is left.
const percentText = (value) => (value / 100).toLocaleString(LANG, {style: "percent"});
function usageLeft(reported) {
  return S("usage_percent_left", {percent: percentText(100 - reported.percent)});
}

// The remaining usage of one tool as bars (full = everything left): its own report, newest first known.
// compact: no "seen at" line. Returns [] when the tool reports nothing.
// The window closest to its limit: the one that decides how much can still be done now.
const tightest = (windows) => windows.filter((w) => !w.expired).reduce((a, w) => (!a || w.percent > a.percent ? w : a), null);

function usageBars(entry, compact) {
  let windows = reportedWindows(entry);
  if (!windows.length) return [];
  if (compact) windows = [tightest(windows) || windows[0]];  // a tool card: one bar; all of them under "Details"
  const rep = entry.tool_reported;
  const seen = rep.observed_at ? (typeof rep.observed_at === "number" ? rep.observed_at : Date.parse(rep.observed_at) / 1000) : null;
  const bars = windows.map((w) => h("div", {class: "usage-bar " + (w.expired ? "" : w.percent >= 95 ? "bad" : w.percent >= 80 ? "warn" : "")},
    h("span", {class: "small usage-bar-text"}, h("span", {}, w.label + ": ", h("b", {}, w.expired ? S("usage_window_reset") : usageLeft(w))),
      w.resets && !w.expired ? h("span", {class: "muted", "data-until": w.resets}, S("resets_in", {time: duration(Date.now() / 1000, w.resets)})) : null),
    w.expired ? null : h("span", {class: "track", role: "img", "aria-label": `${w.label}: ${usageLeft(w)}`}, h("span", {class: "fill", "data-w": 100 - w.percent}))));
  bars.forEach((bar) => bar.querySelectorAll("[data-w]").forEach((el) => (el.style.width = el.dataset.w + "%")));
  return compact || !seen ? bars : [...bars, h("p", {class: "small muted"}, S("usage_observed", {time: fmtTime(seen)}))];
}

const usageUnavailable = (entry) => entry?.tool === "antigravity" ? S("usage_antigravity_unavailable") : "";

function usageReport(entry, compact) {
  const bars = usageBars(entry, compact);
  if (bars.length) return bars;
  const unavailable = usageUnavailable(entry);
  return unavailable ? h("p", {class: "small muted"}, unavailable) : null;
}

// Near a limit: "bad" while a limit is active or a window is at 95 %, "warn" from 80 %.
function usageLevel(entry) {
  if (!entry) return "";
  if (entry.resets_at > Date.now() / 1000) return "bad";
  const top = Math.max(-1, ...reportedWindows(entry).filter((w) => !w.expired).map((w) => w.percent));
  return top >= 95 ? "bad" : top >= 80 ? "warn" : "";
}

// A short text for a model picker: "5 saat: %46 kaldı", or the limit, or Mehteran's own count of the last 5 hours.
function usageHintText(provider) {
  const entry = usageOf(provider);
  if (!entry) return "";
  if (entry.resets_at > Date.now() / 1000) return S("hint_limited", {time: fmtTime(entry.resets_at)});
  const windows = reportedWindows(entry).filter((w) => !w.expired);
  if (windows.length) return windows.map((w) => `${w.label}: ${usageLeft(w)}`).join(" · ");
  const five = entry.windows && entry.windows["5h"];
  return [usageUnavailable(entry), five && five.calls ? S("hint_calls_5h", {count: five.calls}) : ""].filter(Boolean).join(" · ");
}

// A hint element that follows a provider choice: hint.show("claude").
function usageHint() {
  const el = h("span", {class: "usage-hint small"});
  el.show = (provider) => {
    const text = usageHintText(provider);
    el.textContent = text;
    el.hidden = !text;
    el.className = "usage-hint small " + usageLevel(usageOf(provider));
  };
  return el;
}

// The usage part of a Setup tool card; filled when GET /api/usage answers.
function usageSlot(provider) {
  return h("div", {class: "usage-slot", "data-provider": provider});
}

// The remaining usage on a ready tool's card, outside "Details": filled with the same answer.
function usageMini(provider) {
  return h("div", {class: "usage-mini", "data-provider": provider});
}

async function fillUsageSlots(force) {
  const slots = document.querySelectorAll(".usage-slot, .usage-mini, .usage-cell");
  if (!slots.length) return;
  await loadUsage(force);
  document.querySelectorAll(".usage-slot").forEach((slot) => fill(slot, usageBox(slot.dataset.provider)));
  document.querySelectorAll(".usage-mini").forEach((slot) => fill(slot, usageReport(usageOf(slot.dataset.provider), true)));
  document.querySelectorAll(".usage-cell").forEach((slot) => fill(slot, usageCell(slot.dataset.provider)));
  drawUsageChip();
}

// A cell of the Setup panel's tool table: the bars, or why there are none.
function usageCell(provider) {
  const entry = usageOf(provider);
  const bars = usageBars(entry, false);
  if (bars.length) return bars;
  if (entry && entry.resets_at > Date.now() / 1000) return h("span", {class: "small bad-text"}, S("hint_limited", {time: fmtTime(entry.resets_at)}));
  const five = entry && entry.windows && entry.windows["5h"];
  return h("span", {class: "small muted"}, (providerInfo(provider) || {}).local ? S("usage_left_local")
    : [usageUnavailable(entry) || S("usage_left_none"), five && five.calls ? " " + S("hint_calls_5h", {count: five.calls}) : ""]);
}

// Asks the tools again now (Claude Code: its own "/usage" report, no model call).
async function refreshUsage(button) {
  const claude = ((usageState.data && usageState.data.providers) || []).filter((p) => p.tool === "claude" && p.configured);
  await act(button, async () => {
    for (const p of claude) await api("POST", `/api/usage/probe/${encodeURIComponent(p.provider)}`);
    return true;
  });
  await fillUsageSlots(true);
}

function usageBox(provider) {
  const entry = usageOf(provider);
  if (!usageState.data) return h("p", {class: "small muted"}, S("usage_unknown"));
  const counts = (w) => (w ? [S("usage_calls", {count: w.calls}), w.failed ? S("usage_failed", {count: w.failed}) : null,
    w.quota ? S("usage_quota_hits", {count: w.quota}) : null, w.seconds ? duration(1, 1 + w.seconds) : null].filter(Boolean).join(" · ") : "–");
  const rows = entry?.calls ? ["today", "5h", "7d"].map((key) => h("tr", {},
    h("th", {scope: "row"}, S("usage_window_" + key)), h("td", {}, counts(entry.windows?.[key])))) : [];
  const parts = [h("h4", {}, S("usage_title")),
    entry && entry.calls ? h("table", {class: "usage-table"}, h("tbody", {}, rows)) : h("p", {class: "small muted"}, S("usage_none"))];
  const quota = entry && (entry.last_quota || null);
  if (quota) {
    const limited = entry.resets_at > Date.now() / 1000;
    parts.push(h("div", {class: "small " + (limited ? "notice warn" : "muted")},
      S("usage_last_limit", {time: fmtTime(quota.at)}),
      limited ? [" · ", h("b", {"data-until": entry.resets_at}, S("resets_in", {time: duration(Date.now() / 1000, entry.resets_at)}))] : null,
      quota.message ? h("div", {class: "muted"}, quota.message) : null));
  }
  // What the tool reports itself, or what we can say when the report is missing.
  const tool = entry ? entry.tool : null;
  const report = usageReport(entry, false);
  parts.push(h("div", {class: "usage-reported"}, h("span", {class: "small fld-label"}, S("usage_left_title")),
    report || h("p", {class: "small muted"}, S("usage_unknown")),
    tool === "codex" && !report ? h("p", {class: "small muted"}, S("usage_codex_note")) : null));
  if (tool === "claude") {
    parts.push(h("div", {class: "row"}, h("button", {type: "button", class: "btn small", onclick: (e) => refreshUsage(e.currentTarget)}, S("usage_check")),
      h("span", {class: "small muted"}, S("usage_check_note"))));
  }
  return h("section", {class: "usage-box"}, parts);
}

// --- switching the model of a step ----------------------------------------------------------------------------
const SWITCHABLE = new Set(["waiting_quota", "failed", "cancelled", "interrupted"]);

// Every configured model, grouped by tool, without the current one; the usage hint in each tool's label.
function modelChoices(current, selected, localOnly) {
  const providers = (INFO && INFO.providers) || [];
  return providers.map((p) => {
    if (localOnly && !p.local) return null;
    const hint = usageHintText(p.name);
    const names = [p.name, ...(p.models || []).map((m) => `${p.name}/${m}`)].filter((n) => n !== current);
    return names.length ? h("optgroup", {label: p.name + (hint ? ` (${hint})` : "")},
      names.map((n) => h("option", {value: n, selected: n === selected}, n))) : null;
  });
}

// A "check and correct" step has two models: the one that was asked last (its check, or the text) is the one that
// waits or failed, so it is the one to change.
function stoppedAtCheck(run, nodeId) {
  const last = run.providers[`${nodeId}:review`] && run.events.filter((ev) => ev.node_id === nodeId && ev.kind === "progress").pop();
  return Boolean(last && last.key === "refine_checking");
}
const stoppedModel = (run, nodeId) => run.providers[stoppedAtCheck(run, nodeId) ? `${nodeId}:review` : nodeId];

function switchBox(run, runId, nodeId, refresh) {
  const n = run.nodes[nodeId];
  const current = stoppedModel(run, nodeId);
  if (!current || !SWITCHABLE.has(n.status) || !run.node_info[nodeId] || !(INFO.providers || []).length) return null;
  const key = `${runId}:${nodeId}`;
  const open = state.switchOpen === key;
  const waiting = n.status === "waiting_quota";
  const head = h("div", {class: "row switch-head"},
    waiting ? h("button", {type: "button", class: "btn small" + (open ? "" : " primary"), "aria-pressed": String(!open),
      onclick: () => { state.switchOpen = null; refresh(); }}, S("keep_waiting")) : null,
    h("button", {type: "button", class: "btn small" + (open ? " primary" : ""), "aria-expanded": String(open),
      onclick: () => { state.switchOpen = open ? null : key; loadUsage().then(refresh); }}, S("switch_model")));
  const parts = [h("p", {class: "small"}, S(waiting ? "switch_waiting_hint" : "switch_failed_hint", {model: current})), head];
  if (open) {
    const select = h("select", {"aria-label": S("switch_to"), onchange: (e) => { state.switchChoice = e.currentTarget.value; hint.show(e.currentTarget.value.split("/")[0]); }},
      modelChoices(current, state.switchChoice, run.local_only));
    const hint = usageHint();
    if (!state.switchChoice || state.switchChoice === current) state.switchChoice = select.value;
    hint.show(select.value.split("/")[0]);
    parts.push(h("div", {class: "row switch-pick"}, h("label", {class: "small"}, S("switch_to"), " ", select), hint,
      h("button", {type: "button", class: "btn primary small switch-go", disabled: !select.value, onclick: async (e) => {
        const button = e.currentTarget;
        const provider = select.value;
        const name = provider.split("/")[0];
        const target = INFO.providers.find((p) => p.name === name);
        const from = INFO.providers.find((p) => p.name === current.split("/")[0]);
        if (from?.local && target && !target.local &&
          !await askConfirm(S("switch_model"), [S("switch_cloud_confirm", {provider: target.name})], S("switch_go"))) return;
        const r = await act(button, () => api("POST", `/api/runs/${runId}/nodes/${nodeId}/switch`, {provider, review: stoppedAtCheck(run, nodeId)}));
        if (r) { toast(S("switched_toast", {model: provider})); state.switchOpen = null; state.switchChoice = null; refresh(); }
      }}, S("switch_go"))));
  }
  return h("div", {class: "switch-box notice " + (waiting ? "warn" : "")}, parts);
}

// The model changes of a step, from the run's events.
function switchEvents(run, nodeId) {
  const events = run.events.filter((ev) => ev.node_id === nodeId && ev.kind === "provider_switched");
  return events.length ? h("ul", {class: "plain small switch-events"}, events.map((ev) => h("li", {}, fmtTime(ev.time), " · ", ev.message))) : null;
}

// --- a step's live log ----------------------------------------------------------------------------------------
// One panel element, kept between the run page's redraws (its text, its scroll position); its own reader asks only
// for the new bytes, often while the step works and slowly while the window is hidden.
const liveLog = {runId: null, node: null, offset: 0, text: "", done: false, follow: true, scroll: 0, timer: null, el: null};

function liveLogPanel(run, runId) {
  const busy = run.graph.nodes.map((g) => g.id).find((id) => ["running", "waiting_quota"].includes(run.nodes[id].status));
  const started = run.graph.nodes.map((g) => g.id).filter((id) => run.nodes[id].started);
  const node = state.selectedNode && run.nodes[state.selectedNode] ? state.selectedNode : busy || started[started.length - 1];
  if (!node) return null;
  if (liveLog.runId !== runId || liveLog.node !== node || !liveLog.el) startLiveLog(runId, node);
  const n = run.nodes[node], info = run.node_info[node];
  fill(liveLog.title, S("live_log"), " · ", (info && L(info.label)) || node, " ", badge(n.status));
  liveLog.timing.replaceChildren(...(n.started ? [S("elapsed"), ": ", n.finished ? duration(n.started, n.finished)
    : h("span", {"data-since": n.started}, duration(n.started, Date.now() / 1000))] : []),
  n.attempts > 1 ? ` · ${S("attempts")}: ${n.attempts}` : "");
  if (!liveLog.done && !liveLog.timer) liveLog.timer = setTimeout(pollLiveLog);  // once the page has placed the panel
  if (run.active) nudgeActivity();  // the header learns of a run that started a moment ago
  return liveLog.el;
}

function startLiveLog(runId, node) {
  clearTimeout(liveLog.timer);
  Object.assign(liveLog, {runId, node, offset: 0, text: "", done: false, follow: true, scroll: 0, timer: null});
  const pre = h("pre", {class: "log live-pre", tabindex: "0", "aria-live": "off"});
  const jump = h("button", {type: "button", class: "btn small live-jump", hidden: true, onclick: () => {
    liveLog.follow = true;
    jump.hidden = true;
    pre.scrollTop = pre.scrollHeight;
  }}, S("log_follow"));
  pre.addEventListener("scroll", () => {
    if (liveLog.restoring) return;
    const atEnd = pre.scrollHeight - pre.scrollTop - pre.clientHeight < 24;
    liveLog.follow = atEnd;
    liveLog.scroll = pre.scrollTop;
    jump.hidden = atEnd;
  });
  const copy = h("button", {type: "button", class: "btn small", onclick: async () => {
    try { await navigator.clipboard.writeText(liveLog.text); confirmPop(copy); toast(S("copied")); }
    catch {
      const range = document.createRange();
      range.selectNodeContents(pre);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      toast(S("copy_select"));
    }
  }}, S("copy"));
  liveLog.title = h("h3", {});
  liveLog.timing = h("span", {class: "small muted"});
  liveLog.pre = pre;
  liveLog.jump = jump;
  liveLog.el = h("section", {class: "card box live-log"}, h("div", {class: "row live-head"}, liveLog.title, liveLog.timing,
    h("span", {class: "grow"}), jump, copy), pre);
  pre.textContent = S("loading");
}

// After the page put the panel back (a redraw): its scroll position again.
function liveLogPlaced() {
  if (!liveLog.el || !liveLog.el.isConnected) return;
  liveLog.restoring = true;
  liveLog.pre.scrollTop = liveLog.follow ? liveLog.pre.scrollHeight : liveLog.scroll;
  requestAnimationFrame(() => { liveLog.restoring = false; });
}

async function pollLiveLog() {
  liveLog.timer = null;
  const {runId, node} = liveLog;
  if (!liveLog.el || !liveLog.el.isConnected || state.hash !== "runs/" + runId) return;
  let part;
  try { part = await api("GET", `/api/runs/${runId}/log?node=${encodeURIComponent(node)}&offset=${liveLog.offset}`); }
  catch { part = null; }
  if (liveLog.runId !== runId || liveLog.node !== node) return;  // another step was chosen meanwhile
  if (part) {
    if (!liveLog.offset) liveLog.pre.textContent = "";
    if (part.text) {
      liveLog.text += part.text;
      if (liveLog.text.length > 400000) liveLog.text = liveLog.text.slice(-300000);  // the page keeps the end
      liveLog.pre.textContent = liveLog.text;
    } else if (!liveLog.text) liveLog.pre.textContent = S(part.done ? "log_empty" : "log_waiting");
    liveLog.offset = part.offset;
    liveLog.done = part.done;
    if (liveLog.follow) liveLog.pre.scrollTop = liveLog.pre.scrollHeight;
  }
  if (liveLog.done) return;
  liveLog.timer = setTimeout(pollLiveLog, document.hidden ? 5000 : part && part.text ? 700 : 1500);
}

// --- the header's activity indicator ----------------------------------------------------------------------------
const activity = {data: null, timer: null};

async function pollActivity() {
  clearTimeout(activity.timer);
  activity.at = Date.now();
  try { activity.data = await api("GET", "/api/activity"); } catch { /* keeps the last answer */ }
  drawActivity();
  const busy = activity.data && activity.data.runs.length + (activity.data.chats || []).length;
  if (activity.data) {
    chatActivity(activity.data.chats || [], !busy);  // chat.js: the "writing…" marks of its list
    sideActivity(activity.data.runs);  // live.js
  }
  // Often while something works; rarely when nothing does; slower again while the window is hidden.
  activity.timer = setTimeout(pollActivity, (busy ? 4000 : 20000) * (document.hidden ? 4 : 1));
}

// Asks again soon when the last answer is older than a few seconds (a run was just started or opened).
function nudgeActivity() {
  if (Date.now() - (activity.at || 0) > 3000) pollActivity();
}

function drawActivity() {
  const button = document.getElementById("activity");
  const pop = document.getElementById("activity-pop");
  if (!button || !activity.data) return;
  const {runs} = activity.data;
  const chats = activity.data.chats || [];  // the chat replies being written (mehteran/chat.py)
  const count = runs.length + chats.length;
  const waiting = runs.some((r) => r.waiting_quota);
  button.hidden = !count;
  button.className = "activity-btn" + (waiting ? " warn" : "");
  fill(button, h("span", {class: "dot", "aria-hidden": "true"}), h("span", {class: "activity-name"}, S("activity_count", {count})), h("span", {class: "activity-count", "aria-hidden": "true"}, String(count)));
  button.setAttribute("aria-label", S("activity_label", {count}));
  if (!count) pop.hidden = true;
  const now = Date.now() / 1000;
  const chatRow = (c) => {
    const name = c.title || S("chat_untitled");
    return h("li", {}, h("div", {class: "activity-head"},
      h("button", {type: "button", class: "linkish", onclick: () => { pop.hidden = true; go("chat/" + c.id); }}, h("b", {dir: "auto"}, name)),
      stopButton(S("stop_named", {name}), async (b) => { bandCalled.set(c.id, Date.now()); if (await act(b, () => api("POST", `/api/chat/${c.id}/cancel`, {}))) pollActivity(); })),
      h("div", {class: "small muted"}, S("chat_activity", {model: c.model || S("chat_model_unknown")}),
        typeof c.started === "number" ? [" · ", h("span", {"data-since": c.started}, duration(c.started, now))] : ""));
  };
  fill(pop, h("h3", {}, S("activity_title")),
    count ? h("ul", {class: "plain activity-list"},
      runs.map((r) => h("li", {}, h("div", {class: "activity-head"}, h("button", {type: "button", class: "linkish", onclick: () => { pop.hidden = true; go("runs/" + r.id); }},
        h("b", {}, r.workflow_name)), stopButton(S("stop_named", {name: r.workflow_name}), (b) => stopRun(b, r.id))),
        h("div", {class: "small muted"}, S(r.waiting_quota ? "status_waiting_quota" : "status_" + r.status), " · ",
          S("nodes_done", {done: r.done, total: r.total}), " · ", r.started ? h("span", {"data-since": r.started}, duration(r.started, now)) : ""),
        r.nodes.map((n) => h("div", {class: "small"}, "· ", n.id, n.progress ? ` (${n.progress})` : "", n.waiting_reason ? h("span", {class: "warn-text"}, " — " + n.waiting_reason) : "")))),
      chats.map(chatRow))
      : h("p", {class: "small muted"}, S("activity_none")));
}

// A small window that a button opens; a click elsewhere or Escape closes it. Returns the function that closes it.
function popover(button, pop, onOpen) {
  const close = () => { pop.hidden = true; button.setAttribute("aria-expanded", "false"); };
  button.addEventListener("click", () => {
    pop.hidden = !pop.hidden;
    button.setAttribute("aria-expanded", String(!pop.hidden));
    if (!pop.hidden && onOpen) onOpen();
  });
  document.addEventListener("click", (e) => { if (!pop.hidden && !pop.contains(e.target) && !button.contains(e.target)) close(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !pop.hidden) { e.preventDefault(); close(); button.focus(); } });
  return close;
}

function setUpActivity() {
  popover(document.getElementById("activity"), document.getElementById("activity-pop"), pollActivity);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) pollActivity(); });
  pollActivity();
}

// --- the header's remaining-usage chip ------------------------------------------------------------------------------
// "Kalan: Claude Code %28 · Codex %7": the smallest remaining share of each tool that reports one. Its list shows
// every window with its reset time and shows when Antigravity usage is unavailable.
const usageChip = {timer: null};

async function pollUsage() {
  clearTimeout(usageChip.timer);
  const data = await loadUsage(true);
  drawUsageChip();
  document.querySelectorAll(".usage-mini").forEach((slot) => fill(slot, usageReport(usageOf(slot.dataset.provider), true)));
  document.querySelectorAll(".usage-cell").forEach((slot) => fill(slot, usageCell(slot.dataset.provider)));
  // The server asks Claude Code in the background when its last report is old: the answer is there a moment later.
  usageChip.timer = setTimeout(pollUsage, data && data.refreshing ? 5000 : 60000 * (document.hidden ? 4 : 1));
}

function drawUsageChip() {
  const button = document.getElementById("usage-chip");
  const pop = document.getElementById("usage-pop");
  if (!button || !usageState.data) return;
  const label = (name) => { const p = providerInfo(name) || ((INFO && INFO.providers) || []).find((x) => x.name === name); return (p && p.label) || name; };
  const tools = usageState.data.providers.filter((p) => p.configured).map((p) => {
    const windows = reportedWindows(p);
    return {entry: p, name: label(p.provider), windows, live: windows.filter((w) => !w.expired), limited: p.resets_at > Date.now() / 1000,
      unavailable: !windows.length && (p.calls || providerInfo(p.provider)?.signed_in) ? usageUnavailable(p) : ""};
  }).filter((t) => t.windows.length || t.limited || t.unavailable);
  button.hidden = !tools.length;
  if (!tools.length) { pop.hidden = true; return; }
  const levels = tools.map((t) => usageLevel(t.entry));
  button.className = "activity-btn usage-chip " + (levels.includes("bad") ? "bad" : levels.includes("warn") ? "warn" : "");
  // A row per tool: its colour, its name, what is left of its tightest window as a bar and a number. The window ("weekly")
  // is beside the title when it is the same for all: a 5-hour and a weekly share are not one scale.
  const rows = tools.filter((t) => t.live.length || t.limited || t.unavailable).map((t) => {
    const top = tightest(t.live), left = t.limited || !top ? 0 : 100 - top.percent;
    const unknown = !top && !t.limited;
    const bar = unknown ? null : h("span", {class: "fill"});
    if (bar) bar.style.width = left + "%";
    return h("span", {class: "usage-chip-tool " + usageLevel(t.entry)}, h("span", {class: "tool-mark " + toolFamily(t.entry.provider), "aria-hidden": "true"}),
      h("span", {class: "usage-chip-name"}, t.name.replace(/ \(.*\)$/, "").replace(/ (Code|CLI)$/, "") + " "),
      h("span", {class: bar ? "track" : "", "aria-hidden": "true"}, bar),
      unknown ? h("b", {title: t.unavailable}, "—", h("span", {class: "visually-hidden"}, " " + t.unavailable)) : h("b", {}, percentText(left)),
      top && !t.limited ? h("span", {class: "visually-hidden"}, ` · ${top.label} `) : null);
  });
  const labels = [...new Set(tools.filter((t) => t.live.length && !t.limited).map((t) => tightest(t.live).label))];
  fill(button, h("span", {class: "usage-chip-title"}, h("span", {}, S("usage_left_short")), labels.length === 1 ? h("span", {"aria-hidden": "true"}, labels[0]) : null), rows);
  button.setAttribute("aria-label", S("usage_left_title") + ": " + button.textContent);
  const hasReport = tools.some((t) => t.windows.length || (t.limited && !t.unavailable));
  fill(pop, h("div", {class: "activity-head"}, h("h3", {}, S("usage_left_title")),
    hasReport ? h("button", {type: "button", class: "btn small", onclick: (e) => refreshUsage(e.currentTarget)}, S("usage_refresh")) : null),
    h("ul", {class: "plain usage-pop-list"}, tools.map((t) => h("li", {}, h("b", {}, t.name),
      t.limited ? h("div", {class: "small bad-text"}, S("hint_limited", {time: fmtTime(t.entry.resets_at)})) : null, usageReport(t.entry, false)))),
    hasReport ? h("p", {class: "small muted"}, S("usage_left_note")) : null,
    h("button", {type: "button", class: "linkish small", onclick: () => { pop.hidden = true; button.setAttribute("aria-expanded", "false"); go("setup"); }}, S("usage_open_setup")));
}

function setUpUsageChip() {
  popover(document.getElementById("usage-chip"), document.getElementById("usage-pop"), pollUsage);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) pollUsage(); });
  loadProviderStates().catch(() => null).then(pollUsage);  // app.js: the tools' names
}

// --- favorites -------------------------------------------------------------------------------------------------
function favoriteButton(item, onChange) {
  const on = Boolean(item.favorite);
  return h("button", {type: "button", class: "icon-btn star" + (on ? " on" : ""), "aria-pressed": String(on),
    "aria-label": S(on ? "favorite_remove" : "favorite_add", {name: L(item.name) || item.id}), title: S(on ? "favorite_remove" : "favorite_add", {name: L(item.name) || item.id}),
    onclick: async (e) => {
      e.stopPropagation();
      const r = await act(e.currentTarget, () => api("PUT", `/api/templates/${item.source}/${item.id}/favorite`, {on: !on}));
      if (!r) return;
      for (const t of state.templates || []) if (t.source === item.source && t.id === item.id) t.favorite = r.favorite;
      item.favorite = r.favorite;
      if (onChange) onChange();
      const again = document.querySelector(`.icon-btn.star[aria-label*="${CSS.escape(L(item.name) || item.id)}"]`);
      if (again && r.favorite) confirmPop(again);
    }}, on ? "★" : "☆");
}

// --- the run form's last values (not files; nothing that looks like a secret) ------------------------------------
const SECRETISH = /key|token|password|parola|secret|şifre/i;
const lastKey = (source, id) => `mehteran.last.${source}:${id}`;

function rememberInputs(source, id, fields) {
  const values = {};
  for (const {spec, control} of fields) {
    if (spec.type === "file" || SECRETISH.test(spec.id) || SECRETISH.test(JSON.stringify(spec.label || ""))) continue;
    const value = control.read();
    if (typeof value === "string" && value.length <= 20000) values[spec.id] = value;
  }
  try { localStorage.setItem(lastKey(source, id), JSON.stringify(values)); } catch { /* no storage */ }
}

function recallInputs(source, id) {
  try {
    const data = JSON.parse(localStorage.getItem(lastKey(source, id)) || "null");
    return data && typeof data === "object" && Object.keys(data).length ? data : null;
  } catch { return null; }
}

// --- motion: progress bars that grow, counters that tick, skeletons, a first stagger, small confirmations -------
// Every movement is skipped when the system asks for less motion (the CSS keeps its animations in a
// prefers-reduced-motion: no-preference block too). Only transform and opacity move.
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const barMemory = new Map();

// Progress bars drawn anew at each refresh grow from where they were: scaleX from the last value to the new one.
// scope: what the bars belong to (a run), so that their order is their key.
function animateBars(els, scope) {
  // the endless animations of the page (a sheen, a pulse) keep their phase through the redraws
  document.getElementById("run")?.style.setProperty("--phase", `-${Date.now() % 2400}ms`);
  [...els].forEach((el, i) => {
    const key = `${scope}:${i}`;
    const to = Math.max(0, Math.min(100, Number(el.dataset.w) || 0));
    const from = barMemory.get(key);
    barMemory.set(key, to);
    el.classList.add("scaled");
    el.style.width = "100%";
    if (from == null || from === to || calm()) { el.style.transform = `scaleX(${to / 100})`; return; }
    el.style.transform = `scaleX(${from / 100})`;
    requestAnimationFrame(() => requestAnimationFrame(() => { el.style.transform = `scaleX(${to / 100})`; }));
  });
}

// A loop's part counter ("3/10") counts up from the last value it showed.
const partMemory = new Map();
function tickParts(els, scope) {
  [...els].forEach((el, i) => {
    const key = `${scope}:${i}`;
    const to = Number(el.dataset.done);
    const from = partMemory.get(key);
    partMemory.set(key, to);
    if (from == null || from >= to || calm()) return;
    const text = el.textContent, start = performance.now();
    const step = (now) => {
      const k = Math.min(1, (now - start) / 450);
      el.textContent = text.replace(String(to), String(Math.round(from + (to - from) * k)));
      if (k < 1 && el.isConnected) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
}

// Grey shapes in the place of what is being read: "cards" (the library), "tools" (Setup), "run" (a run page).
function skeleton(kind) {
  const line = (w) => h("span", {class: "sk-line", "data-sk": w});
  const card = () => h("div", {class: "sk-card", "aria-hidden": "true"}, line(60), line(90), line(75));
  const el = kind === "run"
    ? h("div", {class: "skeleton sk-run", "aria-hidden": "true"}, h("div", {class: "sk-line sk-title"}), line(40), h("div", {class: "sk-block"}),
      h("div", {class: "sk-cols"}, h("div", {class: "sk-block"}), h("div", {class: "sk-block short"})))
    : h("div", {class: "skeleton sk-grid " + kind, "aria-hidden": "true"}, Array.from({length: kind === "tools" ? 4 : 6}, card));
  el.querySelectorAll("[data-sk]").forEach((x) => (x.style.width = x.dataset.sk + "%"));
  return h("div", {class: "sk-wrap", role: "status", "aria-label": S("loading")}, el);
}

// The library's cards come in one after the other, once per page load.
function staggerOnce(grid) {
  if (staggerOnce.done || calm()) return;
  staggerOnce.done = true;
  grid.querySelectorAll(".tpl-card").forEach((card, i) => card.style.setProperty("--i", Math.min(i, 14)));
  grid.classList.add("stagger");
  setTimeout(() => grid.classList.remove("stagger"), 1600);
}

// A button that did its job (copied, saved) shows a short check.
function confirmPop(button) {
  if (!button) return;
  button.classList.remove("did");
  void button.offsetWidth;  // restarts the animation
  button.classList.add("did");
  setTimeout(() => button.classList.remove("did"), 1300);
}

// --- the guide and the version ------------------------------------------------------------------------------------------------
const footerState = {stamp: "", stale: false};

async function openBugReport() {
  const happened = h("textarea", {id: "bug-report-what", rows: 3});
  const report = h("textarea", {id: "bug-report-text", rows: 12, spellcheck: "false", readonly: true});
  const status = h("p", {class: "small muted", role: "status"}, S("loading"));
  const fullText = () => {
    const what = happened.value.trim();
    return (what ? `## ${S("bug_report_what")}\n\n${what}\n\n` : "") + report.value;
  };
  const copyText = async (text, message) => {
    try {
      await navigator.clipboard.writeText(text);
      status.textContent = message;
    } catch {
      status.textContent = S("bug_report_copy_failed");
    }
  };
  const copy = h("button", {type: "button", class: "btn", disabled: true,
    onclick: () => copyText(fullText(), S("bug_report_copied"))}, S("copy"));
  const issue = h("button", {type: "button", class: "btn primary", disabled: true, onclick: () => {
    const text = fullText();
    const url = (body) => `${REPO_URL}/issues/new?${new URLSearchParams({title: S("footer_report"), body})}`;
    let href = url(text);
    if (href.length > 7000) {
      const chars = Array.from(text);
      let low = 0, high = chars.length;
      while (high - low > 1) {
        const middle = Math.floor((low + high) / 2);
        if (url(chars.slice(0, middle).join("")).length <= 7000) low = middle;
        else high = middle;
      }
      href = url(chars.slice(0, low).join(""));
      copyText(text, S("bug_report_copied_long"));
    }
    window.open(href, "_blank", "noopener,noreferrer");
  }}, S("bug_report_open_issue"));
  openDrawer(
    h("div", {class: "drawer-head"}, h("h2", {id: "drawer-title"}, S("footer_report")),
      h("button", {type: "button", class: "icon-btn line-icon drawer-x", "aria-label": S("close"), title: S("close"),
        onclick: closeDrawer}, icon("close"))),
    h("p", {class: "drawer-desc"}, S("bug_report_description")),
    h("label", {class: "fld", for: "bug-report-what"}, h("span", {class: "fld-label"}, S("bug_report_what")), happened),
    h("label", {class: "fld", for: "bug-report-text"}, h("span", {class: "fld-label"}, S("bug_report_text")), report),
    h("div", {class: "row drawer-actions"}, copy, issue), status);
  happened.focus();
  try {
    report.value = (await api("GET", "/api/bug-report")).text;
    report.readOnly = false;
    copy.disabled = false;
    issue.disabled = false;
    status.textContent = S("bug_report_ready");
  } catch {
    status.textContent = S("bug_report_load_failed");
  }
}

// Two buttons in the foot of the side panel: the guide, and a small window with the links, the data folder and the version.
function drawFooter() {
  const foot = document.getElementById("footer");
  if (!foot || !INFO) return;
  const path = h("code", {class: "foot-path"}, INFO.home || "");
  const copy = h("button", {type: "button", class: "btn small", onclick: async (e) => {
    const b = e.currentTarget;
    try { await navigator.clipboard.writeText(INFO.home || ""); confirmPop(b); toast(S("footer_path_copied")); }
    catch { getSelection().selectAllChildren(path); toast(S("copy_select")); }
  }}, S("copy"));
  const link = (name, href) => h("li", {}, h("a", {href, target: "_blank", rel: "noopener noreferrer"}, name + " ↗"));
  const pop = h("div", {class: "activity-pop card about-pop", id: "about-pop", hidden: true},
    h("ul", {class: "about-links"}, h("li", {}, h("button", {type: "button", class: "linkish", onclick: () => { close(); openDocs(); }}, S("footer_docs"))),
      link(S("footer_website"), siteUrl("")), link("GitHub", REPO_URL),
      h("li", {}, h("button", {type: "button", class: "linkish", id: "bug-report-open", "aria-haspopup": "dialog", onclick: () => {
        close(); button.focus(); openBugReport();
      }}, S("footer_report")))),
    h("h3", {}, S("footer_data")), path, h("div", {class: "row"}, copy), h("p", {class: "small muted"}, S("footer_local")),
    h("h3", {}, S("footer_version")), h("p", {class: "small"}, `v${INFO.version}`, footerState.stamp ? h("code", {}, footerState.stamp) : null),
    h("p", {class: "small " + (footerState.stale ? "warn-text" : "muted")}, S(footerState.stale ? "footer_stale" : "footer_updates")));
  const button = h("button", {type: "button", class: "chat-icon", id: "about-open", "aria-label": S("footer_version") + ", " + S("footer_data"), title: `v${INFO.version}`,
    "aria-expanded": "false", "aria-controls": "about-pop"}, `v${INFO.version}`, footerState.stale ? h("span", {class: "warn-dot", "aria-hidden": "true"}) : null);
  const close = popover(button, pop);
  const tours = typeof tourStart === "function" ? h("button", {type: "button", class: "chat-icon", id: "tour-open", onclick: tourStart}, icon("walk"), h("span", {}, S("tour_open"))) : null;
  fill(foot, tours, h("button", {type: "button", class: "chat-icon", id: "docs-open", "aria-label": S("footer_docs"), title: S("footer_docs"), onclick: () => openDocs()}, icon("book"), h("span", {}, S("footer_docs"))), button, pop);
}

async function setUpFooter() {
  try {
    const v = await (await fetch("/api/version", {cache: "no-store"})).json();
    footerState.stamp = v.stamp || "";
    footerState.stale = Boolean(v.stale);
  } catch { /* shown without them */ }
  drawFooter();
  // A new language: the texts again (the page sets <html lang>).
  new MutationObserver(drawFooter).observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});
}

// ===== the side panel ============================================================================================
// At the same place on every screen, with what belongs to the open area: the search, the views and the favorites of
// Workflows, the newest runs, the conversations (chat.js), the parts of Setup. Its foot has the usage, the guide and the
// version (above).
// - The button in the top bar closes and opens it (kept in this browser). The editor starts without it.
// - Up to 860px, and in the editor, it is a drawer over the page.
const side = {tab: "", runsKey: "", activityKey: ""};
const sideNarrow = matchMedia("(max-width: 860px)");
const sideOver = () => sideNarrow.matches || document.body.classList.contains("editing");  // it opens over the page

// Open or close the panel where it lies over the page.
function sideDrawer(open, refocus) {
  const was = document.body.classList.contains("side-open");
  document.body.classList.toggle("side-open", open);
  $("#side-scrim").hidden = !open;
  $("main").inert = open;
  sideExpanded();
  if (open) $("#side-panel [data-side]:not([hidden]) :is(button, a, input)").focus();
  else if (was && refocus) $("#side-toggle").focus();
}

function sideExpanded() {
  const body = document.body.classList;
  $("#side-toggle").setAttribute("aria-expanded", String(sideOver() ? body.contains("side-open") : !body.contains("side-closed")));
}

function setUpSide() {
  document.body.classList.toggle("side-closed", recall("mehteran.side") === "closed");
  const toggle = $("#side-toggle");
  toggle.append(icon("sidebar"));
  toggle.addEventListener("click", () => {
    if (sideOver()) return sideDrawer(!document.body.classList.contains("side-open"), true);
    remember("mehteran.side", document.body.classList.toggle("side-closed") ? "closed" : "");
    sideExpanded();
  });
  $("#side-scrim").addEventListener("click", () => sideDrawer(false, true));
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || e.defaultPrevented || !document.body.classList.contains("side-open") || document.querySelector("dialog[open]")) return;
    e.preventDefault();  // the Escape closed the panel: it does not also stop a reply (chatKeys)
    sideDrawer(false, true);
  });
  sideNarrow.addEventListener("change", () => sideDrawer(false));
  sideExpanded();
}

// route() calls it on every change of the address.
function sideShow(tab) {
  side.tab = tab;
  document.querySelectorAll("[data-side]").forEach((el) => (el.hidden = el.dataset.side !== tab));
  sideDrawer(false);
  if (tab === "runs") sideRuns();
  if (tab === "setup") sideSetup();
}

// One row: an icon or a mark, the name, and on the other end a short state.
const sideRow = (mark, name, attrs, end) => h("a", {class: "side-row", ...attrs}, mark, h("span", {class: "side-name", dir: "auto"}, name), end || null);

// The colour of an AI tool, by its provider's name (chat.js).
const toolFamily = (name) => chatTone(chatProvider(name)) || "local";

// --- Workflows: the favorites -------------------------------------------------------------------------------------
function sideFavorites() {
  const open = state.hash.split("/").slice(1, 3).join("/");
  const list = state.templates.filter((t) => t.favorite);
  fill($("#side-favorites"), !list.length ? null : [h("h3", {class: "side-label"}, S("favorites")),
    h("ul", {class: "side-list"}, list.map((t) => h("li", {}, sideRow(iconTile(t.source === "user" ? "mine" : t.category || "other"), L(t.name) || t.id,
      {href: `#workflows/${t.source}/${t.id}`, "aria-current": open === `${t.source}/${t.id}` ? "page" : null}))))]);
}

// --- Runs: the newest ones under their day ------------------------------------------------------------------------
// The mark of a state: its form says it too, not the colour alone.
const RUN_MARKS = {succeeded: "✓", failed: "✕", rejected: "✕", waiting_approval: "Ⅱ", waiting_quota: "Ⅱ", cancelled: "–", interrupted: "–"};
const runMark = (status) => h("span", {class: "run-mark s-" + status, title: capital(S("status_" + status))},
  h("span", {"aria-hidden": "true"}, RUN_MARKS[status] || ""), h("span", {class: "visually-hidden"}, capital(S("status_" + status)) + " "));

async function sideRuns() {
  let runs;
  try { runs = await api("GET", "/api/runs"); } catch { return; }
  if (side.tab !== "runs") return;
  const open = state.hash.split("/")[1] || "", shown = runs.slice(0, 40);
  const key = [LANG, open, ...shown.map((r) => [r.id, r.status, r.waiting_quota ? 1 : 0, r.label].join(":"))].join("|");
  if (key === side.runsKey) return;
  side.runsKey = key;
  let last = "";
  fill($("#side-runs"), shown.map((r) => {
    const day = chatGroup(r.created), head = day !== last;  // chat.js
    last = day;
    const name = r.label || r.main_input || r.workflow_name;
    return [head ? h("li", {}, h("h3", {class: "side-label"}, S("chat_group_" + day))) : null,
      h("li", {}, h("a", {class: "side-row two", href: "#runs/" + r.id, "aria-current": r.id === open ? "page" : null}, runMark(r.waiting_quota ? "waiting_quota" : r.status),
        h("span", {class: "side-name"}, h("span", {class: "side-line", dir: "auto"}, name),
          h("span", {class: "side-line side-sub"}, [name === r.workflow_name ? "" : r.workflow_name, fmtTime(r.created)].filter(Boolean).join(" · ")))))];
  }));
}

// pollActivity (live.js) gives what works now: a run that started, went on or ended draws the list again.
function sideActivity(runs) {
  const key = runs.map((r) => r.id + r.status).join();
  if (key !== side.activityKey && side.tab === "runs") sideRuns();
  side.activityKey = key;
}

// --- Setup: its parts, each with a short state ----------------------------------------------------------------------
const SETUP_ICONS = {accounts: ["mine", "cobalt"], models: ["chip", "cobalt"], workflows: ["order", "cobalt"], connections: ["plug", "teal"],
  plugins: ["puzzle", "violet"], skills: ["skill", "rose"], hooks: ["hook", "olive"], tools: ["wrench", "slate"], background: ["clock", "slate"], keys: ["key", "slate"]};
const kindTile = (part) => h("span", {class: "kind-tile hue-" + SETUP_ICONS[part][1]}, icon(SETUP_ICONS[part][0]));

function sideSetup() {
  const row = (hash, mark, name, part) => sideRow(mark, name, {href: "#" + hash, "data-side-part": part, "aria-current": state.hash === hash || !part && state.hash === "setup/add" ? "page" : null,
    onclick: (e) => setupOpen(e, hash)}, h("span", {class: "side-state"}));
  fill($("#side-setup"), h("ul", {class: "side-list"}, h("li", {}, row("setup", h("span", {class: "kind-tile"}, icon("other")), S("tab_setup"), ""))),
  SETUP_GROUPS.map(([group, ids]) => [h("h3", {class: "side-label"}, S(group)),
    h("ul", {class: "side-list"}, ids.map((id) => h("li", {}, row("setup/" + id, kindTile(id), S(SETUP_PARTS[id]), id))))]));
  Object.keys(setupStates).forEach(sideSetupState);
}

function sideSetupState(part) {
  const el = $(`#side-setup [data-side-part="${part}"] .side-state`), {text, warn, short} = setupStates[part];
  if (!el) return;
  fill(el, warn ? h("span", {class: "warn-dot", "aria-hidden": "true"}) : null, h("span", {"aria-hidden": "true"}, short), h("span", {class: "visually-hidden"}, text));
  el.title = text;
}
