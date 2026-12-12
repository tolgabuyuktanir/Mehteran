"""Antigravity CLI (agy): a personal Google account (Gemini models, free with limits).

Flags: stream-json in and out, --disable-slash-commands. Not added: --sandbox and
--mode plan (both in `agy --help`): checking that they leave a plain text answer unchanged needs a real model call,
and plan mode may answer with a plan instead of the text asked for. The call runs in an empty folder with no tools
asked for.

A chat turn (chat_argv; flags from `agy --help`, events seen in real calls of Antigravity CLI 1.5.17):
- Events: "init" and "result" carry "conversation_id"; the text comes as "step_update" events with "text_delta"; a
  tool use is a "step_update" with "step_type": "tool", "tool_name" and "state" ("ACTIVE", then "DONE").
- --conversation <id> continues a stored conversation: the second call knew what the first one had read. The id
  cannot be chosen: it is read from the result. A chat turn does not delete the conversation.
- Without --mode the tool wrote a file in its folder with no question, also with --sandbox. So access "edit" is the
  plain mode with --sandbox (terminal restrictions) and --add-dir. With --mode plan the same request made no file in
  the folder (the tool wrote a plan in its own folder instead) and the answer was the text asked for: that is
  access "read". Seen once each; --mode accept-edits was not tried.
- Access "chat": the flags of a workflow call (--disable-slash-commands, the conversation's own empty folder) with
  --mode plan and --sandbox. Without --mode the tool can write in that folder (the point above); with both flags
  it made no file there and answered with the text asked for. That was seen once, in the call of access "read"
  (with --add-dir and without --disable-slash-commands); the three flags together were not tried in a real call.
  A workflow call (argv) is as it was.
- Not verified: what the tool prints when it does not know the conversation of --conversation. Taken as "the session
  is lost": a call that was asked to continue and failed without naming that conversation (in "init" or in the
  result), or an answer under another conversation id (that answer does not know the earlier turns, so it is
  dropped). A failure of a conversation that the tool did continue (the network, the account) is a plain failure.
- A conversation that no later turn can continue is deleted: the new one of a failed turn, and the other one that a
  call started instead of the one asked for. chat.py deletes the one that a new session replaces. A call that runs
  out of time or is stopped deletes the one named in its "init" event, after the tool has ended (base.run).
- There is no system prompt flag: the persona is not sent (the prompt of the turn carries the context)."""

from __future__ import annotations

import json
from pathlib import Path

from .base import Adapter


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
        access = chat.get("access", "chat")
        argv = [self.program, "--input-format", "stream-json", "--output-format", "stream-json"]
        if access == "chat":
            argv += ["--disable-slash-commands", "--mode", "plan", "--sandbox"]
        elif access in ("read", "edit"):
            argv += (["--mode", "plan"] if access == "read" else []) + ["--sandbox", "--add-dir", str(chat.get("folder") or "")]
        else:
            return None
        session = chat.get("session") or {}
        if session.get("id") and session.get("resume"):
            argv += ["--conversation", str(session["id"])]
        if model:
            argv += ["--model", model]
        if effort:
            argv += ["--effort", effort]
        return argv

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
        return _started(line)

    def forget(self, conversation: str) -> None:
        from ..common.calls import delete_conversation
        delete_conversation(conversation)

    def parse(self, code: int, stdout: str, stderr: str, out_file: Path) -> tuple[str, str]:
        from ..common.calls import stream_json_answer  # also deletes the conversation the call stored
        answer, error = stream_json_answer(stdout)
        return answer, (stderr + "\n" + error).strip()
