// The mehter band: the picture of each step. Mehteran conducts, so every kind of work has its player, and the player's
// own part in the band says what the step does (the zurna carries the melody, the cymbals bring two halves together).
// Each player is one line in the hand of the mark (icon.svg), as if the pen never left the paper: robe, cap, face,
// moustache and instrument in one stroke. The line takes the colour of the text (style.css .musician: cobalt).
// Loaded before app.js, editor.js and canvas.js call it; it uses app.js's helpers (S, h) when its functions run.
// ui/band.svg, ui/band-dark.svg and docs/assets/band/*.svg are drawn from this file: node scripts/band_svg.js
"use strict";

const BAND = (() => {
  // x, y, x, y, ...; "!" after a point makes it a corner
  const p = (...n) => { const out = []; for (let i = 0; i < n.length; i++) { if (n[i] === "!") out[out.length - 1][2] = 1; else out.push([n[i], n[++i]]); } return out; };
  // a circle from an angle (degrees), so many turns (below 0: the other way); oval: a tilted one
  const ring = (x, y, r, from, turns) => Array.from({length: Math.abs(turns) * 8 + 1}, (_, i) => {
    const t = (from + turns * 45 * i) * Math.PI / 180;
    return [x + r * Math.cos(t), y + r * Math.sin(t)];
  });
  const oval = (x, y, rx, ry, tilt, from, turns) => ring(0, 0, 1, from, turns).map(([a, b]) => {
    const t = tilt * Math.PI / 180;
    return [x + a * rx * Math.cos(t) - b * ry * Math.sin(t), y + a * rx * Math.sin(t) + b * ry * Math.cos(t)];
  });
  // what the players share, at the middle (c) of the head: neck, cheek, cap and band; chin and moustache; the left of the robe
  const cap = (c) => p(c - 3.6, 35, c - 5.6, 30.6, c - 6.4, 24, c - 7.6, 19.6, "!", c - 5.8, 9, c - 3.6, 3.8, c + .4, 1.8, c + 4, 4, c + 5.8, 9, c + 7.6, 19.6, "!", c, 17.8, c - 7.6, 19.6, "!", c - 6.8, 15, "!", c, 13.2, c + 6.8, 15, "!", c + 7.4, 19, c + 6.4, 23.6);
  const chin = (c) => p(c + 5.8, 29, c + 3.6, 33.2, c, 34.6, c - 3.6, 33.2, c - 5.8, 29, c - 9, 24.4, "!", c - 6.4, 28.4, c - 3, 28.8, c, 26, c + 3, 28.8, c + 6.4, 28.4, c + 9, 24.4, "!", c + 5.6, 30.6, c + 3.6, 35);
  const robe = (c) => p(c - 14, 60, c - 11.5, 47, c - 8.5, 39);
  const crescent = (x, y) => p(x, y, "!", x - 6, y - 3.6, x - 6.6, y - 9.5, "!", x - 3.6, y - 5, x, y - 3.8, x + 3.6, y - 5, x + 6.6, y - 9.5, "!", x + 6, y - 3.6, x, y, "!");
  const blower = p(24.4, 25, 20.4, 25.4, 17, 28.6, 12.6, 26, "!", 16, 30.4, 21.4, 29.6, 25, 27, "!");  // the moustache of a player seen from the side
  const hem = (x) => p(x, 61, "!", 32, 60.4, "!", 29.2, 50, "!", 32, 60.4, "!", 18, 61.2, 4, 60);
  // The players on a 64x64 grid: the points that the pen passes, in its order.
  return {
    mehterbasi: [p(8, 60, 11.5, 48, 16, 39.4, 22.4, 35, 20.2, 30.6, 19.6, 23, 14, 20, 13, 13, 18, 8, 24.5, 7, "!", 24.6, 2.8, 31, .8, "!", 28.6, 4, 28, 7, "!", 35, 8.5, 39, 14, 36.5, 20, 26, 22.4, 15, 20.4, "!", 21, 13, 37.6, 11.4, "!", 38.6, 16, 35, 20.6, 32.4, 23.6),
      chin(26), p(35.5, 39, 41, 47, 50.4, 40, "!"), crescent(50.4, 12), p(50.4, 61, "!", 43, 60.4, "!", 40.4, 51.5, "!", 26, 53.5, 10.6, 51.5, "!", 12, 47, "!", 26.4, 48.8, 39.4, 47, "!", 26.6, 48.8, "!", 26.6, 39, "!", 26.6, 60)],
    zurnaci: [robe(18), cap(18), blower, p(45, 16.6, 50.4, 11.6, 52.4, 4, "!", 57.6, 11, 61, 19.6, "!", 54.4, 18.8, 47, 21, 27, 30.6, "!", 23.4, 33.6, 21.6, 35.4, 27, 39, 34.6, 43.4, 38, 34, 39.2, 22, 42.6, 21, 42.6, 26, 40, 38, 36, 48.8, 28.8, 47.4, "!", 32, 60, "!", 18, 61.2, 4, 60)],
    borucu: [robe(18), cap(18), blower, p(47, 26, 54.4, 22.6, 58.6, 13, "!", 60.4, 28, 58.6, 42, "!", 54.4, 33, 47, 30.2, 42, 30.6, 43, 38, 37, 41.4, 31.4, 38, 32, 30.8, 26.4, 30.6, "!", 23.4, 33.6, 21.6, 35.4, 27, 39.4, 32, 49, 37.6, 43, 40.4, 45.4, 35, 54, 29.6, 50, "!", 32, 60, "!", 18, 61.2, 4, 60)],
    davulcu: [p(31, 60, "!", 18, 61.2, 8, 60, "!"), robe(22), cap(22), chin(22), p(31, 39, 38, 40, 46, 30, "!", 52.4, 17, "!"), ring(54.6, 12.4, 4.8, 115, 1), p(52.4, 17, "!", 46, 30, "!", 47, 34, 43.4, 39.4, "!"), ring(36, 48.4, 12, -48, 1), ring(36, 48.4, 7.6, -48, 1)],
    nakkareci: [p(20, 50.2, "!", 7, 35, "!", 9, 41, 23, 39.4), cap(32), chin(32), p(41, 39.4, 55, 41, 57, 35, "!", 44, 50.2, "!", 34.4, 50.2, "!", 37, 58.4, 44.4, 62, 52, 58.4, 54.4, 50.2, "!", 32, 50.8, 9.6, 50.2, "!", 12, 58.4, 19.6, 62, 27, 58.4, 29.6, 50.2, "!")],
    zilci: [oval(9, 30, 4.6, 12.4, -14, 20, 1), p(13.6, 34, "!", 14, 45, 23, 39.4), cap(32), chin(32), p(41, 39.4, 50, 45, 50.4, 34, "!"), oval(55, 30, 4.6, 12.4, 14, 160, -1), p(50.4, 34, "!", 53, 47, 49, 51.6, 42.4, 48, "!", 46, 60, "!", 32, 61.4, 18, 60, "!", 21.6, 48, "!", 15, 51.6, 11, 47, 11.6, 42)],
    koscu: [p(23, 39.4), cap(32), chin(32), p(41, 39, 50.4, 38, 51, 29, "!", 54, 17.4, "!"), ring(55.4, 12.6, 4.8, 110, 1), p(54, 17.4, "!", 51, 29, "!", 51.4, 43.4, "!", 60, 44.6, "!", 46, 48.4, 32, 49.2, 18, 48.4, 4, 44.6, "!", 8, 55, 18, 61, 32, 62.6, 46, 61, 56, 55, 60, 44.6, "!", 32, 42.4, 4, 44.6, "!", 12.6, 43.4, "!", 13, 29, "!", 10, 17.4, "!"), ring(8.6, 12.6, 4.8, 70, -1), p(10, 17.4, "!", 13, 29, "!", 13.6, 38, 23, 39.4)],
    cevgenci: [robe(17), cap(17), chin(17), p(26, 39, 33, 48, 44.4, 43, "!"), crescent(44.4, 12), p(44.4, 19.6, "!", 37, 19, 32.4, 12, "!", 31.6, 21), ring(32, 24.6, 3, -80, 1), p(37, 23, 44.4, 24, 51.6, 23, 57, 21.4), ring(57.4, 24.4, 3.2, -100, 1), p(56.4, 12, "!", 51.6, 19, 44.4, 19.6, "!"), hem(44.4)],
    sancaktar: [robe(18), cap(18), chin(18), p(27, 39, 32, 48, 38.6, 43, "!"), crescent(38.6, 11.4), p(46, 9.6, 53, 13.4, 61.4, 11.4, "!", 57, 20.4, 61.4, 30, "!", 53, 31.4, 46, 28.4, 38.6, 30.4, "!"), hem(38.6)],
    tugcu: [robe(18), cap(18), chin(18), p(27, 39, 32, 51, 43.6, 49.6, "!", 43.6, 10, "!"), ring(43.6, 6, 4, 90, 1), p(43.6, 10, "!", 37, 13, 35.4, 24, 31.6, 39.4, "!", 37, 36, "!", 39.4, 42.4, "!", 43.6, 37, "!", 47.8, 42.4, "!", 50.2, 36, "!", 55.6, 39.4, "!", 51.8, 24, 50.2, 13, 43.6, 10, "!"), hem(43.6)],
  };
})();

