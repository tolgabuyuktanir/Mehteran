"""Fake Claude Code for the adapter tests: `claude -p ... --output-format stream-json` without any network call.

It runs the fake AI tool (mehteran_fake_llm.py, the same prompt markers) and prints what it prints as Claude Code's
stream-json events, line by line as they come: an "assistant" event per line, a "rate_limit_event", then the
"result". A usage limit of the fake tool (QUOTA=) becomes a rejected rate_limit_event and a failed result.
Environment: MEHTERAN_FAKE_ARGV, a file: the arguments of each call, one JSON list per line.
             MEHTERAN_FAKE_CWD, a file: the working folder of each call, one per line.
             MEHTERAN_FAKE_SESSIONS, a folder: the sessions that exist (one empty file per id).
Prompt marker ENVCHECK: the answer names the API key variables that the call's environment has.
Prompt marker BROWSER=<open|busy|late>, for an agent step: a page opens; the browser does not start (its profile is in
use); the first page fails and the second one opens. The results are as Playwright MCP 0.0.84 gives them.

For chat turns (shapes as Claude Code 2.1.316 prints them):
  --session-id <id>             starts that session; every event carries "session_id"
  --resume <id>                 continues it; an id that MEHTERAN_FAKE_SESSIONS does not have fails as the real tool
                                does: exit code 1, no "init" event, a "result" with "errors"
  --include-partial-messages    each line of the answer comes as two "stream_event" text deltas before its
                                "assistant" event
  prompt marker TOOL=<name>     a tool use of that name comes before the answer
  prompt marker OFFLINE         a command comes before the answer, and its sandbox kept it off the network
  prompt marker DENY=<name>     the same as TOOL, and the result says in "permission_denials" that it was refused
"""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

args = sys.argv[1:]
stream_input = "--input-format" in args and args[args.index("--input-format") + 1] == "stream-json"
first = json.loads(sys.stdin.readline()) if stream_input else {}
prompt = first["message"]["content"] if stream_input else sys.stdin.read()
if os.environ.get("MEHTERAN_FAKE_ARGV"):
    with open(os.environ["MEHTERAN_FAKE_ARGV"], "a", encoding="utf-8") as f:
        f.write(json.dumps(args) + "\n")


if os.environ.get("MEHTERAN_FAKE_CWD"):
    with open(os.environ["MEHTERAN_FAKE_CWD"], "a", encoding="utf-8") as f:
        f.write(os.getcwd() + "\n")
resume = args[args.index("--resume") + 1] if "--resume" in args else ""
session = resume or (args[args.index("--session-id") + 1] if "--session-id" in args else "")
partial = "--include-partial-messages" in args
sessions = os.environ.get("MEHTERAN_FAKE_SESSIONS")


def emit(event: dict) -> None:
    print(json.dumps({**event, "session_id": session} if session else event, ensure_ascii=False), flush=True)


def stream(event: dict) -> None:
    emit({"type": "stream_event", "event": event, "parent_tool_use_id": None})


def say(text: str) -> None:
    """One assistant message with this text; with --include-partial-messages its deltas come first."""
    if partial:
        stream({"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}})
        for piece in (text[:len(text) // 2], text[len(text) // 2:]):
            stream({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": piece}})
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}, "parent_tool_use_id": None})


def use(name: str) -> None:
    block = {"type": "tool_use", "id": "toolu_fake", "name": name, "input": {}}
    if partial:
        stream({"type": "content_block_start", "index": 0, "content_block": block})
    emit({"type": "assistant", "message": {"content": [block]}, "parent_tool_use_id": None})


if sessions and resume and not os.path.exists(os.path.join(sessions, resume)):
    message = f"No conversation found with session ID: {resume}"
    emit({"type": "result", "subtype": "error_during_execution", "is_error": True, "num_turns": 0, "errors": [message]})
    print(message, file=sys.stderr)
    sys.exit(1)
if sessions and session:
    os.makedirs(sessions, exist_ok=True)
    open(os.path.join(sessions, session), "a").close()
emit({"type": "system", "subtype": "init", "tools": [], "model": "fake"})
if stream_input and "LIVE_INPUT_TEST" in prompt:
    say("First draft")
    follow = json.loads(sys.stdin.readline())
    assert follow["priority"] == "next" and follow["client_composed"] is True
    if "LIVE_INPUT_NEXT_TURN" in prompt:
        emit({"type": "result", "subtype": "success", "is_error": False, "result": "First draft",
              "user_message_uuids": [first["uuid"]]})
    answer = f"Updated draft: {follow['message']['content']}"
    say(answer)
    ids = [first["uuid"]] if "LIVE_INPUT_UNCONFIRMED" in prompt else [first["uuid"], follow["uuid"]]
    emit({"type": "result", "subtype": "success", "is_error": False, "result": answer, "user_message_uuids": ids})
    sys.exit(0)
if "ENVCHECK" in prompt:
    keys = [k for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CODEX_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY",
                        "GOOGLE_API_KEY") if k in os.environ]
    answer = "keys: " + (",".join(keys) or "none")
    say(answer)
    emit({"type": "result", "subtype": "success", "is_error": False, "result": answer})
    sys.exit(0)
for state in re.findall(r"\bBROWSER=(\w+)", prompt):
    page = {"content": [{"type": "text", "text": "### Page\n- Page URL: https://example.com/\n- Page Title: x"}]}
    failed = {"is_error": True, "content": "### Error\nError: " + (
        "Browser is already in use for /data/browser/profile, use --isolated to run multiple instances"
        if state == "busy" else "page.goto: net::ERR_CONNECTION_REFUSED")}
    for result in {"open": [page], "busy": [failed, failed], "late": [failed, page]}.get(state, [failed]):
        use("mcp__browser__browser_navigate")
        emit({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "toolu_fake", **result}]}})
if "OFFLINE" in prompt:
    use("Bash")
    emit({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "toolu_fake", "is_error": False, "content":
          "fatal: CONNECT tunnel failed, response 403\n<sandbox_violations>\ndeny network-outbound github.com:443 (host is not on the allow list)\n</sandbox_violations>"}]}})
denials = []
for kind, name in re.findall(r"\b(TOOL|DENY)=(\w+)", prompt):
    use(name)
    if kind == "DENY":
        denials.append({"tool_name": name, "tool_use_id": "toolu_fake", "tool_input": {}})
model = args[args.index("--model") + 1] if "--model" in args else None
fake = [sys.executable, str(Path(__file__).with_name("mehteran_fake_llm.py"))] + (["--model", model] if model else [])
proc = subprocess.Popen(fake, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                        encoding="utf-8")
proc.stdin.write(prompt)
proc.stdin.close()
lines = []
for line in proc.stdout:
    lines.append(line)
    say(line)
error = proc.stderr.read()
code = proc.wait()
if code == 0:
    emit({"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "resetsAt": int(time.time()) + 3600,
                                                          "rateLimitType": "five_hour"}})
    emit({"type": "result", "subtype": "success", "is_error": False, "result": "".join(lines),
          "permission_denials": denials})
    sys.exit(0)
if "usage limit" in error:
    emit({"type": "rate_limit_event", "rate_limit_info": {"status": "rejected", "resetsAt": int(time.time()) + 90,
                                                          "rateLimitType": "five_hour"}})
emit({"type": "result", "subtype": "error_during_execution", "is_error": True, "result": error.strip()})
sys.exit(1)
