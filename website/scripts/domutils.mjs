// cheerio, css-select and renderkid ask for domutils 2 or 3, which have known security faults and get no fix, so
// package.json gives all of them version 4 ("overrides"). Version 4 no longer passes on these names; this adds them again.
// When cheerio itself uses domutils 4: remove this file, its call in package.json and the override.
import {readFileSync, writeFileSync} from "node:fs";

const file = new URL("../node_modules/domutils/dist/index.js", import.meta.url);
const names = `
export {hasChildren, isCDATA, isComment, isDocument, isTag, isText} from "domhandler";
export const findOneChild = (test, nodes) => nodes.find(test);
`;
const code = readFileSync(file, "utf8");
if (!code.includes(names)) writeFileSync(file, code + names);
