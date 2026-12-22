// Draws, from the players in mehteran/ui/band.js, the band of an empty page (mehteran/ui/band.svg, band-dark.svg) and a
// picture of each player for the README and the guide (docs/assets/band/<player>.svg).
// Run it after a change to a player: node scripts/band_svg.js   (--check: only say whether the files are current)
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const UI = path.join(__dirname, "..", "mehteran", "ui"), DOCS = path.join(__dirname, "..", "docs", "assets", "band");
const LINES = JSON.parse(vm.runInNewContext(fs.readFileSync(path.join(UI, "band.js"), "utf8")
  + "\nJSON.stringify(Object.fromEntries(Object.entries(BAND).map(([name, parts]) => [name, pen(parts)])))", {}));
const COBALT = "#2151af", LIGHT = "#81aaf7";  // --accent of ui/base.css, on a light and on a dark page

// The players stand in a crescent around the Mehterbaşı: [player, turned to the left].
const ROW = [["tugcu"], ["sancaktar"], ["borucu"], ["zurnaci"], ["davulcu"], ["mehterbasi"], ["zilci"], ["nakkareci"], ["koscu"],
  ["zurnaci", true], ["cevgenci", true]];
const svg = (box, rest) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box}" fill="none" stroke-linecap="round" stroke-linejoin="round" ${rest}\n</svg>\n`;

function band(color) {
  const mid = (ROW.length - 1) / 2;
  const players = ROW.map(([name, turned], i) => {
    const x = i * 64 + 4, y = +(26 - 22 * ((i - mid) / mid) ** 2).toFixed(1);
    return `<path transform="translate(${turned ? x + 64 : x} ${y})${turned ? " scale(-1 1)" : ""} scale(.92)" d="${LINES[name]}"/>`;
  });
  return svg("0 0 712 104", `stroke="${color}" stroke-width="2.1">\n<path stroke-width="1.6" d="M8 71Q356 128 704 71"/>\n${players.join("\n")}`);
}
const one = (name) => svg("-1 -2 66 66", `stroke-width="2.1">\n<style>path{stroke:${COBALT}}@media(prefers-color-scheme:dark){path{stroke:${LIGHT}}}</style>\n<path d="${LINES[name]}"/>`);

let stale = false;
const files = [[path.join(UI, "band.svg"), band(COBALT)], [path.join(UI, "band-dark.svg"), band(LIGHT)],
  ...Object.keys(LINES).map((name) => [path.join(DOCS, name + ".svg"), one(name)])];
if (!process.argv.includes("--check")) fs.mkdirSync(DOCS, {recursive: true});
for (const [file, text] of files) {
  if (!process.argv.includes("--check")) fs.writeFileSync(file, text);
  else if (!fs.existsSync(file) || fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n") !== text) { stale = true; console.log(`${path.basename(file)} is not current: node scripts/band_svg.js`); }
}
process.exit(stale ? 1 : 0);
