# Rules for unattended runs

Mehteran starts the providers' own, unmodified command-line tools on your computer, signed in with your own account. It never reads, stores or forwards your sign-in. This page says what the providers' terms say about automated use, and what Mehteran does when nobody watches a run.

**In the architecture:** Policy ([the parts](architecture.md#the-parts)). **Code:** `mehteran/policy.py`, `mehteran/engine.py`. **How to use it:** [Subscriptions and the providers' terms](../start/provider-terms.md).

## What the providers say

### Anthropic

- The [Consumer Terms](https://www.anthropic.com/legal/consumer-terms), section 3.7, prohibit accessing the services "through automated or non-human means, whether through a bot, script, or otherwise". The exceptions are an Anthropic API key and uses that Anthropic explicitly permits.
- Claude Code's [legal page](https://code.claude.com/docs/en/legal-and-compliance) allows "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription".
- The same page says: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code". Developers who build products "should use API key authentication".

### OpenAI

- OpenAI documents `codex exec` for "repeatable workflows and pipelines" ([Codex CLI](https://developers.openai.com/codex/cli)).
- Its article on [Codex with a ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) does not address automation.

### Google

- The [Gemini CLI terms page](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html) says which terms apply to each sign-in type. It does not address automation.

## What this means for you

It is not clearly settled whether scheduled, batch or background runs on a consumer subscription are allowed. **You are responsible for the use of your account.**

For heavy or unattended use (schedules, batches, the background), the providers recommend an API key. To use one, turn on **Allow an API key (billed)** for that tool under Setup → **Order and permissions** → **Settings per tool** (see [Billing guard](providers.md#billing-guard)).

A local model (Ollama, LM Studio) has no such terms.

## What Mehteran does by default

Scheduled and batch runs use only local models and tools with an API key.

| The step | What happens |
|---|---|
| names a tool with a subscription or a free account | It is refused, with the reason, when the schedule is made or the batch starts |
| has the model `auto` | Tools with a subscription, a free account or an API-key bill are skipped. At first only local models remain. To use your API key, name the tool in the step |
| names a provider given by its command | It is not refused, because its billing is not known |

A run that you start yourself is not affected. A model that you give to a stopped step by hand works too.

## Allow subscriptions for these runs

1. Open Setup → **Order and permissions** → **Scheduled and batch runs**.
2. Turn on **Allow subscriptions and free accounts for scheduled and batch runs**.

Mehteran looks at this setting again right before each model call. When you turn it off, a scheduled or batch run that still works stops at its next such call.

| | |
|---|---|
| **Where the rule is** | `check()` in `mehteran/policy.py` |
| **Where the setting is** | `unattended_subscriptions = true` in `<data>/configurations/providers.toml` |
| **API** | `PUT /api/providers {"unattended_subscriptions": bool}` |

## Not legal advice

This is not legal advice. Checked on 24 November 2026; terms change.

## See also

- [Requests and policy](requests-and-policy.md): all questions that the policy asks
- [Schedules](schedules.md) and [Scheduled messages](scheduled-messages.md)
- [AI tools](providers.md): the billing of each tool
