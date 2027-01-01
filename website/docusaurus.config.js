// The website: https://tolgabuyuktanir.github.io/Mehteran/ (English) and .../tr/ (Turkish).
// The text of the documentation is in docs/en and docs/tr, outside this folder, so that GitHub and Mehteran show it too.
// The site loads nothing from other servers.
import {readFileSync} from "node:fs";
import {themes} from "prism-react-renderer";

const REPO = "https://github.com/tolgabuyuktanir/Mehteran";
// Docusaurus reads this file once for each language and says which one in this variable.
const locale = process.env.DOCUSAURUS_CURRENT_LOCALE === "tr" ? "tr" : "en";
const say = (en, tr) => (locale === "tr" ? tr : en);
// The site shows the documentation of main as the newest version, and the older versions of older-versions.json: "here" on the
// site (scripts/versions.mjs), "github" as links to the files at the tag. A release adds the version before it.
const VERSION = readFileSync(new URL("../mehteran/__init__.py", import.meta.url), "utf-8").match(/__version__ = "([^"]+)"/)[1];
const OLDER = JSON.parse(readFileSync(new URL("./older-versions.json", import.meta.url), "utf-8"));

export default {
  title: "Mehteran",
  tagline: say("Chat, projects and AI workflows on your own computer", "Kendi bilgisayarınızda sohbet, projeler ve yapay zekâ iş akışları"),
  favicon: "assets/icon.svg",
  url: "https://tolgabuyuktanir.github.io",
  baseUrl: "/Mehteran/",
  organizationName: "tolgabuyuktanir",
  projectName: "Mehteran",
  trailingSlash: true,
  onBrokenLinks: "throw",
  onBrokenAnchors: "throw",
  onDuplicateRoutes: "throw",
  future: {v4: true, faster: true},
  markdown: {
    format: "md",
    // GitHub needs the path in the repository for a picture with a size (<img>); the site serves it from its own folder.
    preprocessor: ({fileContent}) => fileContent.replaceAll('<img src="../../assets/', '<img src="/Mehteran/assets/'),
    hooks: {onBrokenMarkdownLinks: "throw", onBrokenMarkdownImages: "throw"},
  },
  i18n: {
    defaultLocale: "en",
    locales: ["en", "tr"],
    localeConfigs: {en: {label: "English", htmlLang: "en"}, tr: {label: "Türkçe", htmlLang: "tr"}},
  },
  presets: [["classic", {
    docs: {
      path: `../docs/${locale}`,
      sidebarPath: "./sidebars.js",
      editUrl: ({version, docPath}) => (version === "current" ? `${REPO}/edit/main/docs/${locale}/${docPath}` : undefined),
      showLastUpdateTime: true,
      lastVersion: "current",
      versions: {current: {label: `v${VERSION}`}, ...Object.fromEntries(OLDER.here.map((v) => [v, {label: `v${v}`}]))},
    },
    blog: false,
    theme: {customCss: ["./src/css/custom.css", "./src/css/docs.css", "./src/css/home.css"]},
  }]],
  themes: [["@easyops-cn/docusaurus-search-local", {
    indexBlog: false,
    indexPages: false,
    docsDir: `../docs/${locale}`,
    language: ["en", "tr"],
    hashed: true,
    highlightSearchTermsOnTargetPage: true,
    explicitSearchResultPath: true,
  }]],
  clientModules: ["./src/language.js"],
  themeConfig: {
    image: "assets/social.jpg",
    colorMode: {respectPrefersColorScheme: true},
    docs: {sidebar: {autoCollapseCategories: false}},
    tableOfContents: {minHeadingLevel: 2, maxHeadingLevel: 3},
    navbar: {
      title: "Mehteran",
      logo: {alt: "", src: "assets/icon.svg", width: 34, height: 34},
      items: [
        {type: "docSidebar", sidebarId: "guide", label: say("Guide", "Kılavuz"), position: "left"},
        {type: "docSidebar", sidebarId: "technical", label: say("How it works", "Nasıl çalışır?"), position: "left"},
        {type: "docSidebar", sidebarId: "reference", label: say("Reference", "Başvuru"), position: "left"},
        {to: "/#templates", label: say("Templates", "Şablonlar"), position: "left", activeBaseRegex: "^$"},
        {type: "docsVersionDropdown", position: "right", dropdownItemsAfter: [
          ...OLDER.github.map((v) => ({href: `${REPO}/blob/v${v}/docs/${locale}/README.md`, label: `v${v}`})),
          {href: `${REPO}/releases`, label: say("What changed", "Ne değişti?")},
        ]},
        {href: REPO, label: "GitHub", position: "right"},
        {type: "localeDropdown", position: "right"},
      ],
    },
    prism: {theme: themes.github, darkTheme: themes.vsDark, additionalLanguages: ["bash", "toml", "json"]},
  },
};
