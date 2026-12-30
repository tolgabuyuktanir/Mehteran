// The agents that work on one reply, as a small graph: the Mehterbaşı on top, its tasks in layers below (a task goes
// one layer under the deepest task it needs). Inline SVG made with createElementNS, no HTML strings; the page's
// Content-Security-Policy allows no style attributes, so sizes go through the CSSOM. chat.js calls agentGraph().
"use strict";

const AG_SVG = "http://www.w3.org/2000/svg";
// The sizes in viewBox units: a node, the lead's node, the gaps, the most nodes in one row.
const AG = {w: 150, h: 48, leadW: 184, gx: 16, gy: 40, rowGap: 16, pad: 8, perRow: 5, dip: 18};
const AG_MARKS = {ok: "✓", failed: "✕", skipped: "–", stopped: "■"};
let agSeq = 0;  // more than one graph on a page: each needs its own marker id

function agSvg(tag, attrs, ...children) {
  const el = document.createElementNS(AG_SVG, tag);
  for (const [key, value] of Object.entries(attrs || {})) if (value != null && value !== false) el.setAttribute(key, value);
  for (const child of children.flat(Infinity)) {
    if (child == null || child === false) continue;
    el.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
  }
  return el;
}

// SVG text cannot wrap or ellipsize, and the graph is not in the page yet to measure: cut by characters.
const agCut = (text, n) => { const c = [...String(text || "")]; return c.length > n ? c.slice(0, n - 1).join("") + "…" : c.join(""); };

// 'claude/opus@high' -> the tool 'claude' and the model 'opus'; the effort after '@' is left out.
function agWho(model) {
  const [tool, ...rest] = String(model || "").split("@")[0].split("/");
  return {tool: tool || S("chat_model_unknown"), model: rest.join("/")};
}
const agSpoken = (who) => (who.model ? `${who.tool} ${who.model}` : who.tool);
const AG_STATES = new Set(["running", "ok", "failed", "skipped", "stopped", "waiting", "planned"]);
const agState = (status) => S("graph_state_" + (AG_STATES.has(status) ? status : "waiting"));

// The tool in bold and its model after it, muted, while both fit on the line.
function agNameLine(who, x, y, max) {
  const tool = agCut(who.tool, max);
  const room = max - [...tool].length - 1;
  return agSvg("text", {class: "ag-name", x, y}, tool,
    who.model && room >= 4 ? agSvg("tspan", {class: "ag-model"}, " " + agCut(who.model, room)) : null);
}

// The state's mark at the node's top end: a dot for running (it pulses while live), a ring for waiting, else a sign.
function agMark(status, x, y) {
  if (status === "running") return agSvg("g", {class: "ag-mark"}, agSvg("circle", {class: "ag-ring", cx: x, cy: y, r: 4}),
    agSvg("circle", {class: "ag-dot", cx: x, cy: y, r: 4}));
  if (status === "waiting") return agSvg("circle", {class: "ag-mark ag-wait", cx: x, cy: y, r: 3.5});
  return AG_MARKS[status] ? agSvg("text", {class: "ag-mark", x, y: y + 4}, AG_MARKS[status]) : null;
}

function agNode(p, {cls, status, first, second, tip}) {
  return agSvg("g", {class: `ag-node ${cls} s-${status}`, transform: `translate(${p.x} ${p.y})`},
    agSvg("title", {}, tip),
    agSvg("rect", {class: "ag-box", width: p.w, height: AG.h, rx: 7}),
    first, agSvg("text", {class: "ag-title", x: 12, y: 37}, second),
    agMark(status, p.w - 14, 16));
}

// From the bottom of one node to the top of a node below; to a node on the same row or above, a dip under both.
function agEdge(a, b, cls, marker) {
  const ax = a.x + a.w / 2, bx = b.x + b.w / 2;
  let d;
  if (b.y > a.y + AG.h) {
    const y1 = a.y + AG.h, y2 = b.y - 1, m = (y2 - y1) / 2;
    d = `M${ax} ${y1} C${ax} ${y1 + m} ${bx} ${y2 - m} ${bx} ${y2}`;
  } else {
    const y1 = a.y + AG.h, y2 = b.y + AG.h + 1, low = Math.max(y1, y2) + AG.dip;
    d = `M${ax} ${y1} C${ax} ${low} ${bx} ${low} ${bx} ${y2}`;
  }
  return agSvg("path", {class: "ag-edge " + cls, d, "marker-end": `url(#${marker})`});
}

