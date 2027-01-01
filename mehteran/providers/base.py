"""What every AI tool adapter has, and the one call of a command-line tool (run).

An adapter (one module per tool in this package) says how Mehteran calls the tool: the program and Mehteran's own
safe flags, how the prompt goes in, how the answer and a usage limit come out, which environment variables would
bill an API account, where the text goes (vendor), the billing kind, the context size and the default number of
calls at once.

A chat turn (mehteran/chat.py) is the same call with other flags: chat_argv, chat_stdin and chat_parse next to argv,
stdin and parse. `chat` is the job's chat object: "access" ("chat": no tools, as a workflow call; "read" and "edit":
the tool works in the user's folder with the user's own configuration), "folder", "cwd", "system" (the persona),
"session" ({"id", "resume"}: the tool's own stored conversation) and "unattended" (a scheduled turn: nobody reads
along, so a tool leaves out what could send folder content away). chat_access names the levels a tool can do. For a level
where Adapter.acp gives an answer, the turn goes over the Agent Client Protocol (acp.py) and not through these three.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import threading
import time
from pathlib import Path

SYSTEM_PROMPT = "You are a careful analyst. Follow the instructions in the user message exactly and output only what is requested."

# Environment variables that make a tool bill an API account instead of the user's subscription. The worker drops
# all of them, and gives a tool back its own ones only when the user allowed "API key (billed)" for it.
BILLED_KEYS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CODEX_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY",
               "GOOGLE_API_KEY")

BILLING_KINDS = ("subscription", "free", "local", "api_key")

CUT_PROMPT_FROM = 40  # a chat prompt shorter than this ("ok") is not cut out of an error text: it would damage it


class CallError(Exception):
    """The call failed; the message is shown on the step."""


class UsageLimit(CallError):
    """The tool reported a usage limit; until: epoch seconds when it resets."""

    def __init__(self, message: str, until: float):
        super().__init__(message)
        self.until = until


class Adapter:
    id = ""
    name = ""                 # what the user sees ("Claude Code")
    vendor = ""               # where the prompt goes ("Anthropic")
    tool: str | None = None   # the mehteran.common.tools id (install, sign-in, model list)
    program = ""              # the command
    billing = "subscription"  # the billing kind when signed in normally (BILLING_KINDS)
    keys: tuple = ()          # the BILLED_KEYS that this tool reads
    efforts: tuple = ()       # thinking levels it takes
    models: tuple = ()        # offered when the tool cannot list its models
    fast_model = ""           # auto:fast / auto:strong use these when the entry of the model order names no model
    strong_model = ""
    context = 200_000         # tokens the model takes in (an estimate for the run form)
    concurrency = 2           # calls at once over all runs (the user may change it)
    local = False             # the text stays on this computer
    stream_json = False       # stdout is JSON events (mehteran/toolstream.py shows their text)
    only_acp = False          # every call goes over acp(), a workflow call too
    cli = True                # False: Mehteran calls an HTTP API itself (Ollama)
    access_tool = ""         # the local tool (Setup) that opens folders to a chat of this tool, when it is not there yet
    slow_forget = False       # forget() starts a program
    chat_tools = False        # a chat turn of this tool may use the user's connections (mehteran/connections.py)
    chat_access: tuple = ("chat",)  # the access levels of a chat turn that this tool can do ("chat", "read", "edit"); not of a model without a tool (cli = False): agents.access()
    chat_commands = False     # with "edit" it can run commands that the user allows (providers/command_guard.py)
    chat_sandbox = False      # the chat's switch "sandbox" decides whether its commands run in a sandbox (docs/decisions/0002-command-sandbox.md)
    chat_runs_unasked = False  # with "edit" it runs commands in its own sandbox without a question, and cannot work without them
    chat_auto_checked = False  # in "auto" a safety check of its own reviews the commands, so they need no question
    chat_manual = False       # it can wait for the user before each file change (the mode "manual" of command_guard.py)

    # --- the call ---
    def argv(self, model: str, effort: str, out_file: Path) -> list[str]:
        raise NotImplementedError

    def agent_argv(self, model: str, effort: str, out_file: Path, mcp_file: Path, tools: list[str]) -> list[str] | None:
        """The command of an agent step (ai.agent): the tool with only the MCP server of mcp_file and only the
        named tools of it. None: this tool cannot run agent steps."""
        return None

    def stdin(self, prompt: str) -> str:
        return prompt

    def parse(self, code: int, stdout: str, stderr: str, out_file: Path) -> tuple[str, str]:
        """(answer, error text) of one call."""
        text = out_file.read_text(encoding="utf-8") if out_file.exists() else stdout
        return (text.strip() if code == 0 else ""), stderr

    # --- a chat turn ---
    def chat_argv(self, model: str, effort: str, out_file: Path, chat: dict) -> list[str] | None:
        """The command of a chat turn. This default is the workflow command: no tools, no session of the tool's own
        (the earlier turns come in the prompt). None: this tool cannot do chat["access"]."""
        return self.argv(model, effort, out_file) if chat.get("access", "chat") == "chat" else None

    def acp(self, chat: dict) -> dict | None:
        """The ACP agent of a chat turn (acp.py): {"argv", "env" (added to the guarded environment), "mode", "effort" (the
        id of its option for the thinking level), "new" (more fields of session/new), "apart" (True: it does not open the
        user's folder itself)}. None: the turn uses chat_argv."""
        return None

    def chat_stdin(self, prompt: str, chat: dict) -> str:
        return self.stdin(prompt)

    def chat_parse(self, code: int, stdout: str, stderr: str, out_file: Path, chat: dict) -> tuple[str, str, dict]:
        """(answer, error text, info) of a chat turn. info: "session" (the id of the tool's stored conversation, "" when
        it keeps none), "model" (the full name of the model that ran, where the tool says it), "resume_failed" (the tool does not know the session it was asked to continue), and
        optionally "denied" (names of tools that were refused) and "blocked" (a command was refused because of the chat's sandbox)."""
        answer, error = self.parse(code, stdout, stderr, out_file)
        return answer, error, {"session": "", "resume_failed": False}

    def started(self, line: str) -> str:
        """The id of the conversation that the tool stores for this call, when this line of stdout names it ("" else)."""
        return ""

    def forget(self, conversation: str) -> None:
        """Removes a conversation that the tool stored (started) and that no call continues."""

    def limit_until(self, stdout: str) -> float | None:
        """When the tool's own output says that a usage limit was hit: until when. None otherwise."""
        return None

    def usage_seen(self, stdout: str) -> dict | None:
        """The tool's own usage report in its output (Claude Code's rate_limit_event), or None."""
        return None

    # --- the Setup tab ---
    def list_models(self) -> list[str]:
        from ..common import tools
        return tools.list_models(self.tool) if self.tool else list(self.models)

    def login(self) -> dict:
        """{signed_in, info, billing}: billing is what a call would use now (BILLING_KINDS)."""
        from ..common import tools
        signed_in, info = tools.login_status(self.tool)
        return {"signed_in": signed_in, "info": info, "billing": self.billing}

    def model_is_local(self, model: str) -> bool:
        return self.local


def guarded_env(adapter_keys: tuple, allow_api_key: bool, base: dict | None = None) -> dict:
    """The environment for a tool: without the API keys that would bill an account, except the tool's own ones
    when the user allowed "API key (billed)" for it."""
    env = dict(os.environ if base is None else base)
    for key in BILLED_KEYS:
        if not (allow_api_key and key in adapter_keys):
            env.pop(key, None)
    return env


def without_secrets(env: dict) -> dict:
    """For a program that nobody here knows: what the names call a key, a token or a password is not its business, nor an address with a sign-in
    in it ("https://user:password@host")."""
    secret = re.compile(r"KEY|TOKEN|SECRET|PASSW|PASSPH|CREDENTIAL|(^|_)(PASS|AUTH|PAT)(_|$)|_PWD$")
    return {key: value for key, value in env.items()
            if key == "SSH_AUTH_SOCK" or not secret.search(key.upper()) and not re.search(r"://[^/\s@]+@", value)}  # that one names a socket, no secret


class Stopped(CallError):
    """guard() stopped the call (an agent step left its sites); the message says why."""


def _stream(argv: list, stdin: str, timeout: float, cwd: Path, env: dict, on_output,
            guard=None, live_input=None) -> tuple[int, str, str]:
    """Runs argv with stdin; each line of stdout goes to on_output(line) as it arrives (an error there never stops
    the call). Raises subprocess.TimeoutExpired after timeout seconds (the tool is killed). guard(line) -> a reason
    or None: a reason kills the tool at once and raises Stopped."""
    from ..common.system import hidden_window
    proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            encoding="utf-8", errors="replace", cwd=cwd, env=env, **hidden_window())
    out, err = [], []
    stopped: list[str] = []

    def write_input() -> None:
        try:
            with proc.stdin:
                proc.stdin.write(stdin)
                if live_input:
                    proc.stdin.flush()
                    for line in live_input.lines():
                        proc.stdin.write(line)
                        proc.stdin.flush()
        except OSError:  # the tool ended without reading all of it
            pass

    def read_output() -> None:
        with proc.stdout:
            read_lines()

    def read_lines() -> None:
        for line in proc.stdout:
            out.append(line)
            if live_input:
                live_input.observe(line)
            reason = guard(line) if guard else None
            if reason and not stopped:
                stopped.append(reason)
                from ..common import system
                system.stop_tree(proc.pid)  # the tool and the browser server it started
            if on_output:
                try:
                    on_output(line)
                except Exception:  # noqa: BLE001 - a live log must never break the call
                    pass

    def read_error() -> None:
        with proc.stderr:
            err.append(proc.stderr.read())

    readers = [threading.Thread(target=read_output, daemon=True),
               threading.Thread(target=read_error, daemon=True)]
    for thread in [threading.Thread(target=write_input, daemon=True), *readers]:
        thread.start()
    def kill() -> None:
        from ..common import system
        if system.IS_WINDOWS:  # a .cmd wrapper: killing it alone leaves the tool running
            system.stop_tree(proc.pid)
        proc.kill()
        proc.wait()

    deadline = time.monotonic() + timeout
    try:
        for thread in readers:
            thread.join(max(0.0, deadline - time.monotonic()))
        if any(thread.is_alive() for thread in readers):
            kill()
            raise subprocess.TimeoutExpired(argv, timeout)
        try:
            proc.wait(max(1.0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            kill()
            raise
    except BaseException:  # also the worker's stop (SIGTERM, mehteran/worker.py): the tool has ended when it is raised
        if proc.poll() is None:
            kill()
        raise
    finally:
        if live_input:
            live_input.close()
    if stopped:
        raise Stopped(stopped[0])
    return proc.returncode, "".join(out), "".join(err)


def chat_folder(chat: dict) -> Path:
    """Where the tool of a chat turn works: the user's folder for "read" and "edit" (it must exist), else the
    conversation's own empty folder, which stays so that the tool finds its session again."""
    from ..i18n import t
    if chat.get("access", "chat") != "chat":
        folder = Path(str(chat.get("folder") or ""))
        if not folder.is_absolute() or not folder.is_dir():
            raise CallError(t("chat_folder_missing", folder=str(folder)))
        return folder
    cwd = Path(str(chat.get("cwd") or ""))
    if not cwd.is_absolute():
        raise CallError(t("chat_folder_missing", folder=str(cwd)))
    cwd.mkdir(parents=True, exist_ok=True)
    return cwd


def run(adapter: Adapter, spec: dict, model: str, effort: str, prompt: str, timeout: float, on_output=None,
        default_wait: float = 1800, agent: dict | None = None, chat: dict | None = None,
        info: dict | None = None) -> tuple[str, str]:
    """_run, and a conversation that the tool stored for the call (Adapter.started) is removed when the call fails,
    runs out of time or is stopped: no call continues it. The one that a chat turn was asked to continue stays."""
    started: list[str] = []

    def feed(line: str) -> None:
        if not started:
            found = adapter.started(line)
            if found:
                started.append(found)
        if on_output:
            on_output(line)

    try:
        return _run(adapter, spec, model, effort, prompt, timeout, feed, default_wait, agent, chat, info)
    except BaseException:
        session = (chat or {}).get("session") or {}
        if started and started[0] != (str(session.get("id") or "") if session.get("resume") else ""):
            adapter.forget(started[0])
            if info is not None and info.get("session") == started[0]:
                info["session"] = ""
        raise


def _run(adapter: Adapter, spec: dict, model: str, effort: str, prompt: str, timeout: float, on_output,
         default_wait: float, agent: dict | None, chat: dict | None, info: dict | None) -> tuple[str, str]:
    """One call of a command-line tool, in an empty temporary folder (it sees no project or instruction files) and
    with the guarded environment. Returns (answer, stdout). Raises UsageLimit or CallError.

    spec: the provider's settings frozen with the run: "program" (a list that replaces the program, for the tests),
    "api_key" (the user allowed "API key (billed)"). agent: {"mcp_file", "tools", "guard"} for an agent step: the
    tool gets that MCP server and those tools only, and guard(line) may stop it (Stopped).

    chat: a chat turn (see the module text): the adapter's chat command, in chat_folder(chat). info is filled with
    what chat_parse found (also when the call fails). A reply is never taken for a usage limit by its words, and a
    short prompt is not cut out of an error text: both rules are for long workflow prompts."""
    from ..common.calls import ACCOUNT_REFUSED, is_quota_message, quota_wait_seconds
    from ..i18n import t
    from ..common.system import resolve
    # ignore_cleanup_errors: on Windows a folder still in use cannot be removed; that must not hide the call's result
    with tempfile.TemporaryDirectory(prefix="mehteran-call-", ignore_cleanup_errors=True) as tmp:
        out_file = Path(tmp) / "output.txt"
        cwd = Path(tmp) / "empty"
        cwd.mkdir()
        server = adapter.acp(chat) if chat is not None and chat.get("access", "chat") in adapter.chat_access else None
        if chat is None and adapter.only_acp:
            if agent:
                raise CallError(t("agent_needs_claude", name=adapter.name))
            chat_call = {"access": "chat", "cwd": str(cwd), "system": SYSTEM_PROMPT}  # the empty folder of this call, no tools
            server = adapter.acp(chat_call)
            argv = server["argv"]
        elif server:
            chat_call, argv, cwd = chat, server["argv"], chat_folder(chat)
        elif chat is not None:
            argv = adapter.chat_argv(model or spec.get("model") or "", effort, out_file, chat) \
                if chat.get("access", "chat") in adapter.chat_access else None
            if argv is None:
                raise CallError(t("chat_access_unsupported", name=adapter.name))
            cwd = chat_folder(chat)
        elif agent:
            argv = adapter.agent_argv(model or spec.get("model") or "", effort, out_file, Path(agent["mcp_file"]),
                                      agent["tools"])
            if argv is None:
                raise CallError(t("agent_needs_claude", name=adapter.name))
        else:
            argv = adapter.argv(model or spec.get("model") or "", effort, out_file)
        program = spec.get("program")
        if isinstance(program, list) and program:
            argv = [*program, *argv[1:]]
        argv = resolve(argv)
        env = guarded_env(adapter.keys, spec.get("api_key") is True)
        if server and server.get("card"):
            env, server = without_secrets(env), {**server, "start": str(Path(tmp) / "empty")}
        try:
            if server:
                from . import acp
                code, stdout = 0, ""
                answer, error, found = acp.turn({**server, "argv": argv}, {**env, **server.get("env", {})}, cwd, chat_call,
                                                model or spec.get("model") or "", effort, prompt, timeout, on_output)
            else:
                stdin = adapter.stdin(prompt) if chat is None else adapter.chat_stdin(prompt, chat)
                live_input = None
                if adapter.id == "claude" and chat and chat.get("live_input"):
                    from .claude_input import LiveInput
                    live_input = LiveInput(Path(chat["live_input"]))
                code, stdout, stderr = _stream(argv, stdin, timeout, cwd, env, on_output,
                                               agent.get("guard") if agent else None, live_input)
        except subprocess.TimeoutExpired:
            raise CallError(t("no_answer_in_time", seconds=int(timeout))) from None
        except FileNotFoundError:
            raise CallError(t("command_not_found", command=argv[0])) from None
        if chat is None and not server:
            answer, error = adapter.parse(code, stdout, stderr, out_file)
        elif not server:
            answer, error, found = adapter.chat_parse(code, stdout, stderr, out_file, chat)
        if chat is not None and info is not None:
            info.update(found)
    answer = (answer or "").strip()
    until = adapter.limit_until(stdout)
    failed = code != 0 or not answer
    # The prompt may be echoed in the error output; its text must not count as a limit message.
    message = error + "\n" + (stdout if failed and not adapter.stream_json else "")
    if chat is None or len(prompt) >= CUT_PROMPT_FROM:
        message = message.replace(prompt, "")
    message = "\n".join(message.strip().splitlines()[-20:])
    by_words = failed or (chat is None and len(answer) < 300)  # a short chat reply may be about "rate limits"
    if until is None and by_words and is_quota_message(message if failed else answer, failed):
        until = time.time() + quota_wait_seconds(message if failed else answer, default_wait)
    if until is not None and (failed or len(answer) < 300):
        raise UsageLimit(message or "usage limit", until)
    if failed:
        refused = ACCOUNT_REFUSED.search(message)
        if refused:  # retrying cannot help: the account must change
            raise CallError(t("account_refused", name=adapter.id, reason=refused.group(0)))
        raise CallError(message[-500:] or t("empty_answer", code=code))
    return answer, stdout
