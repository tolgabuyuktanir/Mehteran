# Subscriptions and the providers' terms

Mehteran starts the providers' own, unmodified command-line tools on your computer, signed in with your own account. It never reads, stores or forwards your sign-in. This page shows what the providers write about automatic use, and what Mehteran does because of it.

> This is not legal advice. Checked on 24 November 2026; terms change.

## What the providers write

- **Anthropic, [Consumer Terms](https://www.anthropic.com/legal/consumer-terms)**, section 3.7, prohibit accessing the services "through automated or non-human means, whether through a bot, script, or otherwise". The exceptions are an Anthropic API key and uses that Anthropic explicitly permits.
- **Claude Code, [legal page](https://code.claude.com/docs/en/legal-and-compliance)**, allows "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription". Developers who build products "should use API key authentication".
- **The same page on usage limits:** "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code".
- **OpenAI** documents `codex exec` for "repeatable workflows and pipelines" ([Codex CLI](https://developers.openai.com/codex/cli)). Its article on [Codex with a ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) does not address automation.
- **Google's** [Gemini CLI terms page](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html) says which terms apply to each sign-in type. It does not address automation.

## What this means for you

It is not clearly settled whether scheduled, batch or background runs on a consumer subscription are allowed. You are responsible for the use of your account.

- **For heavy or unattended use** (schedules, batches, the background), the providers recommend an API key.
- **A local model** (Ollama, LM Studio) has no such terms.

## What Mehteran does by default

| What runs | What it may use |
|---|---|
| A run that you start yourself | Every model that you connected. This rule does not affect it. |
| A scheduled or batch run | Only local models and tools with an API key |
| A scheduled chat message | The same as a scheduled run |

- **A step that would use a subscription or a free account** is refused, with the reason, when the schedule is made or the batch starts.
- **With the model `auto`**, such tools are skipped.
- **A model that you give to a stopped step by hand** works too, because you are there.

## Use an API key

1. Open **Setup** → **Order and permissions** → **Settings per tool**.
2. Turn on **Allow an API key (billed)** for the tool.
3. Choose that tool by name in the workflow. The automatic choice never takes a tool that bills an API key.

## Allow subscriptions for these runs

1. Open **Setup** → **Order and permissions** → **Scheduled and batch runs**.
2. Turn on **Allow subscriptions and free accounts for scheduled and batch runs**.

Mehteran looks at this setting again right before each model call. When you turn it off, a scheduled or batch run that still works stops at its next such call.

The technical side is in [Rules for unattended runs](../reference/provider-terms.md).
