// The order of the pages is in docs/sidebar.json: the guide inside Mehteran uses the same file.
import groups from "../docs/sidebar.json";
import {sidebars} from "./scripts/sidebars.mjs";

export default sidebars(groups, process.env.DOCUSAURUS_CURRENT_LOCALE === "tr" ? "tr" : "en");