// One smooth line through the points (Catmull-Rom as Bézier curves), as an SVG path.
function pen(parts) {
  const q = [];
  for (const at of parts.flat()) {  // a place named twice (the end of one part, the start of the next) is one point
    const last = q[q.length - 1];
    if (last && Math.hypot(at[0] - last[0], at[1] - last[1]) < .4) last[2] = last[2] || at[2]; else q.push([...at]);
  }
  const f = (n) => +n.toFixed(1);
  // the handle of the point at, along from → to
  const handle = (from, to, at, by) => { const l = Math.hypot(to[0] - from[0], to[1] - from[1]) || 1; return at.slice(0, 2).map((v, k) => f(v + by * (to[k] - from[k]) / l)); };
  let d = `M${f(q[0][0])} ${f(q[0][1])}`;
  for (let i = 0; i < q.length - 1; i++) {
    const b = q[i], c = q[i + 1], third = Math.hypot(c[0] - b[0], c[1] - b[1]) / 3;
    d += `C${handle(b[2] || !i ? b : q[i - 1], c, b, third).join(" ")} ${handle(b, c[2] || !q[i + 2] ? c : q[i + 2], c, -third).join(" ")} ${f(c[0])} ${f(c[1])}`;
  }
  return d;
}

// The player of each kind of step.
const PLAYERS = {"document.extract": "sancaktar", "ai.cli": "zurnaci", "ai.map": "davulcu", "ai.refine": "nakkareci",
  "expense.validate": "nakkareci", "code.python": "nakkareci", "ai.agent": "tugcu", "text.merge": "zilci", "condition": "cevgenci",
  "approval": "mehterbasi", "document.export": "borucu", "share.x": "borucu", "image.generate": "koscu",
  "video.make": "koscu", "video.generate": "koscu", "video.series": "koscu", "video.preview": "koscu", "video.check": "koscu"};

