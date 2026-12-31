"""The commands of a chat turn that may work in a folder ("Work in a folder": access "edit" with commands "ask" or "auto").

Each command that a model wants to run is decided here (decide()):
- A command that names Mehteran's data folder is refused: the keys of the connections are there (connection-keys.json).
- A command that the user allowed for always (`allowed`, kept by the project or the chat) runs.
- Nobody reads along with an unattended turn (a schedule): any other command is refused.
- "auto": a simple command that is known to be harmless runs (known_safe(): reading commands and "git add", "git commit" and
  the like, inside the folder). For any other command there is no list of dangerous ones, for it cannot be complete: Claude Code
  decides with the safety check of its own auto mode (run() gives no decision; claude.py starts it in that mode), and the user is
  asked where Claude Code would ask (its PermissionRequest hook), where it is not in that mode, and for a path that may lead to
  Mehteran's data folder (reaches_home()). A tool without such a check (Agent Client Protocol) asks the user.
- "ask" and "manual": the user is asked.
"manual" asks for each file change too (edit_question(); "always" on one allows the other changes of that turn: spec "edits_ok").
The page calls the modes "Manual" (manual), "Accept edits" (ask) and "Auto" (auto).

Asking (ask()): the question is a file <asks>/<id>.ask ({id, kind, command, cwd, tool, pattern, preview, created}; kind "command" or
"edit", whose command is the file's path and preview a part of the change); the chat page shows it as a
card (chat.Chats.state) and the user's answer comes back as <id>.answer ({"choice": "once" | "always" | "deny"}, chat.Chats.approve).
No answer within the time of the spec, or a file <asks>/stop (the turn ended or was stopped), is a refusal.

Who calls it: Claude Code runs this file as a PreToolUse hook (in "auto" as a PermissionRequest hook too) of the shell tools (`python -I command_guard.py <spec>`, claude.py)
and gets the decision as JSON on stdout; the Agent Client Protocol (acp.py) calls decide() and ask() in the worker's process.
The spec is a JSON file of the turn: {"mode", "allowed", "asks", "home", "folder", "unattended", "seconds", "edits_ok", "no_commands"}.
Standard library only: it runs with -I, outside the package. A failure refuses the command (fail closed).
"""

import fnmatch
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time

MODES = ("manual", "ask", "auto")  # from the narrowest
SECONDS = 600          # how long a question waits for the user
POLL = 0.3
COMMAND_CHARS = 4000   # of a command in a question
PREVIEW_CHARS = 1500   # of a file change in a question
MAX_WALK = 50_000     # folders of a repository that are looked through for another one in it
MAX_ALLOWED = 200      # patterns that a project or a chat keeps
SHELL_TOOLS = ("Bash", "PowerShell")
FILE_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
# A command with one of these does more than one thing: an "always" pattern allows it only when it is the same command.
_COMPOUND = re.compile(r"[;&|`<>\n\r]|\$\(")
_WORD = re.compile(r"[a-z][a-z0-9:_-]*\Z")
_UNPLAIN = re.compile(r"[\\'\"$*?{}\[\]~]")  # what a shell would change in an argument
# A prefix pattern ("always allow") never allows one of these.
ALWAYS_ASK = re.compile(r"(^|[\s;&|(/])(sudo|su|doas|shutdown|reboot|mkfs|dd|scp|sftp|ftp|rsync|nc|ncat|ssh)(\s|$)"
                        r"|\bgit\b.*\s(push|clean)\b|\b(npm|yarn|pnpm|cargo|twine|gem)\s+publish\b|(^|[\s;&|(])gh\s"
                        r"|\brm\s+(.*\s)?-[a-z]*[rf]|\brm\s+(.*\s)?--(recursive|force)\b|\s-delete\b|\b(curl|wget)\b.*\|\s*(ba|z)?sh\b"
                        r"|\bcurl\b.*\s(-T|--upload-file|-d|--data[a-z-]*|-F|--form)\b|\bwget\b.*--post|\bchmod\b.*\s-R\b|\bchown\b"
                        r"|\bRemove-Item\b.*-Recurse|\b(Invoke-WebRequest|Invoke-RestMethod|iwr|irm)\b", re.I)
