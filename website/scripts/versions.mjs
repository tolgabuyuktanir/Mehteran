// The documentation of older versions ("here" in older-versions.json). Docusaurus wants a copy of each one: this script takes it
// from the git tag of the version at every build, so that the repository keeps no copies. Without the tags: git fetch --tags.
import {execFileSync} from "node:child_process";
import {cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {dirname, join} from "node:path";
import {fileURLToPath} from "node:url";
import {sidebars} from "./sidebars.mjs";

const site = fileURLToPath(new URL("..", import.meta.url));
const TR = "i18n/tr/docusaurus-plugin-content-docs";
const git = (...args) => execFileSync("git", args, {cwd: join(site, ".."), maxBuffer: 2 ** 27});
const json = (path) => JSON.parse(readFileSync(join(site, path), "utf-8"));
const write = (path, value) => writeFileSync(join(site, path), JSON.stringify(value, null, 2));
const versions = json("older-versions.json").here;
const groups = json("../docs/sidebar.json");

for (const folder of ["versioned_docs", "versioned_sidebars", TR]) {
  rmSync(join(site, folder), {recursive: true, force: true});
  mkdirSync(join(site, folder), {recursive: true});
}
for (const version of versions) {
  // File by file, because `git archive` leaves the pictures out (.gitattributes). No page shows a video of the repository.
  const temp = mkdtempSync(join(tmpdir(), "mehteran-docs-"));
  for (const name of git("ls-tree", "-r", "--name-only", "-z", `v${version}`, "docs/en", "docs/tr", "docs/assets").toString().split("\0")) {
    if (!name || name.endsWith(".mp4")) continue;
    mkdirSync(dirname(join(temp, name)), {recursive: true});
    writeFileSync(join(temp, name), git("show", `v${version}:${name}`));
  }
  const english = join(site, "versioned_docs", `version-${version}`);
  for (const [lang, target] of [["en", english], ["tr", join(site, TR, `version-${version}`)]]) {
    cpSync(join(temp, "docs", lang), target, {recursive: true});
    cpSync(join(temp, "docs/assets"), join(target, "assets"), {recursive: true});
    for (const name of readdirSync(target, {recursive: true}).filter((name) => name.endsWith(".md"))) {
      const file = join(target, name);
      // The page about the book translation app, which is no longer part of Mehteran, and the links to it are left out.
      if (name.endsWith("book-translation.md")) { rmSync(file); continue; }
      writeFileSync(file, readFileSync(file, "utf-8")
        .replaceAll("](../../assets/", "](../assets/")  // the pictures are one folder nearer here
        .replace(/^- \[[^\]]+\]\([^)]*book-translation\.md\)\n/gm, "")
        .replace(/\[([^\]]+)\]\([^)]*book-translation\.md\)/g, "$1"));
    }
  }
  // The menu of today, without the pages that this version did not have.
  const had = groups.map((group) => ({...group, pages: group.pages.filter((page) => existsSync(join(english, `${page}.md`)))}))
    .filter((group) => group.pages.length);
  const [en, tr] = [sidebars(had, "en"), sidebars(had, "tr")];
  write(`versioned_sidebars/version-${version}-sidebars.json`, en);
  write(`${TR}/version-${version}.json`, Object.fromEntries(Object.entries(en).flatMap(([section, items]) => items.flatMap((item, i) =>
    (item.label ? [[`sidebar.${section}.category.${item.label}`, {message: tr[section][i].label}]] : [])))));
  rmSync(temp, {recursive: true});
}
write("versions.json", versions);
