// The language of the site. ?lang=tr in a link wins; then the visitor's earlier choice; then the browser's language.
// Only the first page of a visit moves, and only from the English start page: a link to a page opens that page.
const KEY = "mehteran.site.lang";
const read = (store, key) => { try { return store.getItem(key); } catch { return null; } };
const write = (store, key, value) => { try { store.setItem(key, value); } catch { /* a private window */ } };

if (typeof window !== "undefined") {
  const here = document.documentElement.lang === "tr" ? "tr" : "en";
  const home = location.pathname.replace(/index\.html$/, "");
  const asked = new URLSearchParams(location.search).get("lang");
  const wanted = asked || (read(sessionStorage, KEY) ? here : read(localStorage, KEY) || (navigator.language.toLowerCase().startsWith("tr") ? "tr" : "en"));
  write(sessionStorage, KEY, "seen");
  if (here === "en" && home === "/Mehteran/" && wanted === "tr") location.replace(`${home}tr/${location.hash}`);
  else write(localStorage, KEY, here);
}
