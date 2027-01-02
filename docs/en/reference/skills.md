# Skills

A skill is a set of instructions for a kind of work: how your weekly report looks, how you check a contract. You add it once, and every model can use it.

**In the architecture:** Orchestration, which puts the skills into the prompt, and Adapter, which gives the model the tool to read them ([the parts](architecture.md#the-parts)). **Code:** `mehteran/skills.py`, `mehteran/foreign.py`. **How to use it:** [The toolbox](../use/toolbox.md).

The format is the open one of [agentskills.io](https://agentskills.io): a folder with a `SKILL.md` file, and other files that it mentions.

## Add a skill

Open **Setup** → **Skills**.

| Card | What it does |
|---|---|
| **Your own skill** | You write its name, when to use it, and the instructions |
| **GitHub** | Takes the address of a public repository, or of a folder in it |
| **A folder** | Takes a folder on this computer |
| **On this computer** | The folders where Claude Code, Codex, Antigravity and other tools keep skills, commands and agents, for example `~/.claude/skills`, `~/.claude/agents`, `~/.codex/skills` |
| **Skills from …** | The skills that come with Mehteran, and the public lists of Anthropic and OpenAI |

**Look inside** shows each skill with its instructions, and you can open each of its other files. Nothing is kept before you choose. You can also have a model write a draft in a chat (see [Adding from a chat](adding.md#adding-from-a-chat)).

### Commands, agents, styles and rules

These texts of Claude Code, Codex, Antigravity and Gemini CLI become skills too, so that every model can use them:

| In its own tool | As a skill |
|---|---|
| A command | Instructions, used when you ask for it by name |
| An agent | The work of a specialist. The model works by it itself; no second model starts here |
| An output style | Used when you ask for it |
| A rule | Used when it fits. A rule that is always on in its own tool starts with **Use in every message** on |

## How a model gets a skill

| Way | What the model receives | Which models |
|---|---|---|
| By itself | The names of the skills and when to use them. It reads the one that fits, or none | Models with tools: Claude Code, Codex, Antigravity CLI, local models that can call tools |
| **Use in every message** | The whole text each time, as a rule | Every model |
| The **+** menu: at most 3 skills | The whole text with that one message | Every model. One without tools cannot read the other files of the skill |

When a model read a skill by itself, the reply says "Used: Skills".

The texts with **Use in every message** have room for 20,000 characters together, and for less with a model that has a small context. A skill that does not fit is named to the model, which is told to read it before each answer.

The tasks of a team do not read skills. The lead does. In a team with a plan, the lead gets only the skills that you chose for the message.

AI steps of workflows can use skills too: see [Connections and skills in AI steps](step-connections.md).

## What a skill may do

A skill gives no rights. A chat keeps its access, whatever the skill says.

- **Read it before you add it.** Somebody else may have written it, and the models follow it. They may read its other files too, so read those as well.
- **Lines that ask for more:** the models are told to ignore a line that asks for more rights, for example to send your text to an address. But a model can be misled.
- **Scripts:** Mehteran never runs the scripts of a skill. A card says when a skill has some. The models are told to say so when the work needs one.

## The copy

Mehteran keeps its own copy in `skills/` in the data folder. The list is in `configurations/skills.json`. A copy changes only when you change it or add it again.

**Use in chats** switches a skill off. After you change, switch off or remove a skill, a chat starts a new session of its tool. So the old text is not used further.

## Limits

| What | Limit |
|---|---|
| Skills | 100 |
| Files of one skill | 200 files, 20 MB |
| Instructions | 100,000 characters in `SKILL.md`; 95,000 for a skill that you write in Mehteran |
| A repository | 60 MB |
| Skills read from one place | 60 |

- A private repository cannot be read. Download it and choose the folder.
- An address may name a branch or a tag, not a single commit. GitHub also shows the commits of a stranger's fork under the name of the repository.
- Links and hidden files are left out.

## See also

- [Adding and finding](adding.md)
- [Plugins](plugins.md)
- [Connections and skills in AI steps](step-connections.md)