# Flags that make a program run another program, delete files, or work on another folder or file: a prefix pattern never
# allows them (also written together with their value, as -O'sh -c x' or -C/other).
EXEC_FLAGS = re.compile(r"\s(-[cCeEfoO]|--?(exec|execdir|ok|delete|pre|upload-pack|receive-pack|config|output|eval|prefix|"
                        r"directory|file|makefile|git-dir|work-tree|open-files-in-pager))(\s|=|$|\S)", re.I)


def norm(command) -> str:
    """A simple command with its spaces made single, for a comparison. A compound one stays as it is (a line end or a quoted
    space may be part of what it does)."""
    text = str(command or "").strip()
    return text if _COMPOUND.search(text) or "'" in text or '"' in text else " ".join(text.split())


def pattern_of(command: str) -> str:
    """What "always allow" keeps for a command. A program with its subcommand words and more arguments gives a prefix
    pattern ending in " *" ("npm test *", "git status *"). Any other command is kept whole and allows only itself: a
    compound command, and a program with only other arguments ("rm -rf x")."""
    text = norm(command)
    words = text.split(" ")
    if _COMPOUND.search(text) or len(words) == 1:
        return text
    kept = [words[0]]
    for word in words[1:3]:
        if not _WORD.match(word):
            break
        kept.append(word)
    pattern = " ".join(kept) + " *"
    return pattern if len(kept) > 1 and matches(text, pattern) else text  # a prefix pattern must allow this command itself


def matches(command: str, pattern: str, exact: bool = False) -> bool:
    """True when `pattern` allows the command: the same command, or for a prefix pattern ("npm test *") the prefix with more
    arguments, no other command, nothing of ALWAYS_ASK and no flag that runs or deletes something else (EXEC_FLAGS).
    exact: only the same command (an unattended turn)."""
    text, pattern = norm(command), norm(pattern)
    if not pattern:
        return False
    if pattern.endswith(" *") and not _COMPOUND.search(pattern[:-2]):
        prefix = pattern[:-2]
        if text == prefix:
            return True
        if exact or not text.startswith(prefix + " "):
            return False
        # More arguments only as plain words: no flag (a denylist misses bundled and shortened ones, as git's "--outp"), no
        # quote, escape, variable, glob or home sign, no other command.
        extra = text[len(prefix) + 1:].split(" ")
        return not _COMPOUND.search(text) and not _UNPLAIN.search(text) and not ALWAYS_ASK.search(text) \
            and not EXEC_FLAGS.search(text) and not any(word.startswith("-") for word in extra)
    return text == pattern


def clean_allowed(value) -> list:
    """A checked list of patterns, without repeats, at most MAX_ALLOWED."""
    if not isinstance(value, list):
        return []
    out = []
    for item in value:
        text = norm(item) if isinstance(item, str) and len(item) <= COMMAND_CHARS else ""
        if text and text not in out:
            out.append(text)
    return out[-MAX_ALLOWED:]


# --- what "auto" runs without a question --------------------------------------------------------------------------------
# program -> the flags it may have. A flag that is not here is asked: it may write, follow links or run a program.
SAFE_PROGRAMS = {
    "pwd": (), "ls": ("-l", "-a", "-A", "-la", "-al", "-lh", "-lah", "-1", "-t", "-lt", "-h"), "cat": ("-n",), "head": ("-n",),
    "tail": ("-n",), "wc": ("-l", "-w", "-c"), "grep": ("-n", "-i", "-c", "-l", "-E", "-F", "-v", "-w", "-in", "-nE", "-nF")}
