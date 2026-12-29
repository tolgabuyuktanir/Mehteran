// The order of the pages is in docs/sidebar.json: the guide inside Mehteran uses the same file.
import groups from "../docs/sidebar.json";

const locale = process.env.DOCUSAURUS_CURRENT_LOCALE === "tr" ? "tr" : "en";

export default {
  docs: [
    "README",
    ...groups.map((group, i) => ({type: "category", label: group.label[locale], items: group.pages, collapsed: i > 0})),
  ],
};
