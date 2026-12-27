"""The part that lets Codex work in a folder: codex-acp, which speaks the Agent Client Protocol (providers/acp.py) and
starts the Codex CLI that is installed already.

@agentclientprotocol/codex-acp at the version and integrity sums of codex_acp_lock/package-lock.json, installed only when
the user asks (the Setup tab, the chat, `mehter install-local codex-acp`) with `npm ci --ignore-scripts` into
<code folder>/.runtime/codex-acp. --omit=optional leaves out the package's own copy of Codex (about 390 MB): CODEX_PATH
names the installed one, which must be at least the package's minimumCodexVersion. It needs Node.js.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import paths
from .browser import node, npm
from .i18n import t
from .localtools import ToolError, dir_size, disk_free, run

VERSION = "2.18.0"
LOCK_DIR = Path(__file__).resolve().parent / "codex_acp_lock"
DOWNLOAD_SIZE = 4_000_000  # the 24 packages, about
TIMEOUT = 600
NAME = "Codex ACP"


def prefix() -> Path:
    return paths.runtime() / "codex-acp"


def script() -> Path:
    return prefix() / "node_modules" / "@agentclientprotocol" / "codex-acp" / "dist" / "index.js"


def installed_version() -> str | None:
    try:
        return json.loads((script().parent.parent / "package.json").read_text(encoding="utf-8")).get("version")
    except (OSError, ValueError):
        return None


def ready() -> bool:
    return installed_version() == VERSION and node()[0] is not None


def status() -> dict:
    program, _ = node()
    version = installed_version()
    return {"id": "codex-acp", "name": NAME, "installed": version == VERSION, "source": "mehteran" if version else None,
            "version": version, "pinned_version": VERSION, "path": str(script()) if version else None,
            "size": dir_size(prefix()), "download_size": DOWNLOAD_SIZE, "install_dir": str(prefix()),
            "disk_free": disk_free(prefix()), "node": str(program) if program else None}


def install() -> None:
    program, _ = npm()
    if program is None:
        raise ToolError(t("codex_acp_needs_node"))
    target = prefix()
    target.mkdir(parents=True, exist_ok=True)
    for name in ("package.json", "package-lock.json"):
        shutil.copyfile(LOCK_DIR / name, target / name)
    code, errors = run([str(program), "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--omit=dev", "--omit=optional"],
                       None, TIMEOUT, cwd=target)
    if code != 0 or installed_version() != VERSION:
        raise ToolError(t("tool_install_failed", name=NAME) + (f"\n{errors.strip()}" if errors.strip() else ""))
    print(t("tool_installed", name=NAME, version=VERSION, path=script()), flush=True)