SAFE_GIT = {
    "status": ("-s", "--short", "-b", "--branch", "-sb", "--porcelain", "-uall", "-uno"),
    "diff": ("--stat", "--cached", "--staged", "--name-only", "--name-status", "--shortstat", "--numstat", "--check", "--no-color"),
    "log": ("--oneline", "--stat", "--graph", "--all", "--decorate", "--name-only", "-p", "-n", "--no-color"),
    "show": ("--stat", "--oneline", "--name-only", "--name-status", "--no-color"),
    "branch": ("-a", "-r", "-v", "-vv", "--list", "--all", "--show-current"),
    "rev-parse": ("--abbrev-ref", "--short", "--show-toplevel"), "ls-files": (),
    "add": ("-A", "--all", "-u", "--update", "-N", "-v"), "commit": ("-m", "--message", "-q", "-a", "-am")}
_COUNT = re.compile(r"-\d{1,6}\Z")
_PLAIN = re.compile(r"[A-Za-z0-9_./:=+~-]")  # outside quotes: no shell gives these a meaning of their own (but see words())
# The settings of a repository that start no program. A repository with another one is asked about: a tool that may edit
# files could have written what it starts.
_GIT_KEYS = re.compile(r"(core\.(repositoryformatversion|filemode|bare|logallrefupdates|ignorecase|precomposeunicode|symlinks|autocrlf|"
                       r"eol|safecrlf|quotepath)|(user|branch|init|pull|push|fetch|color)\..*|remote\..*\.(url|pushurl|fetch|tagopt|prune))\Z", re.I)


def words(command: str) -> list | None:
    """The commands of a line, each as the list of its words, or None when a shell could read the line in another way than this.
    Only plain characters, 'text' and "text", and "&&" between commands: no variable, glob, escape, pipe or redirection."""
    text = command.strip()
    if any(char in text for char in "\\`\u2018\u2019\u201a\u201b\u201c\u201d\u201e\0\r"):  # PowerShell takes curly quotes for quotes
        return None
    parts, word, at = [[]], None, 0
    while at < len(text):
        char = text[at]
        if char in "'\"":
            end = text.find(char, at + 1)
            inner = text[at + 1:end]
            # cmd.exe does not know '…': on Windows nothing that it would act on
            if end < 0 or (char == '"' and re.search(r"[$!]", inner)) or (os.name == "nt" and re.search(r"[&|<>^%\n\"]", inner)):
                return None
            word, at = (word or "") + inner, end + 1
            continue
        if char == " " or text.startswith("&&", at):
            if word is not None:
                parts[-1].append(word)
                word = None
            if char == "&":
                parts.append([])
                at += 1
        elif not _PLAIN.match(char) or (char in "~=+:" and word is None) or (char == "~" and word[-1:] in (":", "=", "")):
            return None
        else:
            word = (word or "") + char
        at += 1
    if word is not None:
        parts[-1].append(word)
    return parts if all(parts) else None


def _remote(path: str) -> bool:
    """A network or device path (\\\\host\\share): on Windows only to look at it signs in to that computer."""
    return path.replace("\\", "/").startswith("//")


def _inside(path: str, folder: str) -> bool:
    if _remote(path) and not _remote(folder):  # before the file system is asked
        return False
    real, root = (os.path.normcase(os.path.realpath(p)) for p in (path, folder))
    return real == root or real.startswith(root.rstrip(os.sep) + os.sep)


def _same(path: str, other: str) -> bool:
    return os.path.normcase(os.path.realpath(path)) == os.path.normcase(os.path.realpath(other))


def _own_program(name: str, cwd: str, folder: str) -> bool:
    """The program is the computer's, not a file of the folder that has its name."""
    found = shutil.which(name)
    if not found or not os.path.isabs(found) or _inside(found, folder):
        return False
    return os.name != "nt" or not any(entry.lower().split(".")[0] == name for entry in os.listdir(cwd))  # cmd.exe looks there first


def _failed(error: OSError) -> None:
    raise error