// lead: {model, status}; tasks: [{id, model, title, status, needs, continues}]; live: the reply still runs (the
// running dots pulse). Returns a <figure>: the picture for the eye, its words for a screen reader.
function agentGraph(lead, tasks, {live} = {}) {
  tasks = tasks || [];
  const byId = new Map(tasks.map((t) => [String(t.id), t]));
  const titleOf = (id) => { const t = byId.get(String(id)); return t ? t.title || "#" + t.id : ""; };

  // The layers: a need that is not in the list is left out, a cycle is broken where it closes.
  const depth = new Map();
  const depthOf = (t, seen) => {
    const key = String(t.id);
    if (depth.has(key)) return depth.get(key);
    if (seen.has(key)) return 0;
    seen.add(key);
    const needs = (t.needs || []).map((id) => byId.get(String(id))).filter(Boolean);
    const d = needs.length ? 1 + Math.max(...needs.map((n) => depthOf(n, seen))) : 0;
    depth.set(key, d);
    return d;
  };
  const layers = [];
  for (const t of tasks) (layers[depthOf(t, new Set())] ||= []).push(t);

  // A wide layer wraps after AG.perRow nodes; the rows of one layer stand closer than two layers.
  const rows = [];
  for (const layer of layers.filter(Boolean))
    for (let i = 0; i < layer.length; i += AG.perRow) rows.push({tasks: layer.slice(i, i + AG.perRow), gap: i ? AG.rowGap : AG.gy});
  const cols = Math.max(1, ...rows.map((r) => r.tasks.length));
  const width = Math.max(cols * AG.w + (cols - 1) * AG.gx, AG.leadW) + 2 * AG.pad;

  const leadPos = {x: (width - AG.leadW) / 2, y: AG.pad, w: AG.leadW};
  const pos = new Map();
  let y = AG.pad + AG.h;
  for (const row of rows) {
    y += row.gap;
    const rowW = row.tasks.length * AG.w + (row.tasks.length - 1) * AG.gx;
    row.tasks.forEach((t, i) => pos.set(String(t.id), {x: (width - rowW) / 2 + i * (AG.w + AG.gx), y, w: AG.w}));
    y += AG.h;
  }

  // The edges: the lead to the first layer, each need, and the task it goes on with (dashed). A need that is also
  // the task it continues is drawn once, dashed.
  const marker = "ag-arrow-" + ++agSeq;
  const edges = [];
  let bottom = y;
  const link = (a, b, cls) => {
    if (!a || !b || a === b) return;
    if (b.y <= a.y + AG.h) bottom = Math.max(bottom, Math.max(a.y, b.y) + AG.h + AG.dip);
    edges.push(agEdge(a, b, cls, marker));
  };
  for (const t of tasks) {
    const p = pos.get(String(t.id)), goesOn = t.continues != null ? String(t.continues) : null;
    if (!depth.get(String(t.id))) link(leadPos, p, "lead");
    for (const id of t.needs || []) if (String(id) !== goesOn) link(pos.get(String(id)), p, "needs");
    if (goesOn) link(pos.get(goesOn), p, "continues");
  }
  const height = bottom + AG.pad;

  // The words: the lead, then every task with its state and what it waits for.
  const leadWho = agWho(lead && lead.model), leadStatus = (lead && lead.status) || "running";
  const lines = [S("graph_lead_line", {name: agSpoken(leadWho), state: agState(leadStatus)})];
  const nodes = [agNode(leadPos, {cls: "ag-lead", status: leadStatus,
    first: agSvg("text", {class: "ag-name ag-lead-name", x: 12, y: 20}, agCut(S("graph_lead"), 20)),
    second: agCut(agSpoken(leadWho), 24), tip: lines[0]})];
  for (const t of tasks) {
    const who = agWho(t.model), status = t.status || "waiting", title = t.title || "#" + t.id;
    const after = (t.needs || []).map(titleOf).filter(Boolean);
    const line = [S("graph_task_line", {name: agSpoken(who), title, state: agState(status)}),
      after.length ? S("graph_needs", {tasks: after.join(", ")}) : null,
      t.continues != null && titleOf(t.continues) ? S("graph_continues", {task: titleOf(t.continues)}) : null].filter(Boolean).join(" · ");
    lines.push(line);
    nodes.push(agNode(pos.get(String(t.id)), {cls: "ag-task", status, first: agNameLine(who, 12, 20, 17), second: agCut(title, 21), tip: line}));
  }

  const svg = agSvg("svg", {viewBox: `0 0 ${width} ${height}`, width, height, dir: "ltr", "aria-hidden": "true", focusable: "false"},
    agSvg("defs", {}, agSvg("marker", {id: marker, viewBox: "0 0 8 8", refX: 7, refY: 4, markerWidth: 7, markerHeight: 7, orient: "auto"},
      agSvg("path", {class: "ag-arrow", d: "M0 0 L8 4 L0 8 z"}))),
    agSvg("g", {class: "ag-edges"}, edges), agSvg("g", {class: "ag-nodes"}, nodes));
  svg.style.maxWidth = width + "px";  // a small team keeps its size; a wide one shrinks to the column

  return h("figure", {class: "agent-graph" + (live ? " live" : ""), role: "img", "aria-label": `${S("graph_team_title")}: ${lines.join(". ")}`},
    svg, h("ul", {class: "visually-hidden"}, lines.map((line) => h("li", {}, line))));
}
