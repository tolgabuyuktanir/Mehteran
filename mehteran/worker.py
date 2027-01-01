"""One model call in its own process: python -m mehteran.worker <job.json>

The engine starts this process for each ai.cli attempt, so that a cancel or a timeout can stop it together with
the command-line tool it started. An adapter's tool (mehteran/providers/) gets the prompt on stdin, in an empty
temporary folder, and its stdout goes to the node's live log as it arrives (mehteran/toolstream.py). A provider that
is given by its command (MEHTERAN_CONFIG, config.toml) runs through mehteran.common.calls.call_command. The
environment has no API key that would bill an account, unless the user allowed it (nodes.call_worker).

A chat turn (job["chat"], mehteran/chat.py) is the same call with the tool's chat command (its own session, and for
the access levels "read" and "edit" the user's folder and configuration; mehteran/providers/base.py). The reply is
appended to chat["stream"] as it arrives, clean, and chat["result"] gets {"session", "tools", "resume_failed"}: when
a new tool name is seen and when the call ends, also when it fails. A local model gets chat["messages"], the whole
conversation; with chat["context"] it also has tools, which this process runs (local_agent.py). Everything else is as in a workflow call: the guard, the timeout, the files of the answer and error.
"""

from __future__ import annotations

import json
import os
import re
import signal
import sys
import threading
import time
from pathlib import Path

from mehteran import livelog, paths, toolstream
from mehteran import providers as adapters
from mehteran.providers import base


TOOL_CONTEXT = 16384  # tokens that a local model gets for a turn with tools, when it and the memory allow it