def _link(path: str) -> bool:
    """A symbolic link, or on Windows a junction."""
    return os.path.islink(path) or os.path.normcase(os.path.realpath(path)) != os.path.normcase(
        os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path)))


def _holds_repository(top: str) -> bool:
    """Is there another repository below this one? git looks into it too, with its own settings, also without a .gitmodules. A
    tree that is too large to look through counts as one; a folder that cannot be read raises OSError."""
    for count, (root, folders, files) in enumerate(os.walk(top, onerror=_failed)):
        found = [name for name in (*folders, *files) if name.lower() == ".git"]
        if root == top and found == [".git"]:
            folders[:] = [name for name in folders if name != ".git"]
        elif found:
            return True
        if count >= MAX_WALK:
            return True
    return False


def _own_git_folder(cwd: str, folder: str) -> str:
    """Looked at with plain reads before git starts, for git itself opens what these files name (also on the network): the nearest
    .git from cwd up to the folder is a real folder that points nowhere else. The folder that has it, or "" when it does not hold."""
    at, last = os.path.realpath(cwd), os.path.realpath(folder)
    while not os.path.lexists(os.path.join(at, ".git")):
        if at == last or os.path.dirname(at) == at or os.path.lexists(os.path.join(at, "HEAD")):  # HEAD: maybe a bare repository
            return ""
        at = os.path.dirname(at)
    own = os.path.join(at, ".git")
    if _link(own) or not os.path.isdir(own) or os.path.lexists(os.path.join(at, "HEAD")) \
            or any(os.path.lexists(os.path.join(own, *name)) for name in (("commondir",), ("objects", "info", "alternates"))):
        return ""
    # git passes over a .git that is not whole and takes another one; a link in it leads what git reads and writes elsewhere
    if not os.path.isfile(os.path.join(own, "HEAD")) or not all(os.path.isdir(os.path.join(own, name)) for name in ("objects", "refs")):
        return ""
    for count, (root, folders, files) in enumerate(os.walk(own, onerror=_failed)):
        if count >= MAX_WALK or any(_link(os.path.join(root, name)) for name in (*folders, *files)):
            return ""
    with open(os.path.join(own, "HEAD"), encoding="utf-8", errors="replace") as f:
        if not re.fullmatch(r"(ref: refs/[^\s\0]+|[0-9a-f]{40}|[0-9a-f]{64})\n?", f.read(1000)):
            return ""
    with open(os.path.join(own, "config"), encoding="utf-8", errors="replace") as f:
        return "" if re.search(r"\[\s*include|worktree", f.read(), re.I) else at