// The logo and the chat's waiting indicator use the same crescent and player positions.
const BAND_BOX = "0 0 712 104";
const BAND_CRESCENT = "M8 71Q356 128 704 71";
const BAND_FORMATION = [
  ["tugcu"], ["sancaktar"], ["borucu"], ["zurnaci"], ["davulcu"], ["mehterbasi"], ["zilci"], ["nakkareci"], ["koscu"],
  ["zurnaci", true], ["cevgenci", true],
].map(([name, turned], i, row) => {
  const mid = (row.length - 1) / 2;
  const x = i * 64 + 4, y = +(26 - 22 * ((i - mid) / mid) ** 2).toFixed(1);
  return {name, transform: `translate(${turned ? x + 64 : x} ${y})${turned ? " scale(-1 1)" : ""} scale(.92)`};
});

function bandElement(tag, attrs) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
  return el;
}

function drawMusician(target, name, playing = false) {
  const parts = BAND[name];
  if (name === "davulcu" && playing) {
    const [hem, robe, cap, face, upper, head, lower, ...drum] = parts;
    // Split the original stroke at the hand, where the mallet pivots.
    target.append(
      bandElement("path", {d: pen([hem, robe, cap, face, upper.slice(0, -1), lower.slice(1), ...drum])}),
      bandElement("path", {class: "chat-march-mallet", d: pen([upper.slice(-2), head, lower.slice(0, 2)])}));
  } else {
    target.append(bandElement("path", {d: pen(parts)}));
  }
}

function musician(name) {
  const svg = bandElement("svg", {viewBox: "0 0 64 64", class: "musician", "aria-hidden": "true", focusable: "false"});
  drawMusician(svg, name);
  return svg;
}

const pick = (list) => list[Math.floor(Math.random() * list.length)];

