"""Codex CLI: the user's ChatGPT plan.

A workflow call and a chat with access "chat": `codex exec` with --sandbox read-only, --ephemeral (no session files),
--ignore-user-config (no $CODEX_HOME/config.toml: no MCP servers or profiles of the user), --skip-git-repo-check, --color
never, -o <file> (the last message). The prompt goes on stdin. No session of Codex's own: the earlier turns come in the
prompt, and the answer is shown when the call ends.

A chat with access "read" or "edit", or with connections (acp): codex-acp (codex_acp.py) with the user's Codex, seen with Codex CLI 0.167.0:
- Mode "read-only": Codex's sandbox refused each write and command that writes. Mode "workspace-write": files inside the
  folder were written without a question, a write outside was asked for (acp.py refuses it). Never the package's own
  default mode "agent", where a model approves the questions.
- CODEX_CONFIG: the folder is "untrusted". Without it codex-acp trusts every folder that the user has not decided on,
  and Codex then starts the MCP servers and the hooks that a downloaded project names in its .codex/config.toml. The
  network and other writable folders of the user's own sandbox settings are closed, and /tmp; the user's temporary folder
  ($TMPDIR) stays open: the shell needs it.
- A chat with connections and access "chat": the conversation's own empty folder, mode "read-only", no shell, no
  web, no plugins, apps or hooks, and the MCP servers of the user's own Codex settings are off (seen: one that was on was
  started with the session, one with enabled = false was not). Without the list of those servers there is no turn.
- In a folder the user's own Codex plugins and MCP servers work; what Codex asks about them is refused (acp.allowed).
- The sandbox of a chat (chat["sandbox"], docs/decisions/0002-command-sandbox.md): Codex's own sandbox above already keeps the
  network closed and the writes in the folder (and $TMPDIR). With the chat's sandbox on, a request to run a command outside
  it ("sandboxed": an "execute" question) is refused without a card; with it off the card decides, as before. Not covered:
  Codex's sandbox lets a command read any file, Mehteran's data folder too. Its documentation names a "deny" for paths only in
  the permission profiles (Beta), which cannot be used together with sandbox_mode / sandbox_workspace_write; not tried."""

from __future__ import annotations

import functools
import json
import shutil
import subprocess
from pathlib import Path

from . import acp
from .base import Adapter


@functools.cache  # a model call has a process of its own (worker.py)
def own_servers(program: str) -> tuple | None:
    """The names of the MCP servers in the user's Codex settings; None when Codex does not tell them."""
    from ..common.system import hidden_window, resolve
    try:
        found = json.loads(subprocess.run(resolve([program, "mcp", "list", "--json"]), stdin=subprocess.DEVNULL, capture_output=True,
                                          text=True, encoding="utf-8", timeout=20, **hidden_window()).stdout)
        return tuple(str(server["name"]) for server in found)
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        return None


class Codex(Adapter):
    id, name, vendor, tool, program = "codex", "Codex CLI (ChatGPT)", "OpenAI", "codex", "codex"
    keys = ("CODEX_API_KEY", "OPENAI_API_KEY")
    efforts = ("low", "medium", "high", "xhigh")
    fast_model, strong_model = "", ""
    slow_forget = True
    chat_sandbox = True
    chat_runs_unasked = True  # it reads files with commands too: without its shell tool it sees none

    @property
    def access_tool(self) -> str:
        from .. import codex_acp
        return "" if codex_acp.ready() else "codex-acp"

    @property
    def chat_access(self) -> tuple:
        from .. import codex_acp
        return ("chat", "read", "edit") if codex_acp.ready() else ("chat",)

    @property
    def chat_commands(self) -> bool:
        from .. import codex_acp
        return codex_acp.ready()

    @property
    def chat_tools(self) -> bool:
        from .. import codex_acp
        return codex_acp.ready()

    def argv(self, model: str, effort: str, out_file: Path) -> list[str]:
        argv = [self.program, "exec", "--sandbox", "read-only", "--ephemeral", "--ignore-user-config",
                "--skip-git-repo-check", "--color", "never", "-o", str(out_file)]
        if model:
            argv += ["--model", model]
        if effort:
            argv += ["-c", f"model_reasoning_effort={effort}"]
        return argv

    def acp(self, chat: dict) -> dict | None:
        from .. import codex_acp
        only_tools = chat.get("access", "chat") == "chat"
        if only_tools and not (chat.get("tools") and self.chat_tools):
            return None
        given = Path(chat["cwd"] if only_tools else chat["folder"])
        folder = given.resolve()
        servers = own_servers(self.program) if only_tools else ()
        config = {"projects": {str(path): {"trust_level": "untrusted"} for path in (given, folder, *folder.parents)
                               if path in (given, folder) or (path / ".git").exists()},
                  "sandbox_workspace_write": {"network_access": False, "writable_roots": [], "exclude_slash_tmp": True},
                  **({"features": {"shell_tool": False, "plugins": False, "apps": False, "hooks": False},
                      "mcp_servers": {name: {"enabled": False} for name in servers or ()}} if only_tools else {}),
                  **({"web_search": "disabled"} if only_tools or chat.get("unattended") else {})}
        mode = "workspace-write" if chat["access"] == "edit" else "read-only"
        return {"problem": "Codex did not list its MCP servers (codex mcp list)." if servers is None else "", "sandboxed": True,
                "argv": [str(codex_acp.node()[0] or "node"), str(codex_acp.script())], "mode": mode, "effort": "reasoning_effort",
                "env": {"CODEX_PATH": shutil.which(self.program) or self.program, "NO_BROWSER": "1", "INITIAL_AGENT_MODE": mode,
                        "CODEX_CONFIG": json.dumps(config)},
                "new": {"systemPrompt": {"mode": "append", "content": [{"type": "text", "text": chat["system"]}]}}
                if chat.get("system") else {}}

    def started(self, line: str) -> str:
        return acp.started(line)

    def forget(self, conversation: str) -> None:
        from ..common.system import hidden_window, resolve
        if acp.SESSION_ID.match(conversation or ""):
            try:
                subprocess.run(resolve([self.program, "delete", conversation]), stdin=subprocess.DEVNULL, capture_output=True,
                               timeout=20, **hidden_window())
            except (OSError, subprocess.TimeoutExpired):
                pass

    def login(self) -> dict:
        """`codex login status` names the mode: "Logged in using ChatGPT" or "... using an API key"."""
        out = super().login()
        if "api key" in str(out.get("info") or "").lower():
            out["billing"] = "api_key"
        return out