def _plain_repository(cwd: str, folder: str) -> bool:
    """git here starts no other program: the repository is inside the folder and has no hook, submodule or setting that does."""
    def git(*args) -> str:
        done = subprocess.run(["git", "-c", "core.fsmonitor=false", *args], cwd=cwd, capture_output=True, encoding="utf-8", timeout=10, check=True,
                              stdin=subprocess.DEVNULL, env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return done.stdout
    try:
        found = _own_git_folder(cwd, folder)
        if not found:
            return False
        env = {**os.environ, "GIT_CEILING_DIRECTORIES": os.path.dirname(found)}  # git looks for no other repository above this one
        top, own, common, hooks = git("rev-parse", "--show-toplevel", "--absolute-git-dir", "--git-common-dir", "--git-path", "hooks").splitlines()
        common = os.path.join(cwd, common)
        if not _same(top, found) or not all(_inside(path, folder) for path in (top, own, common)):
            return False
        if os.path.lexists(os.path.join(top, ".gitmodules")) or _holds_repository(top):
            return False
        hooks = os.path.join(cwd, hooks)
        if os.path.isdir(hooks) and any(not name.endswith(".sample") for name in os.listdir(hooks)):
            return False
        items = git("config", "--list", "--show-scope", "-z").split("\0")
        # "unknown": the file that comes with Apple's git; it names a credential helper, which no command of SAFE_GIT uses
        if not all(scope in ("system", "global", "command") or (scope == "unknown" and item.startswith("credential.")) or _GIT_KEYS.match(item.split("\n")[0]) for scope, item in zip(items[::2], items[1::2])):
            return False
        # last, for it reads the index, which could start the program of a setting: an entry that is another repository
        return not any(line.startswith("160000 ") for line in git("ls-files", "-s", "-z", "--full-name", ":/").split("\0"))
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def known_safe(command: str, folder: str, cwd: str = "") -> bool:
    """True for a line whose every command is on the lists above, works only inside the folder and starts no other program."""
    folder = str(folder or "")
    if not folder or not os.path.isdir(folder):
        return False
    cwd = os.path.join(folder, cwd or "")
    parts = words(command)
    if not parts or not _inside(cwd, folder) or not os.path.isdir(cwd):
        return False
    for name, *rest in parts:
        flags = SAFE_PROGRAMS.get(name)
        if name == "git":
            flags = SAFE_GIT.get(rest[0]) if rest else None
        if flags is None or not _own_program(name, cwd, folder):
            return False
        sub, rest = (rest[0], rest[1:]) if name == "git" else ("", rest)
        if name == "git" and not _plain_repository(cwd, folder):
            return False
        message = False
        values = iter(rest)
        for arg in values:
            if sub == "commit" and arg in ("-m", "--message", "-am"):
                message = next(values, None) is not None
                if not message:
                    return False
            elif arg.startswith("-"):
                if arg not in flags and not (_COUNT.match(arg) and (name in ("head", "tail") or sub == "log")):
                    return False
            elif sub == "branch" or not _inside(os.path.join(cwd, arg), folder):  # "git branch x" makes a branch
                return False
        if sub == "commit" and not message:  # it would open an editor
            return False
    return True


def placed(spec: dict, cwd: str) -> dict:
    """The spec for a command that runs in `cwd`: outside the folder no pattern of "always allow" holds, for the user allowed
    it in the folder."""
    folder = str(spec.get("folder") or "")
    return spec if not cwd or not folder or _inside(os.path.join(folder, cwd), folder) else {**spec, "allowed": []}


def _names_home(command: str, home: str) -> bool:
    """Does the command name Mehteran's data folder? Also with quotes or escapes in its path, and in other letter case. A name
    that a shell builds (a glob, a variable) is not seen here: such a command is always asked."""
    return any(_names_path(text, home) for text in (command, re.sub(r"\\(.)", r"\1", command).replace("'", "").replace('"', "")))


def _names_path(command: str, home: str) -> bool:
    if not home:
        return False
    text = command.replace("\\", "/").lower()
    forms = {home, os.path.realpath(home)}
    user = os.path.expanduser("~")
    forms |= {"~" + form[len(user):] for form in list(forms) if form.startswith(user + os.sep)}
    # its path from the home folder too, as in "$HOME/.local/share/mehteran" or "cd ~ && cat .local/share/mehteran/x"
    forms |= {form[2:] for form in list(forms) if form.startswith("~" + os.sep) and (os.sep in form[2:] or form[2:3] == ".")}
    return any(len(form) > 2 and form.replace("\\", "/").rstrip("/").lower() in text for form in forms)


def reaches_home(command: str, home: str, cwd: str) -> bool:
    """May a path of the command lead to Mehteran's data folder: a pattern that fits it ("~/Library/App*/x"), a link to it, or a
    folder above it ("grep -r key ~")? A path is read from the folder of the command and from each folder that the line changes to
    ("cd a && cat ../x"); a change to a folder that is not written out plainly ("cd", "cd $X", "cd - ", "popd") is asked. A path that
    a program builds is not seen here."""
    if not home:
        return False
    user = os.path.expanduser("~")
    homes = [form.replace("\\", "/").lower().rstrip("/").split("/") for form in {os.path.abspath(home), os.path.realpath(home)}]
    plain = re.sub(r"\\(.)", r"\1", command) if os.sep == "/" else command
    # a quoted or escaped space may belong to a path ("Application\ Support"), or part the words of a script ("sh -c '...'"): both
    kept_spaces = re.sub(r"\\ |\"[^\"]*\"|'[^']*'", lambda found: found[0].replace("\\ ", " ").replace(" ", "\0"), command)
    bare = kept_spaces.replace('"', "").replace("'", "")
    lines = [re.sub(r"\\(.)", r"\1", bare)]
    if os.sep != "/":  # Windows: a backslash parts folders in quotes, and the shell drops it elsewhere; another shell reads it one way everywhere
        exact = re.sub(r"\"[^\"]*\"|'[^']*'", lambda found: found[0].replace("\\", "/"), kept_spaces)
        lines = [bare.replace("\\", "/"), bare.replace("\\", ""), re.sub(r"[\\\"']", "", exact)]
    starts = [cwd]
    for line in lines:
        here = [cwd]
        for found in re.finditer(r"(?<![\w./-])(cd|pushd|popd|-C)(?![\w./-])(?:[ \t]+(?:--[ \t]+)?((?:[A-Za-z]:(?=[\w./])|~)?[\w./@+\0-]+)(?=[ \t]*(?:$|[;&|)\n])))?", line):
            if found[2] and not found[2].startswith("-") and found[1] != "popd":
                target = os.path.expanduser(found[2].replace("\0", " "))
                here = list(dict.fromkeys(here + [os.path.normpath(os.path.join(start, target)) for start in here]))
                if len(here) > 64:  # too many changes to follow
                    return True
            elif found[1] != "-C":  # the home folder, an earlier folder, or one that the shell builds: what follows starts there
                return True
        starts = list(dict.fromkeys(starts + here))
    words_seen = set()
    for text in (plain, kept_spaces):
        text = re.sub(r"\$(HOME\b|\{HOME\})", lambda _: user.replace(" ", "\0"), text.replace('"', "").replace("'", ""))
        words_seen.update(word.replace("\0", " ") for word in re.split(r"[\s;&|<>()`=,]+", text) if word)
    paths = {os.path.normpath(os.path.join(start, os.path.expandvars(os.path.expanduser(word)))) for word in words_seen for start in starts}
    for path in paths:
        for form in {path, os.path.realpath(path)}:
            # what the shell fills in may be anything; an empty last part ("/") is a folder above every other
            parts = [re.sub(r"[$\[{].*", "*", part) for part in form.replace("\\", "/").lower().rstrip("/").split("/")]
            deep = next((i for i, part in enumerate(parts) if "**" in part), len(parts))  # "**" fits any number of folders
            parts = parts[:deep]
            if any(all(fnmatch.fnmatchcase(own, part) for own, part in zip(kept, parts)) for kept in homes):
                return True
    return False


def decide(command: str, spec: dict, cwd: str = "") -> tuple:
    """("allow" | "deny" | "ask", the reason for a refusal). cwd: where the command would run (else the folder)."""
    text = norm(command)
    if not text:
        return "deny", "The command could not be read."
    if spec.get("no_commands"):  # "manual" in a project that runs no command: only its file changes are asked
        return "deny", "Commands are off in this project. Go on without them, or ask the user."
    if len(str(command).strip()) > COMMAND_CHARS:  # the user could not read it whole on the card
        return "deny", f"The command is longer than {COMMAND_CHARS} characters. Write it to a script file in the folder and run that."
    if _names_home(text, str(spec.get("home") or "")):
        return "deny", "Mehteran's data folder holds the user's keys: no command may use it."
    if any(matches(text, pattern, exact=bool(spec.get("unattended"))) for pattern in spec.get("allowed") or []):
        return "allow", ""
    if spec.get("unattended"):
        return "deny", "Nobody can allow a command now: only the commands that the user allowed for always run here."
    if spec.get("mode") == "auto" and known_safe(str(command), spec.get("folder"), cwd):
        return "allow", ""
    return "ask", ""


def edits_asked(spec: dict) -> bool:
    """Does a file change of this turn wait for the user ("manual", until "always" on one of them)?"""
    return spec.get("mode") == "manual" and not spec.get("edits_ok") and not spec.get("unattended")


def edit_preview(given: dict) -> str:
    """A part of a file change for its question: the replaced and the new text of an Edit, the start of a Write."""
    if not isinstance(given, dict):
        return ""
    if isinstance(given.get("new_string"), str):
        text = "".join(f"- {line}\n" for line in str(given.get("old_string") or "").splitlines()) + \
            "".join(f"+ {line}\n" for line in given["new_string"].splitlines())
    elif isinstance(given.get("edits"), list):
        text = "\n".join(f"+ {edit.get('new_string')}" for edit in given["edits"] if isinstance(edit, dict))
    else:
        text = str(given.get("content") or given.get("new_source") or "")
    return text if len(text) <= PREVIEW_CHARS else text[:PREVIEW_CHARS - 1] + "…"


def ask(spec: dict, command: str, cwd: str = "", tool: str = "", kind: str = "command", preview: str = "") -> str:
    """Asks the user and waits: "once", "always", or "" (refused, no answer in time, or the turn ended). kind "edit": command is
    the path of the file that would change."""
    folder = str(spec.get("asks") or "")
    if not folder or not os.path.isdir(folder):
        return ""
    ask_id = secrets.token_hex(8)
    if len(str(command)) > COMMAND_CHARS:
        return ""
    # the command as it runs, not made shorter or simpler: the user approves what they read
    question = {"id": ask_id, "kind": kind, "command": str(command).strip(), "cwd": str(cwd or spec.get("folder") or "")[:1000],
                "tool": str(tool)[:80], "pattern": pattern_of(command) if kind == "command" else "", "preview": preview[:PREVIEW_CHARS],
                "created": time.time()}
    path = os.path.join(folder, ask_id + ".ask")
    staged = path + ".tmp"
    with open(staged, "w", encoding="utf-8") as f:
        json.dump(question, f, ensure_ascii=False)
    os.replace(staged, path)
    answer = os.path.join(folder, ask_id + ".answer")
    end = time.monotonic() + float(spec.get("seconds") or SECONDS)
    choice = ""
    while time.monotonic() < end:
        if os.path.exists(answer):
            try:
                with open(answer, encoding="utf-8") as f:
                    choice = str(json.load(f).get("choice") or "")
            except (OSError, ValueError, AttributeError):
                choice = ""
            break
        if os.path.exists(os.path.join(folder, "stop")):
            break
        time.sleep(POLL)
    _done(path, choice)
    return choice if choice in ("once", "always") else ""


def _done(path: str, choice: str) -> None:
    """Marks the question as answered (or left), so that the page shows it no more."""
    try:
        with open(path[:-len(".ask")] + ".done", "w", encoding="utf-8") as f:
            f.write(choice or "deny")
    except OSError:
        pass


def pending(folder) -> list:
    """The questions that wait for an answer, oldest first."""
    out = []
    try:
        names = sorted(os.listdir(folder)) if folder and os.path.isdir(folder) else []
    except OSError:
        return []
    if "stop" in names:
        return []
    for name in names:
        if not name.endswith(".ask"):
            continue
        base = os.path.join(folder, name[:-len(".ask")])
        if os.path.exists(base + ".answer") or os.path.exists(base + ".done"):
            continue
        try:
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                question = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(question, dict) and isinstance(question.get("id"), str):
            out.append({key: question.get(key) for key in ("id", "kind", "command", "cwd", "tool", "pattern", "preview", "created")})
    return sorted(out, key=lambda q: q.get("created") or 0)


def answer(folder, ask_id: str, choice: str) -> bool:
    """Writes the user's answer; False when that question does not wait any more."""
    if not re.fullmatch(r"[0-9a-f]{16}", ask_id or "") or choice not in ("once", "always", "deny"):
        return False
    base = os.path.join(str(folder), ask_id)
    if not os.path.exists(base + ".ask") or os.path.exists(base + ".answer") or os.path.exists(base + ".done"):
        return False
    staged = base + ".answer.tmp"
    with open(staged, "w", encoding="utf-8") as f:
        json.dump({"choice": choice}, f)
    os.replace(staged, base + ".answer")
    return True


def stop(folder) -> None:
    """The turn ended: a question that still waits is refused."""
    try:
        if folder and os.path.isdir(folder):
            open(os.path.join(str(folder), "stop"), "w").close()
    except OSError:
        pass


def load_spec(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        spec = json.load(f)
    if not isinstance(spec, dict) or spec.get("mode") not in MODES:
        raise ValueError("bad spec")
    return spec


def write_spec(path: str, spec: dict) -> None:
    staged = f"{path}.{secrets.token_hex(4)}.tmp"
    with open(staged, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False)
    os.replace(staged, path)


def run(spec_path: str, call: dict) -> tuple:
    """The decision on one call of Claude Code: ("allow" | "deny" | "" for no decision, reason). A shell call is decided here; a
    file change only waits for the user in "manual" (folder_guard.py keeps it inside the folder either way), and where Claude Code
    itself asks (a PermissionRequest)."""
    spec = load_spec(spec_path)
    requested = call.get("hook_event_name") == "PermissionRequest"
    tool, given = call.get("tool_name"), call.get("tool_input") or {}
    if tool in FILE_TOOLS:
        if requested and spec.get("edits_ok"):
            return "allow", ""
        if not requested and not edits_asked(spec):
            return "", ""
        path = given.get("file_path") or given.get("notebook_path") if isinstance(given, dict) else None
        if not isinstance(path, str) or not path:
            return "deny", "The file of this change could not be read."
        if ask(spec, path, str(call.get("cwd") or ""), str(tool), "edit", edit_preview(given)):
            return "allow", ""
        return "deny", "The user did not allow this file change. Do not make it another way; go on without it, or ask the user."
    if tool not in SHELL_TOOLS:
        return "", ""  # not ours: no decision, the permission rules decide
    command = (call.get("tool_input") or {}).get("command")
    if not isinstance(command, str):
        return "deny", "The command could not be read."
    cwd = str(call.get("cwd") or "")
    verdict, reason = decide(command, placed(spec, cwd), cwd)
    if verdict != "ask":
        return verdict, reason
    if spec.get("mode") == "auto" and call.get("permission_mode") == "auto" and not requested and \
            not reaches_home(command, str(spec.get("home") or ""), cwd or str(spec.get("folder") or "")):
        return "", ""  # the safety check of Claude Code's auto mode decides
    if ask(spec, command, str(call.get("cwd") or ""), str(call.get("tool_name"))):
        return "allow", ""
    return "deny", "The user did not allow this command. Do not run it another way; go on without it, or ask the user."


def main() -> int:
    call = {}
    try:
        call = json.load(sys.stdin)
        verdict, reason = run(sys.argv[1], call)
    except Exception:  # noqa: BLE001 - a call or a spec that cannot be read refuses the command
        verdict, reason = "deny", "Mehteran could not check this command."
    if not verdict:
        return 0
    if isinstance(call, dict) and call.get("hook_event_name") == "PermissionRequest":
        out = {"hookEventName": "PermissionRequest", "decision": {"behavior": verdict, **({"message": reason} if reason else {})}}
    else:
        out = {"hookEventName": "PreToolUse", "permissionDecision": verdict, **({"permissionDecisionReason": reason} if reason else {})}
    sys.stdout.write(json.dumps({"hookSpecificOutput": out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
