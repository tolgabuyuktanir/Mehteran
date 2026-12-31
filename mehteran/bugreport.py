"""Builds an editable bug report from local diagnostics and the latest failed run."""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import textwrap
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from urllib.parse import quote

from . import __version__, i18n, livelog, paths, providers, usage
from .common import system, tools
from .i18n import t

CHECK_TIMEOUT = 2
EMAIL_CHARS = r"\w.!#$%&'*+/=?^`{|}~-"
EMAIL = re.compile(rf"(?<![{EMAIL_CHARS}])[{EMAIL_CHARS}]+@[\w.-]+\.[^\W\d_]{{2,}}")
URL_QUERY = re.compile(r"""(\b[a-z][a-z0-9+.-]*://[^\s<>"'?#]*)\?[^\s<>"']*""", re.I)
URL_USER = re.compile(r"""(\b[a-z][a-z0-9+.-]*://)[^\s<>"'/@]+@""", re.I)  # a user name and password in an address
NAMED_SECRET = re.compile(
    r"""((?<![\w-])[\w-]*(?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|"""
    r"""secret(?:[_-]?(?:access[_-]?)?key)?|private[_-]?key|password|passwd|passphrase|pwd)"""
    r"""["']?\s*[:=]\s*)(?:\[hidden\]|"[^"\n]*"|'[^'\n]*'|[^\s,;\]}]+)""", re.I)
HEADER = re.compile(r"""((?<![\w-])(?:(?:proxy-)?authorization|(?:set-)?cookie)["']?\s*[:=]\s*)[^\n]+""", re.I)  # the whole line
PEM = re.compile(r"-----BEGIN ([A-Z ]*PRIVATE KEY)-----.*?(?:-----END \1-----|\Z)", re.S)
PEM_END = re.compile(r"(?:^[ \t]*[A-Za-z0-9+/=]{16,}[ \t\r]*\n)*(?:^[ \t]*[A-Za-z0-9+/=]{1,15}[ \t\r]*\n)?^[ \t]*-----END [A-Z ]*PRIVATE KEY-----", re.M)  # its start was cut off
VERSION = re.compile(r"\b\d+\.\d+(?:\.\d+)?(?:[-+][A-Za-z0-9.-]+)?\b")

# The doctor uses a longer timeout in the terminal. Run each check in its own process so the report can stop
# it, including its CLI, at the shorter deadline. The worker only returns the help check or a usage boolean.
DOCTOR_CHECK = """
import json, sys
from mehteran import doctor, usage
check = sys.argv[1]
value = bool(usage.codex_limits()) if check == "codex-usage" else doctor.check_options(doctor.adapters.ADAPTERS[check])
print(json.dumps(value))
"""


def _command(argv: list[str], cwd: Path) -> tuple[int | None, str]:
    """Runs a diagnostic command with a short deadline, including on a stuck subcommand."""
    try:
        with subprocess.Popen(system.resolve(argv), cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace",
                              **system.new_process_group()) as proc:
            try:
                output, _ = proc.communicate(timeout=CHECK_TIMEOUT)
                return proc.returncode, output
            except subprocess.TimeoutExpired:
                system.stop_tree(proc.pid)
                if proc.poll() is None:
                    proc.kill()
    except OSError:
        pass
    return None, ""


def _installation() -> str:
    root = paths.REPO
    if (root / ".git").exists():
        return t("bug_report_install_git")
    npm_launcher = shutil.which("mehteran") if os.environ.get("npm_command") else None
    if npm_launcher and (Path(npm_launcher).resolve().parent.parent / "mehteran.tar.gz").is_file():
        return "npm"
    # Both npm and GitHub unpack a git archive. A default GitHub folder name suggests a zip download.
    if re.fullmatch(r"Mehteran-(?:main|\d+\.\d+\.\d+)", root.name) and not (root / "website").exists():
        return t("bug_report_install_zip")
    return t("bug_report_unknown")


def _signed_in(tool: str, program: str) -> bool | None:
    if tool == "claude":
        code, output = _command([program, "auth", "status"], tools.HOME)
        if code is None:
            return None
        try:
            data = json.loads(output)
        except ValueError:
            return None
        result = data.get("loggedIn") if isinstance(data, dict) else None
        return result if isinstance(result, bool) else None
    if tool == "codex":
        code, _ = _command([program, "login", "status"], tools.HOME)
        if code == 0 or tools.codex_has_credentials():
            return True
        return None if code is None else False
    if tool == "antigravity":
        return tools.agy_signed_in()
    try:
        auth = tools._gemini_auth_type()
        if auth == "oauth-personal":
            return (tools.GEMINI_DIR / "oauth_creds.json").exists()
        if auth in (None, "gemini-api-key"):
            if os.environ.get("GEMINI_API_KEY"):
                return True
            if (tools.GEMINI_DIR / ".env").exists():
                return None  # A key may be stored there. Leave the file unread.
    except (AttributeError, OSError, ValueError):
        return None
    return False


def _check(check: str):
    code, output = _command([sys.executable, "-c", DOCTOR_CHECK, check], paths.REPO)
    return json.loads(output) if code == 0 else None


