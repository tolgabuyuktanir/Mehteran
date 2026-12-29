"use strict";

// Skills, plugins and connections from the chat (addons.py): the card under a reply that offers one or gives the draft of a skill, an
// install command that the user writes into the message field, and the window of a sign-in in the browser (mcp_signin.py).

// Opens what a card or a command names. body: {id}, {source} or {command}. done(): it is there now. Gives false when a command is none.
async function addonOpen(body, done) {
  const found = await api("POST", "/api/addon-look", body);
  if (found.plugin) pluginShow(found.plugin, done);
  else if (found.skills) skillPick(found.skills, done);
  else if (found.server) connectionDialog(null, done, found.server);
  else if (found.service) {
    const entry = (await api("GET", "/api/connections")).catalogue.find((e) => e.id === found.service);
    if (entry) connectionDialog(entry, done);
  } else return false;
  return true;
}

// The first words of an install command of a command-line tool; addons.command() reads the rest.
const ADDON_COMMAND = /^\s*(?:[$>]\s+)?(?:\/plugins?|\/mcp|claude|codex|agy|gemini|npx|bunx|pnpm)\s+\S/;

function chatAddonOffer(offer) {
  const main = h("div", {}), body = offer.id ? {id: offer.id} : {source: offer.source};
  const card = chatOfferCard("plug", S("addon_offer"), main);
  card.hidden = true;
  const ready = () => { fill(main.lastChild, h("p", {class: "small", role: "status"}, "✓ " + S("addon_ready"))); chatLoadList(); };
  api("POST", "/api/addon-card", body).then((found) => {
    const label = {plugin: S("addon_plugin"), skill: S("addon_skill"), connection: S("addon_connection")}[found.kind];
    const look = async (e) => {
      const button = e.currentTarget, text = button.textContent;
      button.textContent = S("plugin_looking");
      await act(button, () => addonOpen(body, ready));
      button.textContent = text;
    };
    fill(main, found.title ? h("p", {class: "chat-offer-title", dir: "auto"}, found.title) : null, h("div", {class: "row"}, h("span", {class: "chip"}, label)),
      found.service ? h("p", {class: "small"}, connectionText(found.service)) : found.description ? h("p", {class: "small", dir: "auto"}, found.description) : null,
      found.where ? h("p", {class: "mono small muted plugin-where", dir: "ltr"}, found.where) : null,
      h("div", {class: "row"}, found.installed ? h("span", {class: "small"}, "✓ " + S("addon_ready"))
        : h("button", {type: "button", class: "btn small primary", onclick: look}, S("skill_look"))));
    card.hidden = false;
    chatFollow();
  }).catch(() => card.remove());
  return card;
}

// The draft of a skill that a model wrote: the user reads it, changes it and saves it.
function chatSkillOffer(draft) {
  const row = h("div", {class: "row"}), same = (chat.skills || []).some((s) => s.name === draft.name && s.description === draft.description);
  const saved = () => fill(row, h("span", {class: "small", role: "status"}, "✓ " + S("skill_saved")));
  const open = async (e) => {
    const list = await act(e.currentTarget, () => api("GET", "/api/skills"));
    if (list) skillWrite(list.skills.find((s) => s.name === draft.name && s.own) || null, draft, () => { saved(); chatLoadList(); });
  };
  if (same) saved(); else fill(row, h("button", {type: "button", class: "btn small primary", onclick: open}, S("skill_draft_open")));
  return chatOfferCard("skill", S("skill_draft"), h("p", {class: "chat-offer-title mono", dir: "ltr"}, draft.name), h("p", {class: "small", dir: "auto"}, draft.description), row);
}

// A sign-in in the browser. body: what /api/signin takes. Gives what the sign-in made, or null when the user left the window.
async function connectionSignIn(name, body) {
  const flow = await api("POST", "/api/signin", body);
  const status = h("p", {class: "small", role: "status"});
  const dialog = projectDialog(S("signin_title", {name}), S("signin_open"), [h("p", {}, S("signin_about", {name})),
    h("p", {class: "mono small muted plugin-where", dir: "ltr"}, new URL(flow.url).origin), status], async () => {
    window.open(flow.url, "_blank", "noopener,noreferrer");
    status.textContent = S("signin_waiting");
    return false;
  });
  while (dialog.open && status.isConnected) {
    await new Promise((resolve) => setTimeout(resolve, 1000));
    const now = await api("GET", `/api/signin/${flow.id}`).catch(() => ({state: "waiting"}));  // Mehteran is asked again
    if (now.state === "done") return now.result;
    if (now.state === "failed") throw new Error(now.error);
  }
  api("DELETE", `/api/signin/${flow.id}`, {}).catch(() => {});
  return null;
}
