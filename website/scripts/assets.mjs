// Copies docs/assets (the pictures and videos that the README uses too) to static/assets, which the site serves as /assets.
import {cpSync, rmSync} from "node:fs";
import {fileURLToPath} from "node:url";

const target = fileURLToPath(new URL("../static/assets", import.meta.url));
rmSync(target, {recursive: true, force: true});
cpSync(fileURLToPath(new URL("../../docs/assets", import.meta.url)), target, {recursive: true});
