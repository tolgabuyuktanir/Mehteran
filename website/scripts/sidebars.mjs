// docs/sidebar.json as the sidebars of Docusaurus: one for each section of the bar at the top (guide, technical, reference).
export const SECTIONS = ["guide", "technical", "reference"];
// The guide inside Mehteran shows all groups in one list, so their names begin with the section. Here the section is already chosen.
const short = (label, lang) => {
  const name = label.replace(/^(Technical|Teknik|Reference|Başvuru): /, "");
  return name[0].toLocaleUpperCase(lang) + name.slice(1);
};

export const sidebars = (groups, lang) => Object.fromEntries(SECTIONS.map((section) => [section, [
  ...(section === "guide" ? ["README"] : []),
  ...groups.filter((group) => group.section === section)
    .map((group) => ({type: "category", label: short(group.label[lang], lang), items: group.pages, collapsible: false})),
]]));
