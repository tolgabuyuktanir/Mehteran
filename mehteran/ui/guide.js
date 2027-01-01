// The user guide: the pages of docs/en or docs/tr (GET /api/docs) in the reader dialog, with the contents, a search and
// links between the pages. The website shows the same files. It works without an internet connection.
"use strict";

const REPO_URL = "https://github.com/tolgabuyuktanir/Mehteran";
// An address on the website, in the language of the interface (the website has English and Turkish).
const siteUrl = (path, lang = document.documentElement.lang) =>
  `https://tolgabuyuktanir.github.io/Mehteran/${lang === "tr" ? "tr/" : ""}${path || ""}`;

const GUIDE_LINK = "https://guide.invalid/";  // a link to another page while markdown.js renders; it keeps only web addresses
const GUIDE_FIGURE = "guide-figure:";  // the place of a figure while markdown.js renders
const guide = {lang: "", groups: [], pages: new Map(), page: "", words: []};

const guideFold = (text) => text.toLocaleLowerCase(guide.lang).normalize("NFD").replace(/\p{M}/gu, "").replace(/ı/g, "i");
// The name of a heading in an address, as GitHub and the website make it.
const guideSlug = (text) => text.toLowerCase().replace(/[^\p{L}\p{M}\p{N}_\s-]/gu, "").trim().replace(/\s/g, "-");

async function openDocs(page = "README") {
  readerOpen(S("footer_docs"), true);
  const seq = reader.seq;
  try {
    const data = await api("GET", "/api/docs");
    if (seq !== reader.seq) return;
    guide.lang = data.lang;
    guide.groups = data.groups;
    guide.pages = new Map([data.home, ...data.groups.flatMap((group) => group.pages)].map((p) => [p.id, p]));
    const search = h("input", {type: "search", id: "guide-search", placeholder: S("guide_search"), "aria-label": S("guide_search"), autocomplete: "off",
      oninput: (e) => { guide.words = guideFold(e.currentTarget.value.trim()).split(/\s+/).filter(Boolean); guideContents(); }});
    const wide = matchMedia("(min-width: 761px)").matches;
    fill($("#reader-body"), h("div", {class: "guide"},
      h("details", {class: "guide-side", open: wide}, h("summary", {}, S("guide_contents")), search, h("nav", {id: "guide-nav", "aria-label": S("guide_contents")})),
      h("div", {class: "guide-page", id: "guide-page", tabindex: "-1"})));
    guide.words = [];
    showGuidePage(guide.pages.has(page) ? page : "README");
  } catch (err) {
    if (seq === reader.seq) fill($("#reader-body"), h("div", {class: "notice bad reader-pane"}, err.message));
  }
}

