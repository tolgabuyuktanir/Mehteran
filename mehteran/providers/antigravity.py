"""Antigravity CLI (agy): a personal Google account (Gemini models, free with limits).

Flags: stream-json in and out, --disable-slash-commands. Not added: --sandbox and
--mode plan (both in `agy --help`): checking that they leave a plain text answer unchanged needs a real model call,
and plan mode may answer with a plan instead of the text asked for. The call runs in an empty folder with no tools
asked for.

A chat with access "chat" (chat_argv; events seen in real calls of Antigravity CLI 1.5.17): the flags of a workflow call
(--disable-slash-commands, the conversation's own empty folder) with --mode plan and --sandbox: without --mode the tool
can write in that folder.
- Events: "init" and "result" carry "conversation_id"; the text comes as "step_update" events with "text_delta"; a
  tool use is a "step_update" with "step_type": "tool", "tool_name" and "state" ("ACTIVE", then "DONE").
- --conversation <id> continues a stored conversation. The id cannot be chosen: it is read from the result. A chat turn
  does not delete the conversation.
- Not verified: what the tool prints when it does not know the conversation of --conversation. Taken as "the session
  is lost": a call that was asked to continue and failed without naming that conversation (in "init" or in the
  result), or an answer under another conversation id (that answer does not know the earlier turns, so it is
  dropped). A failure of a conversation that the tool did continue (the network, the account) is a plain failure.
- There is no system prompt flag: the persona is not sent (the prompt of the turn carries the context).

A chat with access "read" or "edit", or with connections (acp): `agy acp` (seen with Antigravity CLI 1.6.4). Mode "default" asked before each
file change, and Mehteran answers (acp.py): only a file inside the folder, only for "edit". A command is refused, but the
tool runs one that it takes for harmless ("ls") without a question.
With connections and access "chat" the mode stays "default": in the mode "plan" it wrote a plan instead of calling a tool that
changes things (seen). Its own MCP servers ask before each call, and Mehteran refuses them.
A command that failed in the tool's sandbox comes again with "BypassSandbox": true in its input: allowed, it runs outside the sandbox (seen with
1.6.6 on macOS). In the sandbox a command had no network, and could not read a folder in the user's home folder, also not the one of the chat.
The tool does not open the user's folder ("apart"): on opening one it started, with no question, the programs that the
folder's .agents/hooks.json, .agents/mcp_config.json and .agents/plugins/ name (a downloaded project could bring them; no
flag switches it off). It opens the chat's own empty folder, and each file of the user's folder is a question to Mehteran.

The stream-json and ACP messages parsed here have no remaining account quota. The help of 1.6.6 lists `agy usage --json`
as a separate account quota command. Its output has not been verified here.

A conversation that no later turn can continue is deleted: the new one of a failed turn, and the other one that a call
started instead of the one asked for. chat.py deletes the one that a new session replaces. A call that runs out of time or
is stopped deletes the one it had started, after the tool has ended (base.run)."""

from __future__ import annotations

import json
from pathlib import Path

from . import acp
from .base import Adapter

FOLDER_NOTE = ("The user's folder is {folder}. All work is about the files there: always give their full paths to your file "
               "tools. Your current directory is an empty scratch folder: do not write in it, and do not mention it.")


def _started(stdout: str) -> str:
    """The conversation id of the "init" event: the conversation this call works in."""
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("event") == "init":
            return str(event.get("conversation_id") or "")
    return ""


class Antigravity(Adapter):
    id, name, vendor, tool, program = "antigravity", "Antigravity CLI (Gemini)", "Google", "antigravity", "agy"
    billing = "free"
    keys = ("GEMINI_API_KEY", "GOOGLE_API_KEY")
    efforts = ("low", "medium", "high")
    context = 1_000_000
    concurrency = 1
    stream_json = True
    chat_access = ("chat", "read", "edit")
    chat_tools = True
    chat_commands = True  # a command is a question to Mehteran (acp.py); it runs in the scratch folder unless it changes to the user's
    chat_sandbox = True   # with the switch on, acp.py refuses a command that asks to run outside --sandbox ("bypass")
    chat_manual = True    # it asks before each file change (mode "default"), and acp.edit_asked puts the question to the user

    def argv(self, model: str, effort: str, out_file: Path) -> list[str]:
        argv = [self.program, "--input-format", "stream-json", "--output-format", "stream-json", "--disable-slash-commands"]
        if model:
            argv += ["--model", model]
        if effort:
            argv += ["--effort", effort]
        return argv

    def stdin(self, prompt: str) -> str:
        return json.dumps({"event": "user", "message": {"content": prompt}}, ensure_ascii=False) + "\n"

    def chat_argv(self, model: str, effort: str, out_file: Path, chat: dict) -> list[str] | None:
        if chat.get("access", "chat") != "chat":
            return None
        argv = [*self.argv("", "", out_file), "--mode", "plan", "--sandbox"]
        session = chat.get("session") or {}
        if session.get("id") and session.get("resume"):
            argv += ["--conversation", str(session["id"])]
        if model:
            argv += ["--model", model]
        if effort:
            argv += ["--effort", effort]
        return argv

    def acp(self, chat: dict) -> dict | None:
        only_tools = chat.get("access", "chat") == "chat"
        if only_tools and not chat.get("tools"):
            return None
        note = "" if only_tools else FOLDER_NOTE.format(folder=chat["folder"])
        system = f"{chat.get('system') or ''}\n\n{note}".strip()
        return {"argv": [self.program, "acp", "--sandbox"], "mode": "default", "effort": "thought_level", "apart": True, "bypass": "BypassSandbox",
                "new": {"_meta": {"antigravity": {"systemPrompt": {"append": system}}}}}

    def chat_parse(self, code: int, stdout: str, stderr: str, out_file: Path, chat: dict) -> tuple[str, str, dict]:
        from ..common.calls import delete_conversation, stream_json_result
        answer, error, conversation = stream_json_result(stdout)
        session = chat.get("session") or {}
        asked = str(session.get("id") or "") if session.get("resume") else ""
        lost = bool(asked) and not answer and asked not in (_started(stdout), conversation)
        if asked and answer and conversation != asked:  # a new conversation was started: it has not seen the turns
            answer, lost = "", True
        if not answer and conversation and conversation != asked:  # no later turn continues it
            delete_conversation(conversation)
        return answer, (stderr + "\n" + error).strip(), {"session": conversation if answer else "",
                                                         "resume_failed": lost}

    def started(self, line: str) -> str:
        return _started(line) or acp.started(line)

    def forget(self, conversation: str) -> None:
        from ..common.calls import delete_conversation
        delete_conversation(conversation)

    def parse(self, code: int, stdout: str, stderr: str, out_file: Path) -> tuple[str, str]:
        from ..common.calls import stream_json_answer  # also deletes the conversation the call stored
        answer, error = stream_json_answer(stdout)
        return answer, (stderr + "\n" + error).strip()
