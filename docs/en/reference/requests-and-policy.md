# Requests and policy

Every piece of work in Mehteran carries its limits with it: a **request**. One function, the **policy**, says whether a request may use a model or a capability. This page describes both.

**In the architecture:** Request, Policy ([the parts](architecture.md#the-parts)). **Code:** `mehteran/request.py`, `mehteran/policy.py`.

## What a request holds

A chat turn gets its request when you send the message. A step of a run gets one from the settings that were stored when the run started. A request does not change after that.

For a step, two things are read anew at each attempt: your setting for subscriptions, and whether you gave the step its model by hand. In that case somebody was there, and the step does not count as unattended.

| Field | Meaning | Values |
|---|---|---|
| `actor_id` | Who started this part of the work | `user`, or `agent:<tool>` for a task that a lead gave |
| `owner_id` | Whose data and permissions it uses | always `local` |
| `origin` | Where the whole work began | `chat`, `run`, `schedule`. A batch counts as `schedule`; the value `batch` is not used yet |
| `workspace_id` | The project | empty outside a project |
| `privacy` | Where the text may go | empty: any model; `local`: only models on this computer |
| `access` | What the model may do in the folder | `chat` (no folder), `read`, `edit` |
| `allow_paid` | Paid parts that you chose by name | a set of names, empty at first |
| `subscriptions` | Whether work that nobody watches may use a subscription | your setting under Setup → Order and permissions |
| `memory_scopes` | Which facts of the memory may be read | `personal`, `project` |
| `timeout` | The limit for one execution, in seconds | not for a whole run, which may wait for days |

`origin` stays what it was: a task inside a scheduled run still counts as scheduled. So nobody gets around the rules for unattended work by giving the work on.

## Rights only get narrower

![The rights of a request only shrink on the way from the user's message to a task](../../assets/figures/rights-en.svg)
*The lead of a team cannot give a task more than it has itself. A task never uses a paid model.*

A task of a team and a model that takes over never build a request of their own. They get one from `narrow()`, which compares each field with the old one:

| Field | May become |
|---|---|
| `privacy` | stricter: from "any model" to "only models on this computer" |
| `access` | less: from edit to read to chat |
| `allow_paid`, `memory_scopes` | a smaller set |
| `timeout`, `subscriptions` | a smaller value |
| `owner_id`, `origin`, `workspace_id` | nothing else: they stay as they are |

A wider value raises an error. So a mistake in the code of a team stops a task; it does not give it more rights.

## What the policy checks

`check(request, card)` compares the request with the [card](choosing-a-model.md#cards) of the model or capability. It asks these questions in this order, and the first "no" is the answer:

1. **Privacy.** Only this computer is allowed, and the card does not say that the part runs here.
2. **Cost.** The part costs money, or nobody knows whether it does, and you did not choose it by name.
3. **Work that nobody watches.** A schedule or a batch would use a subscription, and you did not allow that (see [Rules for unattended runs](provider-terms.md)).
4. **Access.** The model cannot do in the folder what the request asks for.
5. **Trust.** The work is unattended, and the part was never tried.

The answer is a sentence for you, such as "'Codex CLI (codex)' does not run on this computer; this conversation accepts only models on this computer." Nothing is left out in silence.

A command that you wrote into the settings file yourself passes the questions about cost and unattended work: only you know its account.

## When it is asked

The policy is asked twice:

- **When the work is accepted.** What cannot be done is refused before anything starts, and the chat or the run does not change.
- **Right before the call.** Meanwhile a setting may have changed, a local server may forward to the cloud, or a card may be off. The card is then made again from what is true now. For a capability, such as a picture, the card that the work began with must pass too.

## What the policy does not do

It decides about models and capabilities, not about single files and commands. That is the work of the guards, and they decide during the call:

- `folder_guard.py` keeps the file tools of a model inside the folder;
- `command_guard.py` decides about each command, or asks you;
- the worker starts a tool without the API keys that would bill your account.

They are described in [Security design](security.md).

## See also

- [Choosing a model](choosing-a-model.md): the cards and the order
- [Handover](handover.md): how the next model gets the same rights, or fewer
- [Parallel work](parallel-work.md): who may write in a folder
