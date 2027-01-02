# Scheduled messages

A scheduled message is sent to a conversation at set times, without you. The model gets the conversation and the memory as they are at that moment.

**In the architecture:** one of the ways in ([the parts](architecture.md#the-parts)). At its time the message becomes a request like one that you send, with the mark that nobody watches. **Code:** `mehteran/schedules.py`, `mehteran/chat.py`. **How to use it:** [Chat](../use/chat.md).

To start a workflow at set times, see [Schedules and the background](schedules.md).

## Schedule a message

1. Write the message.
2. Open the **+** menu and choose **Send this message on a schedule**.
3. Choose when: on days at a time, every few hours, or once at a date and time.
4. Press **Save the schedule**.

From a new chat, the schedule makes the conversation, with the access, the folder, the project and "Only models on this computer" that the message field shows.

The schedule has its own model. It does not change the model that the conversation shows.

## Change or stop it

The **Runs** tab lists the schedules, with **Pause**, **Resume**, **Run now**, **Edit** and **Delete**. The clock next to the conversation's title leads there. It is shown while a message will still be sent to this conversation, and for a paused repeating schedule. It is not shown after a one-off was sent.

## When it is sent

Messages are sent only while Mehteran is open. While [Run in the background](schedules.md#run-in-the-background) is off, the schedule window says so and turns it on with one click.

| Case | What happens |
|---|---|
| Mehteran was closed at the time | The message is sent once when Mehteran opens again, also when several times were missed |
| The conversation has a reply in progress, or three replies are being written already | A repeating schedule skips this time. A one-off waits until the way is free |
| The model or the access is not allowed any more | The message is not sent. The schedule shows the reason, and a notification tells you |

A desktop notification tells you when the reply is ready or failed (macOS and Linux; Windows: no notification yet).

## What it may do

Nobody reads along, so a scheduled message has fewer rights than one that you send. The [policy](requests-and-policy.md) is asked when you save the schedule, when the message is sent, and right before the model call.

| What | In a scheduled message |
|---|---|
| A subscription or a free account | Refused, unless you allowed it under **Setup** → **Order and permissions** ([the rule](provider-terms.md)) |
| Changing files | Not possible |
| Reading a folder | Possible with "Read a folder". Claude Code then cannot fetch a web page (WebFetch); a web search still works |
| [Connections](connections.md#in-a-scheduled-message) | Only reading, and not together with a folder |
| [Skills](skills.md) | As in every chat |
| Files attached to the message | Not possible |
| [Hooks](hooks.md), a team, [suggestions](suggestions.md), adding something | Not possible |
| New facts for the memory | None are saved |

The reason for the folder rule: a file in the folder could ask the model to send folder content to an address.

## Deleting the conversation

Deleting a conversation deletes its scheduled messages too, and removes its folder at once. There is no trash. The deletion of old runs and the storage limit do not cover conversations.

The conversation that Antigravity CLI stored for it is removed too. The session files of Claude Code stay in Claude Code's own folder.

## Limits

| What | Limit |
|---|---|
| Schedules, messages and workflows together | 50 |
| Text of a message | 20,000 characters |
| "Every few hours" | 1 to 168 hours |

The schedules are in `configurations/schedules.json` in the data folder.
