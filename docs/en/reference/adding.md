# Adding and finding

Connections, plugins, skills and hooks are added once, and every model that can use them does. This page says where Mehteran looks for them, in Setup and in a chat, and what happens before one is kept.

**In the architecture:** one of the ways in, and the Adapter ([the parts](architecture.md#the-parts)). **Code:** `mehteran/addons.py`, `mehteran/catalog.py`, `mehteran/registry.py`. **How to use it:** [The toolbox](../use/toolbox.md).

## Three ways to add something

| Way | What you do |
|---|---|
| The list in Setup | Open **Setup** → **Add**, choose or search, then press **Look inside** |
| Your own words in a chat | Ask for it. A card under the reply shows what the model found |
| An address or a command | Paste an address, an install command or the JSON of a server into the search field. An install command also works in the message field |

All three open the same window. A model only offers: nothing is installed, saved or removed before you have looked at it and confirmed.

## The list in Setup

Choose a kind, a group, or both, and search in what is left. A page has 20 entries.

- **Kinds:** Connections (MCP servers), Plugins, Skills, Hooks, Local tools.
- **Groups:** Code, Documents, Databases, Design, Communication.

Mehteran sorts entries into groups by the words in their name and description. An entry can be in several groups or in none. Search when you do not find it in a group.

### Where the entries come from

| Source | What it has | How it is read |
|---|---|---|
| The library of Mehteran | 4 skills, 2 plugins with 3 skills each, 10 ready hooks ([what comes with Mehteran](../use/toolbox.md#what-comes-with-mehteran)) | From `mehteran/library/` each time, without the internet. First in the list |
| Mehteran itself | The [connections](connections.md#services-in-the-list) that it names, Qdrant, and the local tools that it can install, such as "Map of your code" | Part of the program |
| Public lists on GitHub | The plugins for Claude Code and Codex, the skills of Anthropic and OpenAI | Once a day, then searched on this computer |
| The public registry of MCP servers | Servers that anyone can publish | Asked over the internet when you search |

A list that cannot be read keeps its old entries. Mehteran tries it again after ten minutes.

**A ready hook** fills in the form of a new hook. It is saved and allowed like one that you write (see [Hooks](hooks.md#off-until-you-allow-it)).

**Qdrant** is a searchable memory on this computer: the models store notes and find them by their meaning. It needs `uvx`, but no account. Its first start downloads a small model. Storing notes needs **May also change things**.

## The public registry

Mehteran asks the [public registry of MCP servers](https://registry.modelcontextprotocol.io) in these cases:

| What you choose | What the registry gets |
|---|---|
| A search | At most three words of the search |
| A group without words | A few fixed words for that group, such as "postgres" |
| **Connections**, without words and without a group | No words. Mehteran goes through the whole registry page by page |

The registry does not say how many entries it has. So the last case shows no number of pages.

Anyone can publish there, and Mehteran does not check what a server does. It shows who published it: "Published by notion.com" means that the owner of this domain did. The server of the service itself comes first.

A server that is a package (npm, PyPI or a container) starts in the version that the entry names. When `npx` or `uvx` is missing, Mehteran offers to install it. You install `docker` yourself.

## Adding from a chat

| You write | The model | The card |
|---|---|---|
| "Find me a plugin for Notion" | Searches the lists and offers the one that fits | **Look inside** opens the same window as in Setup |
| "Save how we wrote this report as a skill" | Writes a draft. It can also change a skill that you wrote | **Read and save**: you read it, change it and save it |
| "Make a hook that formats my Python files" | Writes a draft | **Read and save**, then **Allow and switch on** |
| "Remove the Notion plugin" | Names the one that you mean | **Remove** removes it after you confirm |

- A reply has at most three such cards.
- An address that a model offers must stand in a message of yours. So a page or a file that the model reads cannot put an address on a card.
- This needs a model that can use tools. A small local model may miss it: write the command, or use Setup.
- A scheduled message cannot add anything, because nobody reads along.

### Install commands

An install command from the page of a plugin works in the message field as it is:

```text
/plugin install notion@claude-plugins-official
claude mcp add …
codex mcp add …
agy plugin install …
gemini extensions install …
npx skills add …
```

Mehteran does not run the command. It reads what the command names and opens the window for it. When it cannot do an option of the command, it says which one.

## What leaves your computer

- **The public lists:** GitHub sees that the lists are read and which repository you look inside, not what you search for.
- **The registry:** it gets the words in the table above, also when a model searches for you.
- **A chat with "Only models on this computer"** does not ask the registry.
- **A local model that receives the facts and chats for local models only** does not ask it either, so its words stay here. You can search for yourself under **Setup** → **Add**.

## See also

- [Connections](connections.md)
- [Plugins](plugins.md)
- [Skills](skills.md)
- [Hooks](hooks.md)
