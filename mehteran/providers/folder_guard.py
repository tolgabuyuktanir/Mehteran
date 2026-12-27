"""A PreToolUse hook of a Claude Code chat turn with access "edit": usage `python -I folder_guard.py <folder>`.

Claude Code gives the tool call as JSON on stdin ({"tool_name", "tool_input", "cwd", ...}). A file tool (Write, Edit,
MultiEdit, NotebookEdit) whose path is outside <folder> is refused: exit code 2, the reason on stderr goes back to
the model. Any other call passes (exit 0). The path is compared after symlinks are resolved, so a link inside the
folder that points outside is refused too, and so is a path in a folder that the undo does not look into (UNSEEN, the
SKIP of checkpoints.py, and a cache folder): the user would not see that change. An input that cannot be read is refused: the guard fails closed.

Why a hook: an allow rule "Write" in the user's own Claude settings allows a Write on every path, and a deny rule
cannot refuse the paths outside the folder and keep the ones inside. A hook runs before the permission rules
(claude.py). Standard library only: it runs with -I, outside the package.
"""

import json
import os
import sys

FILE_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
UNSEEN = {".remember", ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache",
          ".ruff_cache", ".tox", ".next", ".nuxt", ".gradle", ".ds_store", "thumbs.db", "cachedir.tag"}


def inside(path: str, folder: str) -> bool:
    real, root = os.path.realpath(path), os.path.realpath(folder)
    return os.path.normcase(real) == os.path.normcase(root) or \
        os.path.normcase(real).startswith(os.path.normcase(root.rstrip(os.sep)) + os.sep)


def unseen(path: str, folder: str) -> bool:
    """True for a path inside folder whose change the undo would not see. Names are compared without case (macOS)."""
    root, at = os.path.realpath(folder), os.path.realpath(path)
    parts = os.path.relpath(at, root).split(os.sep)
    return any(part.lower() in UNSEEN for part in parts) or \
        any(os.path.exists(os.path.join(root, *parts[:n], "CACHEDIR.TAG")) for n in range(1, len(parts)))


def main() -> int:
    try:
        folder = sys.argv[1]
        call = json.load(sys.stdin)
        if call.get("tool_name") not in FILE_TOOLS:
            return 0
        given = call.get("tool_input") or {}
        path = given.get("file_path") or given.get("notebook_path")
        if not isinstance(path, str) or not path:
            raise ValueError("no path")
        path = os.path.join(call.get("cwd") or folder, os.path.expanduser(path))
        if inside(path, folder):
            if not unseen(path, folder):
                return 0
            sys.stderr.write(f"Refused: {path} is in a folder of git, of installed packages or of a cache. "
                             "Its changes could not be undone.\n")
            return 2
        sys.stderr.write(f"Refused: {path} is outside the folder of this chat ({folder}). Write only inside it.\n")
    except Exception:  # noqa: BLE001 - an input the guard cannot read is refused
        sys.stderr.write("Refused: the file path of this call could not be checked.\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