// The kös player: each mallet turns at its hand and comes down on the head of the drum (style.css chat-kos-strike).
function kettleDrummer() {
  const svg = bandElement("svg", {viewBox: "0 0 80 68", class: "musician chat-think chat-koscu", "aria-hidden": "true", focusable: "false"});
  const player = bandElement("g", {transform: "translate(8 2)"});
  const [neck, cap, face, rightArm, rightHead, drum, leftHead, leftArm] = BAND.koscu;
  player.append(
    bandElement("path", {d: pen([neck, cap, face, rightArm.slice(0, -1), drum.slice(2, -1), leftArm.slice(1)])}),
    bandElement("path", {class: "chat-koscu-right", d: pen([rightArm.slice(-2), rightHead, drum.slice(0, 2)])}),
    bandElement("path", {class: "chat-koscu-left", d: pen([drum.slice(-2), leftHead, leftArm.slice(0, 2)])}));
  svg.append(player);
  return svg;
}

// One player that plays alone: kind is its class in style.css (chat-think-<kind>).
function soloPlayer(name, kind, extra = []) {
  const svg = bandElement("svg", {viewBox: "0 0 64 64", class: `musician chat-think chat-think-${kind}`, "aria-hidden": "true", focusable: "false"});
  const player = bandElement("g", {class: "chat-think-player"});
  drawMusician(player, name, true);
  svg.append(player, ...extra);
  return svg;
}

// A short file of players that steps in place, the Mehterbaşı in front.
function smallColumn(names) {
  const svg = bandElement("svg", {viewBox: `0 0 ${(names.length - 1) * 40 + 64} 64`, class: "musician chat-think chat-think-column", "aria-hidden": "true", focusable: "false"});
  names.forEach((name, i) => {  // the first name is in front: on the right, where the players face
    const place = bandElement("g", {transform: `translate(${(names.length - 1 - i) * 40} 0)`});
    const player = bandElement("g", {class: "chat-think-player"});
    player.style.setProperty("--i", i);
    drawMusician(player, name, true);
    place.append(player);
    svg.append(place);
  });
  return svg;
}

// What plays while the stream pauses (a tool works, the model thinks): one of these, chosen at random for each reply.
// chat.js sets "playing" on it only while nothing new is written.
const THINKING = [
  kettleDrummer,
  () => soloPlayer("davulcu", "davul"),
  () => soloPlayer("zilci", "zil", [bandElement("path", {class: "chat-think-spark", d: "M7 14l-2-6M2 19l-2-2M57 14l2-6M62 19l2-2"})]),
  () => soloPlayer("mehterbasi", "cue"),
  () => smallColumn(["mehterbasi", "zurnaci", "davulcu"]),
];
const bandThinking = () => pick(THINKING)();

// The band while the first words of a reply are awaited (style.css), in one of two ways chosen at random:
// - column: the whole band marches in one file, the Mehterbaşı in front. Each player steps in turn from the front to the
//   back, and every few steps the file turns and turns back, as the mehter does.
// - crescent: the band as in the logo. The crescent is drawn, the players come in one by one, then a beat runs along the row.
// In both, each beat of the davul sends a ring from its drum. --i: the player's place, counted from the front.
const BAND_COLUMN = ["mehterbasi", "sancaktar", "tugcu", "cevgenci", "zurnaci", "zurnaci", "borucu", "davulcu", "zilci", "nakkareci", "koscu"];
const COLUMN_STEP = 46;

function marchingBand(way = pick(["column", "crescent"])) {
  const column = way === "column";
  const width = (BAND_COLUMN.length - 1) * COLUMN_STEP + 64;
  const svg = bandElement("svg", {viewBox: column ? `0 -6 ${width} 74` : BAND_BOX, class: `chat-march ${way}`, "aria-hidden": "true", focusable: "false"});
  svg.append(column ? bandElement("path", {class: "chat-march-ground", d: `M0 63H${width}`})
    : bandElement("path", {class: "chat-march-crescent", d: BAND_CRESCENT}));
  const places = column ? BAND_COLUMN.map((name, i) => ({name, transform: `translate(${(BAND_COLUMN.length - 1 - i) * COLUMN_STEP} 0)`}))
    : BAND_FORMATION;
  places.forEach(({name, transform}, i) => {
    const position = bandElement("g", {transform});
    const enter = bandElement("g", {class: "chat-march-enter"});
    const player = bandElement("g", {class: "chat-march-player", "data-player": name});
    for (const el of [enter, player]) el.style.setProperty("--i", i);
    if (name === "davulcu") player.append(bandElement("circle", {class: "chat-march-boom", cx: 36, cy: 48.4, r: 13}));
    drawMusician(player, name, true);
    enter.append(player);
    position.append(enter);
    svg.append(position);
  });
  return svg;
}

