"""The programs that start many MCP servers: uvx (uv, for servers in Python) and npx (Node.js). The page of a server says "uvx …" or
"npx …", and a computer without them cannot start it. connections.py then names this local tool, and the user installs it with one
button (or in the Setup tab, or with `mehter install-local programs`).

- Only what is missing is installed, into <code folder>/.runtime/uv and .runtime/node, which are on the PATH of Mehteran
  (common/runtime.py bin_dirs); nothing changes for the other programs of the computer.
- uv: the release of VERSION from GitHub, checked against the SHA-256 sums below. Node.js: the latest LTS release, as for Codex
  (common/runtime.py install_node).
"""

from __future__ import annotations

import functools
import shutil
from pathlib import Path

from . import paths
from .common import runtime
from .i18n import t
from .localtools import ToolError, dir_size, disk_free, exe, install_archive, platform_key, program_version

VERSION = "0.14.0"
RELEASE = f"https://github.com/astral-sh/uv/releases/download/{VERSION}/"
FILES = {  # of the release, with the sums that it publishes
    ("darwin", "arm64"): ("uv-aarch64-apple-darwin.tar.gz", "9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1"),
    ("darwin", "x64"): ("uv-x86_64-apple-darwin.tar.gz", "07fdb9ee2c47f75a690aa112499a47795d16f4d4c6003e1fb039d129a7f75f45"),
    ("linux", "arm64"): ("uv-aarch64-unknown-linux-gnu.tar.gz", "8c02faed8eca1fba99194a9ee56c4795ff78d894bb28559cc2898257d7a88fef"),
    ("linux", "x64"): ("uv-x86_64-unknown-linux-gnu.tar.gz", "5ef099434875a9c9178db4c6d058b829f9b0619aaf9258ee38dec848acc216b9"),
    ("windows", "arm64"): ("uv-aarch64-pc-windows-msvc.zip", "8499027486706f43a068b484e8ff22cc2eafe84d9207da46de848832544ff404"),
    ("windows", "x64"): ("uv-x86_64-pc-windows-msvc.zip", "4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f"),
}
SIZES = {"uv": 17_000_000, "node": 56_000_000}  # the downloads, about
BRINGS = {"uv": "uv", "uvx": "uv", "node": "node", "npm": "node", "npx": "node"}


@functools.lru_cache(maxsize=8)
def _version(path: str, changed: int) -> str:
    """The version that the program says; the Setup page asks each second while something is installed. changed: its time, for a new one."""
    return program_version(Path(path)) or ""


def _found(name: str) -> tuple[str | None, str]:
    path = shutil.which(name)
    return path, _version(path, Path(path).stat().st_mtime_ns) if path else ""


def _missing(what: str) -> bool:
    if what == "uv":
        return not shutil.which("uvx")
    return not shutil.which("npx") or int(_found("node")[1].partition(".")[0] or 0) < runtime.MIN_NODE


def brings(command: list[str]) -> bool:
    """Would install() help a server with this command: it starts with one of these programs, and that is missing here or too old."""
    what = BRINGS.get(command[0].lower().removesuffix(".exe").removesuffix(".cmd"))
    return what is not None and _missing(what)


def status() -> dict:
    missing = [what for what in SIZES if _missing(what)]
    base, found = paths.runtime(), {"uv": _found("uv"), "Node.js": _found("node")}
    versions = [f"{name} {version}" for name, (path, version) in found.items() if path]
    own = [folder for folder in (base / "uv", base / "node") if folder.is_dir()]
    return {"id": "programs", "name": "uv, Node.js", "installed": not missing, "source": "mehteran" if own else "system" if versions else None,
            "version": ", ".join(versions), "pinned_version": VERSION, "path": found["uv"][0] or found["Node.js"][0],
            "size": sum(dir_size(folder) or 0 for folder in own) or None, "download_size": sum(SIZES[what] for what in missing or SIZES),
            "install_dir": str(base), "disk_free": disk_free(base)}


def install() -> None:
    base = paths.runtime()
    if _missing("uv"):
        name, checksum = FILES.get(platform_key(), ("", ""))
        if not name:
            raise ToolError(t("tool_install_failed", name="uv"))
        print(t("tool_downloading", name="uv", version=VERSION, file=name), flush=True)
        install_archive(RELEASE + name, checksum, base / "uv")
        if not (base / "uv" / exe("uvx")).is_file():
            raise ToolError(t("tool_install_failed", name="uv"))
        print(t("tool_installed", name="uv", version=VERSION, path=base / "uv"), flush=True)
    if _missing("node"):
        runtime.install_node(base.parent)
        if not shutil.which("npx", path=str(runtime.node_bin_dir(base.parent))):
            raise ToolError(t("node_install_failed"))