// The contents, or the pages that hold every word of the search with the place of the first word.
function guideContents() {
  const entry = (p, note) => h("button", {type: "button", class: "guide-link", "aria-current": p.id === guide.page ? "page" : null,
    onclick: () => showGuidePage(p.id)}, p.title, note ? h("small", {}, note) : null);
  const nav = $("#guide-nav");
  if (!guide.words.length) {
    fill(nav, entry(guide.pages.get("README")), guide.groups.map((group) => h("section", {}, h("h4", {}, group.label), group.pages.map((p) => entry(p)))));
    return;
  }
  const found = [...guide.pages.values()].filter((p) => { const text = guideFold(p.text); return guide.words.every((word) => text.includes(word)); });
  const inTitle = (p) => guide.words.every((word) => guideFold(p.title).includes(word));
  found.sort((a, b) => inTitle(b) - inTitle(a));
  const place = (p) => {
    const line = p.text.split("\n").find((l) => !l.startsWith("#") && guideFold(l).includes(guide.words[0])) || "";
    const plain = line.replace(/\]\([^)]*\)|[*`[\]|>]/g, "").trim(), at = Math.max(0, guideFold(plain).indexOf(guide.words[0]) - 30);
    return (at ? "…" : "") + plain.slice(at, at + 90) + (plain.length > at + 90 ? "…" : "");
  };
  fill(nav, found.length ? found.map((p) => entry(p, place(p))) : h("p", {class: "muted small", role: "status"}, S("guide_none")));
}

function showGuidePage(id, anchor) {
  const p = guide.pages.get(id), box = $("#guide-page");
  guide.page = id;
  // Links to other pages become guide.invalid addresses. The figures are drawn below; the other pictures are on the website only.
  const figures = [];
  const text = p.text.replace(/^!\[(.*)\]\([./]+\/assets\/figures\/([a-z-]+\.svg)\)\n\*(.*)\*$/gm,
    (all, alt, file, caption) => `${GUIDE_FIGURE}${figures.push({alt, file, caption}) - 1}`)
    .replace(/^\[?!\[.*(?:\n\*.*\*$)?/gm, "")
    .replace(/\]\(([\w./-]+\.md)?(#[^)\s]+)?\)/g, (all, file, hash) => {
      const target = file ? new URL(file, GUIDE_LINK + id).pathname.slice(1).replace(/\.md$/, "") : id;
      return `](${GUIDE_LINK}${target}${hash || ""})`;
    });
  const page = Markdown.render(text);
  page.classList.add("docs-page");
  page.querySelectorAll("p").forEach((el) => {
    const figure = el.textContent.startsWith(GUIDE_FIGURE) && figures[Number(el.textContent.slice(GUIDE_FIGURE.length))];
    if (figure) el.replaceWith(h("figure", {class: "guide-figure"}, h("div", {tabindex: "0", role: "group", "aria-label": figure.caption},
      h("img", {src: `/figures/${figure.file}`, alt: figure.alt, width: "760"})), h("figcaption", {}, figure.caption)));
  });
  page.querySelectorAll("td").forEach((cell) => {  // the players on the page of the band
    const [, player] = cell.textContent.match(/^<img src="[./]+\/assets\/band\/(\w+)\.svg"[^>]*>$/) || [];
    if (player in BAND) fill(cell, h("span", {class: "guide-player"}, musician(player)));
  });
  page.querySelectorAll("h1, h2, h3, h4").forEach((el) => { el.dataset.slug = guideSlug(el.textContent); });
  page.querySelectorAll(`a[href^="${GUIDE_LINK}"]`).forEach((a) => {
    const url = new URL(a.href), target = url.pathname.slice(1), hash = decodeURIComponent(url.hash.slice(1));
    a.replaceWith(h("button", {type: "button", class: "linkish", onclick: () => showGuidePage(target, hash)}, ...a.childNodes));
  });
  const order = [...guide.pages.keys()], at = order.indexOf(id);
  const step = (to, label) => (to ? h("button", {type: "button", class: "btn", onclick: () => showGuidePage(to)}, label(guide.pages.get(to).title)) : h("span", {}));
  fill(box, page, h("div", {class: "guide-steps"}, step(order[at - 1], (title) => "← " + title), step(order[at + 1], (title) => title + " →")));
  fill($("#reader-tools"), h("button", {type: "button", class: "btn", onclick: () => { $("#reader").close(); chatAskGuide(); }}, S("guide_ask")), h("a", {class: "btn", href: siteUrl(id === "README" ? "docs/" : `docs/${id}/`, guide.lang), target: "_blank", rel: "noopener noreferrer"},
    S("guide_web") + " ↗"));
  guideContents();
  const side = document.querySelector(".guide-side");
  if (matchMedia("(max-width: 760px)").matches) side.open = false;
  else $("#guide-nav [aria-current]")?.scrollIntoView({block: "nearest"});
  const goal = anchor ? [...page.querySelectorAll("[data-slug]")].find((el) => el.dataset.slug === anchor)
    : guide.words.length ? [...page.querySelectorAll("p, li, td, h2, h3")].find((el) => guideFold(el.textContent).includes(guide.words[0])) : null;
  if (goal) goal.scrollIntoView({block: "start"});
  else box.scrollTop = 0;
}