// The picture of a step: its player; a type this page does not know keeps a question mark.
const playerTile = (type) => h("span", {class: "node-glyph" + (PLAYERS[type] ? " player" : ""), title: playerLine(type) || null, "aria-hidden": "true"},
  PLAYERS[type] ? musician(PLAYERS[type]) : "?");
// The same as a button, where a click has no other meaning: it opens the page of the band in the user guide (guide.js).
const bandButton = (picture, name) => h("button", {type: "button", class: "band-open", title: `${name}\n${S("band_open")}`, "aria-label": `${name}. ${S("band_open")}`,
  onclick: () => openDocs("reference/the-band")}, picture);
const playerButton = (type) => (PLAYERS[type] ? bandButton(playerTile(type), playerLine(type)) : playerTile(type));
const playerLine = (type) => (PLAYERS[type] ? S("player_" + PLAYERS[type]) : "");  // "Zurnacı: carries the melody"

// The band calls when a reply is ready (chat.js): "düm tek düm" of the davul, and the zil clashes on the last düm. The
// sound is made here, there is no file. The user turns it off in the "+" menu of the chat.
const bandCallOn = () => recall("mehteran.chatSound") !== "0";
const bandCalled = new Map();  // conversation -> when it called last: the thread and the activity list can both see an end
let bandAudio = null;

// ctx: an AudioContext; at: when it starts (seconds of ctx). Returns when it ends.
function bandNotes(ctx, at) {
  const out = new GainNode(ctx, {gain: .5});
  out.connect(ctx.destination);
  // a short sound that falls away: level at once, then down to nothing in `length` seconds
  const fall = (when, loud, length) => {
    const level = new GainNode(ctx, {gain: 0});
    level.gain.setValueAtTime(0, when);
    level.gain.linearRampToValueAtTime(loud, when + .003);
    level.gain.exponentialRampToValueAtTime(.001, when + length);
    level.connect(out);
    return level;
  };
  const noise = (when, length, filters, loud, decay) => {
    const buffer = new AudioBuffer({length: Math.ceil(ctx.sampleRate * length), sampleRate: ctx.sampleRate});
    const data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const source = new AudioBufferSourceNode(ctx, {buffer});
    filters.reduce((node, options) => node.connect(new BiquadFilterNode(ctx, options)), source).connect(fall(when, loud, decay));
    source.start(when);
    source.stop(when + length);
  };
  // the davul: a falling tone (the skin) and a soft thud of noise (the mallet)
  const drum = (when, from, to, length, loud) => {
    const tone = new OscillatorNode(ctx, {frequency: from});
    tone.frequency.setValueAtTime(from, when);
    tone.frequency.exponentialRampToValueAtTime(to, when + length / 3);
    tone.connect(fall(when, loud, length));
    tone.start(when);
    tone.stop(when + length);
    noise(when, .06, [{type: "lowpass", frequency: from * 6}], loud * .5, .05);
  };
  // the zil: two bronze plates that meet: notes that are not in tune with each other, and a long bright hiss
  const zil = (when, length) => {
    for (const [frequency, gain] of [[2960, .05], [4170, .04], [5440, .035], [7380, .025]]) {
      const tone = new OscillatorNode(ctx, {type: "square", frequency});
      tone.connect(new BiquadFilterNode(ctx, {type: "highpass", frequency: 2500})).connect(fall(when, gain, length * .8));
      tone.start(when);
      tone.stop(when + length);
    }
    noise(when, length, [{type: "highpass", frequency: 4500}, {type: "peaking", frequency: 8000, gain: 6}], .3, length);
  };
  drum(at, 170, 60, .5, .6);  // düm
  drum(at + .22, 420, 250, .14, .28);  // tek
  drum(at + .44, 170, 60, .55, .65);  // düm, and the zil with it
  zil(at + .44, 1.3);
  return at + .44 + 1.3;
}

// A browser lets a page make a sound only after a click or a key: the first one opens the sound (chat.js).
function bandAudioOpen() {
  if (bandAudio || !bandCallOn() || !window.AudioContext) return;
  bandAudio = new AudioContext();
}

function bandCall(id) {
  const now = Date.now();
  if (id && now - (bandCalled.get(id) || 0) < 10000) return;
  if (id) bandCalled.set(id, now);
  if (!bandCallOn()) return;
  bandAudioOpen();
  if (!bandAudio) return;
  bandAudio.resume().then(() => bandNotes(bandAudio, bandAudio.currentTime + .03)).catch(() => { /* no sound on this computer */ });
}