def _diagnostics(home: Path) -> tuple[list[str], list[str]]:
    """Returns rows for the known tools and the doctor's checks."""
    catalog = {tool: spec for tool, spec in tools.TOOLS.items() if spec["provider"]}
    installed = {tool: shutil.which(spec["command"]) for tool, spec in catalog.items()}
    adapters = [a for a in providers.ADAPTERS.values() if getattr(a, "cli", True) and a.program and shutil.which(a.program)]
    with ThreadPoolExecutor(max_workers=16) as pool:
        versions = {tool: pool.submit(_command, [program, "--version"], tools.HOME)
                    for tool, program in installed.items() if program}
        sign_ins = {tool: pool.submit(_signed_in, tool, program) for tool, program in installed.items() if program}
        options = {a.id: pool.submit(_check, a.id) for a in adapters}
        codex = pool.submit(_check, "codex-usage") if "codex" in options else None
    cached = usage._read_json(home / "configurations" / "usage.json").get("claude") if "claude" in options else None
    rows = []
    for tool, spec in catalog.items():
        output = versions[tool].result()[1].strip().splitlines() if tool in versions else []
        match = VERSION.search(output[0]) if output else None
        version = match.group() if match else t("bug_report_unknown")
        present = t("bug_report_yes" if installed[tool] else "bug_report_no")
        signed_in = sign_ins[tool].result() if tool in sign_ins else False
        status = t("bug_report_unknown" if signed_in is None else "bug_report_yes" if signed_in else "bug_report_no")
        rows.append("- " + t("bug_report_tool_row", tool=spec["name"], installed=present,
                             version=version, signed_in=status))
    checks = []
    for adapter in adapters:
        result = options[adapter.id].result()
        if not result or not result[0]:
            message = t("doctor_no_help", program=adapter.program)
        elif result[1]:
            message = t("doctor_options_missing", options=", ".join(result[1]))
        else:
            message = t("doctor_options_ok")
        checks.append(f"- {adapter.name}: {message}")
        if adapter.tool == "claude":
            checks.append(f"- {adapter.name}: " + t("bug_report_usage_cached" if cached else "bug_report_usage_no_cache"))
        if adapter.tool == "codex" and codex:
            found = codex.result()
            key = "bug_report_check_unavailable" if found is None else "doctor_usage_ok" if found else "doctor_codex_no_log"
            checks.append(f"- {adapter.name}: " + t(key))
    return rows, checks


def _failed_run(home: Path, database: Path) -> list[str]:
    try:
        with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.5)) as db:
            row = db.execute("""
                SELECT runs.id, runs.workflow_id, nodes.node_id, COALESCE(nodes.error, runs.error)
                FROM runs LEFT JOIN nodes ON nodes.run_id = runs.id AND nodes.node_id = (
                    SELECT node_id FROM nodes WHERE run_id = runs.id AND status IN ('failed', 'rejected')
                    ORDER BY finished DESC, node_id LIMIT 1)
                WHERE runs.status = 'failed' AND runs.trashed_at IS NULL
                ORDER BY COALESCE(runs.finished, runs.created) DESC, runs.id DESC LIMIT 1
            """).fetchone()
    except sqlite3.Error:
        return [t("bug_report_history_unavailable")]
    if not row:
        return [t("bug_report_no_failure")]
    run, workflow, step, error = row
    log = ""
    if step:
        executions = home.resolve() / "executions"
        expected = executions / run / "nodes" / step / livelog.NAME
        path = paths.inside(executions, run, "nodes", step, livelog.NAME)
        if path == expected and path.is_file():
            try:
                with path.open("rb") as stream:
                    log = "\n".join(_redact(stream.read(livelog.LIMIT).decode("utf-8", "replace")).splitlines()[-40:])  # first whole: a key may begin above
            except OSError:
                pass
    # Indented Markdown blocks keep errors and logs readable even when they contain markup.
    return [f"- {t('bug_report_workflow')}: {workflow}",
            f"- {t('bug_report_step')}: {step or t('bug_report_unknown')}", "",
            f"### {t('bug_report_error')}", "", textwrap.indent(_redact(error or t("bug_report_unknown")), "    "), "",
            f"### {t('bug_report_log')}", "", textwrap.indent(log, "    ") if log else t("bug_report_no_log")]


def _redact(text: str) -> str:
    text = URL_USER.sub(r"\1[hidden]@", URL_QUERY.sub(r"\1", text))
    text = HEADER.sub(r"\1[hidden]", PEM.sub("[hidden]", text))
    text = NAMED_SECRET.sub(r"\1[hidden]", livelog.redact(text))
    text = EMAIL.sub("[hidden]", text)
    homes = {str(Path.home()), str(Path.home().resolve()), Path.home().as_posix()}
    for home in sorted(homes, key=len, reverse=True):
        if len(home) > 1:
            for value in {home, home.replace("\\", "\\\\"), quote(home, safe="/:"), quote(home, safe="")}:
                text = re.sub(re.escape(value), "~", text, flags=re.I)
    return text


def report(home: Path, database: Path) -> str:
    """Returns a redacted Markdown report for the interface to show before sharing."""
    rows, checks = _diagnostics(home)
    version = platform.mac_ver()[0] or platform.release()
    os_name = "macOS" if system.IS_MAC else platform.system()
    lines = [t("bug_report_redaction"), "", f"## {t('bug_report_system')}", "",
             f"- Mehteran: {__version__}", f"- {t('bug_report_installation')}: {_installation()}",
             f"- {t('bug_report_os')}: {os_name} {version}", f"- {t('bug_report_cpu')}: {platform.machine()}",
             f"- Python: {platform.python_version()}", f"- {t('bug_report_language')}: {i18n.current()}",
             "", f"## {t('bug_report_tools')}", "", *rows,
             "", f"## {t('bug_report_doctor')}", "", *(checks or [t("bug_report_no_checks")]),
             "", f"## {t('bug_report_failed_run')}", "", *_failed_run(home, database)]
    return PEM_END.sub("    [hidden]", _redact("\n".join(lines))) + "\n"