def _write(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    paths.replace(tmp, path)  # the server may be reading the file (a chat turn's result.json)


def _end_with_parent() -> None:
    """If the engine process dies (killed, or the terminal closed), this process and the tool it started end too;
    otherwise the tool would go on using the account's quota for an answer that nobody reads. POSIX only: there
    this process leads its own process group (see mehteran.common.system.new_process_group)."""
    if os.name != "posix":
        return
    parent = os.getppid()

    def watch() -> None:
        while os.getppid() == parent:
            time.sleep(1)
        os.killpg(os.getpgrp(), signal.SIGKILL)

    threading.Thread(target=watch, daemon=True).start()


def _stop(signum, frame) -> None:
    """Stop (nodes.call_worker sends SIGTERM to the group): an exception, so that the call ends its tool and removes
    what the tool stored for it (base.run) before this process ends."""
    raise SystemExit(128 + signum)


def main(job_file: str) -> int:
    _end_with_parent()
    if os.name == "posix":
        signal.signal(signal.SIGTERM, _stop)
    job = json.loads(Path(job_file).read_text(encoding="utf-8"))
    root = Path(job["root"])
    from mehteran import i18n
    from mehteran.common import calls, tools
    i18n.set_default(job.get("lang"))
    tools.extend_path(root)
    prompt = Path(job["prompt"]).read_text(encoding="utf-8")
    log = Path(job["log"]) if job.get("log") else None
    prefix = f"{job['label']}: " if job.get("label") else ""
    provider, _, model = job["name"].partition("@")[0].partition("/")
    spec = job["cfg"]["providers"].get(provider) or {}
    if job.get("chat"):
        return _chat_call(job, spec, prompt, log, provider, model)
    if spec.get("api") == "ollama":  # a local model: Ollama's HTTP API on 127.0.0.1, no command-line tool
        from mehteran import i18n as messages
        from mehteran import ollama
        from mehteran.settings import SYSTEM_PROMPT
        messages.set_default(job.get("lang"))
        try:
            if not (model or spec.get("model")):
                raise ollama.OllamaError(messages.t("ollama_choose_model"))
            if log:
                livelog.append(log, f"{prefix}--- {job['name']} ---\n")
            answer = ollama.chat(model or spec["model"], prompt, SYSTEM_PROMPT, job["timeout"], spec.get("options"),
                                 on_text=(lambda piece: livelog.append(log, piece)) if log else None,  # as it streams
                                 shape=job.get("shape"))
            if log:
                livelog.append(log, "\n")
        except ollama.OllamaError as e:
            _write(Path(job["error"]), str(e))
            return 1
        _write(Path(job["answer"]), answer)
        return 0
    if spec.get("adapter") == "openai-local":  # a local server with an OpenAI-compatible API, on 127.0.0.1
        return _local_server_call(job, spec, prompt, log, prefix, model)
    if adapters.adapter_of(spec):  # one of Mehteran's own adapters (mehteran/providers/), or an agent of the user
        return _adapter_call(job, spec, prompt, log, prefix)
    # A provider given by its command. One attempt and no waiting for a usage limit here: the engine counts attempts,
    # applies the timeout and waits for a usage limit itself (it can be cancelled meanwhile).
    if log:
        livelog.append(log, f"{prefix}--- {job['name']}: {' '.join(Path(a).name for a in spec.get('command', [])[:1])} ---\n")
    try:
        if not spec.get("command"):
            raise calls.CommandError(i18n.t("provider_not_configured", name=provider))
        answer = calls.call_command(provider, spec, model, job["name"].partition("@")[2], prompt, job["timeout"],
                                    job["cfg"]["general"].get("quota_wait_minutes", 30) * 60)
    except calls.QuotaError as e:
        _write(Path(job["error"]), str(e))
        if job.get("quota"):
            _write(Path(job["quota"]), json.dumps({"until": e.until}))
        return 1
    except calls.CommandError as e:
        _write(Path(job["error"]), str(e))
        return 1
    except Exception as e:  # noqa: BLE001 - reported to the engine as the node's error
        _write(Path(job["error"]), f"{type(e).__name__}: {e}")
        return 1
    _write(Path(job["answer"]), answer)
    if log:
        livelog.append(log, answer.rstrip() + "\n")
    return 0


def _local_server_call(job: dict, spec: dict, prompt: str, log: Path | None, prefix: str, model: str) -> int:
    """One call to the local OpenAI-compatible server; its text streams into the live log."""
    adapter = adapters.ADAPTERS["openai-local"]
    if log:
        livelog.append(log, f"{prefix}--- {job['name']} ---\n")
    try:
        answer = adapter.chat(spec.get("url", ""), model or spec.get("model", ""), prompt, base.SYSTEM_PROMPT,
                              job["timeout"], on_text=(lambda piece: livelog.append(log, piece)) if log else None)
    except base.UsageLimit as e:
        _write(Path(job["error"]), str(e))
        if job.get("quota"):
            _write(Path(job["quota"]), json.dumps({"until": e.until}))
        return 1
    except base.CallError as e:
        _write(Path(job["error"]), str(e))
        return 1
    if log:
        livelog.append(log, "\n")
    _write(Path(job["answer"]), answer)
    return 0


def _chat_call(job: dict, spec: dict, prompt: str, log: Path | None, provider: str, model: str) -> int:
    """One chat turn: the reply goes to chat["stream"] as it arrives, and chat["result"] says which session of the
    tool holds the conversation now, which tools were used, and whether the session asked for was lost."""
    from mehteran import i18n, ollama, usage
    from mehteran.common import calls
    chat = job["chat"]
    adapter = adapters.adapter_of(spec)
    is_ollama, is_server = spec.get("api") == "ollama", spec.get("adapter") == "openai-local"
    cli = adapter is not None and not is_ollama and not is_server
    info = {"session": "", "resume_failed": False}

    def result() -> None:
        if not chat.get("result"):
            return
        uses = dict(out.uses)
        for name in info.get("denied") or []:  # a use that the tool refused was not a use
            uses[name] = uses.get(name, 0) - 1
        # the sandbox of the chat stopped a command: only of a tool whose commands follow the chat's switch, so that turning it off helps
        blocked = cli and adapter.chat_sandbox and bool(chat.get("sandbox")) and bool(info.get("blocked") or out.events and out.events.off_network)
        try:
            _write(Path(chat["result"]), json.dumps({"session": info["session"], "resume_failed": bool(info["resume_failed"]),
                                                    "tools": [name for name, n in uses.items() if n > 0], "steps": out.calls,
                                                    **({"blocked": True} if blocked else {}),
                                                    **({"model": info["model"]} if info.get("model") else {})}))
        except OSError:
            pass  # the answer or the error is still written; the next turn then sends the whole context

    events = cli and (adapter.stream_json or adapter.acp(chat) is not None)
    out = toolstream.ChatOutput(Path(chat["stream"]), stream_json=events, on_tool=result)
    live = toolstream.LiveOutput(log, [], stream_json=events) if log and cli else None
    if log:
        livelog.append(log, f"--- {job['name']} ---\n")
    wait = job["cfg"]["general"].get("quota_wait_minutes", 30) * 60
    answer, stdout, until, error = "", "", None, None
    try:
        if is_ollama and not (model or spec.get("model")):
            raise ollama.OllamaError(i18n.t("ollama_choose_model"))
        if chat.get("context"):  # a local model with tools: Mehteran runs them
            answer = _with_tools(job, spec, prompt, model or spec.get("model") or "", out, log)
        elif is_ollama:
            answer = ollama.chat(model or spec["model"], prompt, str(chat.get("system") or ""), job["timeout"],
                                 spec.get("options"), on_text=out.text, messages=chat.get("messages"),
                                 shape=chat.get("shape"))
        elif is_server:
            answer = adapter.chat(spec.get("url", ""), model or spec.get("model", ""), prompt,
                                  str(chat.get("system") or ""), job["timeout"], on_text=out.text,
                                  messages=chat.get("messages"))
            # a reasoning model's notes: the stream leaves them out (toolstream.Thoughts), the answer must too
            answer = re.sub(r"<think>.*?</think>", "", answer, flags=re.S).strip()
            if not answer:
                raise base.CallError("the local server gave an empty answer")
        elif cli:
            def feed(line: str) -> None:
                out.feed(line)
                if live:
                    live.feed(line)
            _, model, effort = adapters.split(job["name"])
            answer, stdout = base.run(adapter, spec, model, effort, prompt, job["timeout"], feed, default_wait=wait,
                                      chat=chat, info=info)
        else:  # a provider given by its command: the prompt as it is, no session, no tools
            if not spec.get("command"):
                raise calls.CommandError(i18n.t("provider_not_configured", name=provider))
            answer = calls.call_command(provider, spec, model, job["name"].partition("@")[2], prompt, job["timeout"],
                                        wait, chat=True)
    except base.UsageLimit as e:  # a limit is not a lost session: the same call would meet it again
        info["resume_failed"] = False
        until = e.until
        error = str(e) if is_server else i18n.t("quota_hit", name=provider, time=time.strftime("%H:%M", time.localtime(until)))
    except calls.QuotaError as e:
        until, error = e.until, str(e)
    except (base.CallError, calls.CommandError, ollama.OllamaError) as e:
        error = str(e)
    except Exception as e:  # noqa: BLE001 - reported as the turn's error
        error = f"{type(e).__name__}: {e}"
    finally:
        if live:
            live.close()
    if error is not None:
        _outdated(adapter, job)
        result()
        _write(Path(job["error"]), error)
        if until is not None and job.get("quota"):
            _write(Path(job["quota"]), json.dumps({"until": until}))
        return 1
    out.finish(answer)
    result()
    seen = adapter.usage_seen(stdout) if cli else None
    if seen and job.get("home"):
        usage.remember(Path(job["home"]), adapter.id, seen)
    if log and not cli:
        livelog.append(log, answer.rstrip() + "\n")
    _write(Path(job["answer"]), answer)
    return 0


def _with_tools(job: dict, spec: dict, prompt: str, model: str, out: toolstream.ChatOutput, log: Path | None) -> str:
    """The turn of a local model that has the chat's folder or the user's connections (local_agent.py). chat["context"]: the tokens
    that the model may use."""
    from mehteran import connections, i18n, local_agent, ollama
    from mehteran.folder_tools import Files
    from mehteran.providers import folder_news
    chat, end = job["chat"], time.time() + job["timeout"]
    messages, options = chat["messages"], spec.get("options") or {}
    needed = sum(len(m["content"]) for m in messages) // ollama.CHARS_PER_TOKEN
    context = min(chat["context"], -(-max(TOOL_CONTEXT, needed * 2 + 4096) // 1024) * 1024)
    chars = context * ollama.CHARS_PER_TOKEN
    calls = None
    if chat.get("tools"):
        calls = connections.Calls.of(chat["tools"]["list"])
    files = Files(chat["folder"], chat["access"] == "edit", chars // 5) if chat["access"] != "chat" else None
    asked = " ".join([m["content"] for m in messages if m["role"] == "user"][-3:-1] + [prompt])

    def ask(so_far: list[dict], tools: list[dict]) -> tuple[str, list[dict], str]:
        out.tool_ended()
        left = end - time.time()
        if left <= 1:
            raise base.CallError(i18n.t("no_answer_in_time", seconds=int(job["timeout"])))
        if spec.get("api") == "ollama":
            return ollama.step(model, so_far, tools, context, left, options, out.text)
        return adapters.ADAPTERS["openai-local"].step(spec.get("url", ""), model, so_far, tools, left, out.text)

    def used(name: str) -> None:
        out.tool(connections.PREFIX + name if calls and calls.has(name) else name)
        if log:
            livelog.append(log, f"· tool: {name}\n")

    try:
        answer = local_agent.run(ask, messages, local_agent.Tools(files, calls, asked, chars), chars * 3 // 5, used,
                                 lambda: folder_news.take(chat["news"]) if chat.get("news") else "")
    finally:
        if calls:
            calls.close()
    if not answer:
        raise base.CallError(i18n.t("ollama_empty", name=job["name"]))
    return answer


def _outdated(adapter, job: dict) -> None:
    """The agent of a card is not as it was in its trial (its version, or it did not ask): the card counts as not tried again."""
    if getattr(adapter, "outdated", False) and job.get("home"):
        from mehteran import agents
        try:
            agents.outdated(adapter.id, Path(job["home"]))
        except (OSError, ValueError):
            pass  # the call was refused all the same, and the next one is too


def _agent(job: dict, log: Path | None, prefix: str) -> dict | None:
    """An agent step's browser (job["agent"]: mcp_file, tools, hosts): the guard stops the step when it leaves its
    sites, and writes each browser action to the live log; "opened" knows whether any page opened."""
    spec = job.get("agent")
    if not spec:
        return None
    from mehteran import browser
    check, opened = browser.guard(spec["hosts"]), browser.Opened()

    def guard(line: str) -> str | None:
        opened.feed(line)
        stop, action = check(line)
        if action and log:
            livelog.append(log, "".join(f"{prefix}» {a}\n" for a in action.splitlines()), stamp=True)
        return stop
    return {"mcp_file": spec["mcp_file"], "tools": spec["tools"], "guard": guard, "opened": opened}


def _adapter_call(job: dict, spec: dict, prompt: str, log: Path | None, prefix: str) -> int:
    """One call through an adapter: the tool's output goes to the live log as it arrives (toolstream.py)."""
    from mehteran import usage
    from mehteran.i18n import t
    adapter = adapters.adapter_of(spec)
    provider, model, effort = adapters.split(job["name"])
    if log:
        livelog.append(log, f"{prefix}--- {job['name']}: {adapter.program} ---\n")
    live = toolstream.LiveOutput(log, [], prefix, stream_json=adapter.stream_json) if log else None
    shown, stdout = "", ""
    agent = _agent(job, log, prefix)
    try:
        answer, stdout = base.run(adapter, spec, model, effort, prompt, job["timeout"], live.feed if live else None,
                                  default_wait=job["cfg"]["general"].get("quota_wait_minutes", 30) * 60, agent=agent)
        if agent and (problem := agent["opened"].problem()):
            raise base.CallError(problem)
    except base.UsageLimit as e:
        _write(Path(job["error"]), t("quota_hit", name=provider, time=time.strftime("%H:%M", time.localtime(e.until))))
        if job.get("quota"):
            _write(Path(job["quota"]), json.dumps({"until": e.until}))
        return 1
    except base.CallError as e:
        _outdated(adapter, job)
        _write(Path(job["error"]), str(e))
        return 1
    except Exception as e:  # noqa: BLE001 - reported to the engine as the node's error
        _write(Path(job["error"]), f"{type(e).__name__}: {e}")
        return 1
    finally:
        if live:
            shown = live.close()
    seen = adapter.usage_seen(stdout)
    if seen and job.get("home"):  # the tool's own usage report (Claude Code's rate_limit_event), for the usage page
        usage.remember(Path(job["home"]), adapter.id, seen)
    _write(Path(job["answer"]), answer)
    if log and not toolstream.same_text(shown, answer):  # the answer was not shown while the tool ran
        livelog.append(log, answer.rstrip() + "\n")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
