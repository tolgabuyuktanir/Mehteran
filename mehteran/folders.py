"""The folder picker of the pages (ui/folders.js): the folders inside a folder, the places to start from, a new folder.

Only names of folders are given, never of files. A browser cannot tell a page the path of a folder that the user picks,
so the local server lists them. What may be done in the chosen folder is checked where it is used (chat.py, projects.py,
history.py).
"""

from __future__ import annotations

import os
import stat
from pathlib import Path

from . import projects
from .common import system
from .engine import RunError
from .i18n import t

MAX_FOLDERS = 1000


def _hidden(entry: os.DirEntry) -> bool:
    """What the system's own file manager does not show as a folder: hidden ones, and programs on a Mac."""
    if entry.name.startswith((".", "$")) or (system.IS_MAC and entry.name.lower().endswith(".app")):
        return True
    return system.IS_WINDOWS and bool(entry.stat(follow_symlinks=False).st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN)


def _is_folder(entry: os.DirEntry) -> bool:
    try:
        return entry.is_dir() and not _hidden(entry)
    except OSError:
        return False


def places(home: Path) -> list[dict]:
    """[{id, path}]: the user's folders that exist, the last folder of the projects, and the drives on Windows."""
    user = Path.home()
    found = [("home", user), *((name.lower(), user / name) for name in ("Desktop", "Documents", "Downloads")),
             ("projects", Path(projects.load(home)["root"]))]
    if system.IS_WINDOWS:
        found += [("drive", Path(f"{letter}:\\")) for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ"]
    return [{"id": name, "path": str(path)} for name, path in found if path.is_dir()]


def listing(home: Path, value="") -> dict:
    """{path, parent, missing, problem, folders: [{name, path}], more, places}. value: a path, "" for the user's home
    folder. missing: there is no such folder, and the nearest one above it is shown."""
    wanted = path = projects.folder_path(value or str(Path.home()))
    while not path.is_dir() and path != path.parent:
        path = path.parent
    names, problem = [], None
    try:
        with os.scandir(path) as entries:
            names = sorted((entry.name for entry in entries if _is_folder(entry)), key=lambda name: (name.casefold(), name))
    except PermissionError:
        problem = t("folder_no_permission")
    except OSError as e:
        problem = t("project_folder_failed", error=e.strerror or type(e).__name__)
    return {"path": str(path), "parent": str(path.parent) if path != path.parent else "", "missing": path != wanted,
            "problem": problem, "folders": [{"name": name, "path": str(path / name)} for name in names[:MAX_FOLDERS]],
            "more": len(names) > MAX_FOLDERS, "places": places(home)}


def create(value, name) -> dict:
    """{path} of the new folder `name` in the folder `value`."""
    path = projects.folder_path(value) / projects.folder_name(name)
    try:
        path.mkdir()
    except FileExistsError:
        raise RunError([t("folder_exists")]) from None
    except OSError as e:
        raise RunError([t("project_folder_failed", error=e.strerror or type(e).__name__)]) from None
    return {"path": str(path)}
