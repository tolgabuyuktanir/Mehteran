"""Sharing a workflow as a file, and the preview shown before a shared file is imported.

The shared file is the workflow's own YAML with two top-level fields that the schema allows: based_on (the
built-in template it is, or the one it was made from) and author (an optional name). The preview shows everything
that the file would do here before it is added: its steps and their prompts, its inputs, the models and local tools it
needs, and its problems. The workflow check (schema.check) refuses credentials in any field, as for every import.
"""

from __future__ import annotations

import json
import re
from urllib.parse import urlsplit

from . import estimate, i18n, needs, schema, step_tools, templates, urlfetch, yamlio
from .nodes import REGISTRY

AUTHOR_LIMIT = 80
FETCH_MAX_BYTES = 256 * 1024
YAML_MEDIA_TYPES = frozenset({"text/plain", "text/yaml", "application/yaml", "application/x-yaml",
                              "application/octet-stream"})
HTML_MEDIA_TYPES = frozenset({"text/html", "application/xhtml+xml"})
HTML_START = re.compile(rb"\A(?:\xef\xbb\xbf)?\s*(?:<!doctype\s+html\b|<html\b)", re.I)
GIST_ID_RE = re.compile(r"[0-9a-fA-F]{8,64}")
AUDIO = {"mp3", "wav", "m4a", "ogg", "opus", "flac", "aac", "mp4", "webm", "mov", "mkv"}
IMAGES = {"png", "jpg", "jpeg", "tif", "tiff"}


def raw_workflow_url(url: str) -> str:
    """Rewrites common GitHub and Gist share links to their raw file URL; leaves other addresses unchanged."""
    parts = urlsplit(url)
    if parts.scheme.lower() != "https" or not parts.hostname or parts.port is not None:
        return url
    host = parts.hostname.lower()
    segments = [p for p in parts.path.split("/") if p]
    if host in ("github.com", "www.github.com") and len(segments) >= 5 and segments[2] == "blob":
        owner, repo = segments[0], segments[1]
        rest = "/".join(segments[3:])
        return f"https://raw.githubusercontent.com/{owner}/{repo}/{rest}"
    if host == "gist.github.com" and len(segments) >= 2 and GIST_ID_RE.fullmatch(segments[1]):
        user, gist_id = segments[0], segments[1]
        if len(segments) == 2:
            if parts.fragment.startswith("file-"):
                raise urlfetch.FetchError(i18n.t("import_url_gist_file"))
            return f"https://gist.githubusercontent.com/{user}/{gist_id}/raw"
        if len(segments) == 3 and GIST_ID_RE.fullmatch(segments[2]):
            if parts.fragment.startswith("file-"):
                raise urlfetch.FetchError(i18n.t("import_url_gist_file"))
            return f"https://gist.githubusercontent.com/{user}/{gist_id}/raw/{segments[2]}"
        if segments[2] == "raw":
            rest = "/".join(segments[2:])
            return f"https://gist.githubusercontent.com/{user}/{gist_id}/{rest}"
    return url


def fetch_workflow(url: str) -> str:
    """Downloads a workflow YAML text from an https:// address with SSRF, size, media-type and UTF-8 checks."""
    if not isinstance(url, str) or not url.strip():
        raise urlfetch.FetchError(i18n.t("import_url_missing"))
    raw = url.strip()
    try:
        scheme = urlsplit(raw).scheme.lower()
    except ValueError:  # for example "https://[::1" (an open bracket)
        raise urlfetch.FetchError(urlfetch.url_problem(raw) or i18n.t("import_url_missing")) from None
    if scheme != "https":
        raise urlfetch.FetchError(i18n.t("import_url_https", url=raw[:200]))
    problem = urlfetch.url_problem(raw)
    if problem:
        raise urlfetch.FetchError(problem)
    target = raw_workflow_url(raw)
    final, media, _charset, body = urlfetch.fetch(target, https_only=True)
    if urlsplit(final).scheme.lower() != "https":
        raise urlfetch.FetchError(i18n.t("import_url_https", url=final[:200]))
    if len(body) > FETCH_MAX_BYTES:
        raise urlfetch.FetchError(i18n.t("import_url_too_large", limit=FETCH_MAX_BYTES // 1024))
    kind = (media or "").split(";", 1)[0].strip().lower()
    if kind in HTML_MEDIA_TYPES:
        raise urlfetch.FetchError(i18n.t("import_url_html"))
    if kind not in YAML_MEDIA_TYPES:
        raise urlfetch.FetchError(i18n.t("import_url_type", type=kind or "-"))
    if b"\x00" in body:
        raise urlfetch.FetchError(i18n.t("import_url_binary"))
    try:
        text = body.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise urlfetch.FetchError(i18n.t("import_url_binary")) from None
    if any(ord(ch) < 32 and ch not in "\t\n\r" for ch in text):
        raise urlfetch.FetchError(i18n.t("import_url_binary"))
    if HTML_START.match(body[:512]):
        raise urlfetch.FetchError(i18n.t("import_url_html"))
    if not text.strip():
        raise urlfetch.FetchError(i18n.t("import_url_empty"))
    return text


def _set_line(text: str, key: str, value: str) -> str:
    """The YAML text with one top-level "key: value" line (replaced, or added after the id line)."""
    text = re.sub(rf"^{key}:[^\n]*\n?", "", text, flags=re.M)
    line = f"{key}: {json.dumps(value, ensure_ascii=False)}"  # a JSON string is a YAML double-quoted scalar
    out, count = re.subn(r"^(id: [^\n]*)$", lambda m: f"{m.group(1)}\n{line}", text, count=1, flags=re.M)
    return out if count else f"{line}\n{text}"


def share_text(source: str, template_id: str, home, author: str = "") -> tuple[str, str]:
    """(file name, text) of the shared file "<id>.mehteran.yaml"."""
    text = templates.read(source, template_id, home)
    try:
        wf = schema.parse(text)
    except schema.WorkflowError as e:
        raise templates.TemplateError(e.messages()) from None
    if source == "builtin":
        version = wf.data.get("version")
        text = _set_line(text, "based_on", f"builtin:{template_id}" + (f"@{version}" if version is not None else ""))
    author = " ".join(str(author or "").split())[:AUTHOR_LIMIT]
    if author:
        text = _set_line(text, "author", author)
    try:
        schema.parse(text)
    except schema.WorkflowError as e:  # an author that looks like a credential, for example
        raise templates.TemplateError(e.messages()) from None
    return f"{template_id}.mehteran.yaml", text


def _prompts(wf: schema.Workflow) -> list[dict]:
    """Every instruction-like text of the steps: the multi-line fields and the texts for a person."""
    out = []
    for node_id in wf.order:
        node = wf.nodes[node_id]
        node_type = REGISTRY[node["type"]]
        for key, spec in node_type.config.items():
            value = (node.get("config") or {}).get(key)
            if spec.widget != "area" and spec.kind != "localized" and key != "question":
                continue
            text = i18n.localized(value) if isinstance(value, dict) else value
            if isinstance(text, str) and text.strip():
                out.append({"node": node_id, "label": node.get("label"), "type": node["type"], "field": key,
                            "field_label": spec.label, "text": text})
    return out


def _local_tools(wf: schema.Workflow) -> list[str]:
    """The local tools of the Setup tab that this workflow can need: typst, pandoc, ocr, speech."""
    need = []
    formats = set()
    for spec in wf.inputs.values():
        if spec["type"] == "file":
            formats |= set(spec.get("formats", schema.FILE_FORMATS))
    for node in wf.nodes.values():
        config = node.get("config") or {}
        if node["type"] == "document.export":
            chosen = set(config.get("formats") or ["md"])
            if "pdf" in chosen:
                need.append("typst")
            if "epub" in chosen or ("docx" in chosen and config.get("converter") == "pandoc"):
                need.append("pandoc")
        if node["type"] == "video.make":
            need.append("typst")
        if node["type"] == "document.extract" and config.get("ocr") == "always":
            need.append("ocr")
    if formats & IMAGES:
        need.append("ocr")
    if formats & AUDIO:
        need.append("speech")
    return list(dict.fromkeys(need))


def preview(text: str, home, cfg: dict) -> dict:
    """What the import would add, for the preview drawer. Problems do not raise: they are part of the answer."""
    try:
        data = yamlio.load(text) if len(text) <= 1_000_000 else None
    except yamlio.YAMLError:
        data = None
    data = data if isinstance(data, dict) else {}
    out = {"id": data.get("id") if isinstance(data.get("id"), str) else "", "name": data.get("name"),
           "description": data.get("description"), "author": data.get("author"), "based_on": data.get("based_on"),
           "version": data.get("version"), "valid": False, "problems": []}
    try:
        wf = schema.parse(text)
    except schema.WorkflowError as e:
        out["problems"] = e.messages()
        return out
    found = estimate.estimate(wf, {}, cfg, home=home)
    out.update({"valid": True, "graph": wf.graph(), "input_specs": list(wf.inputs.values()),
                "outputs": wf.data.get("outputs") or [], "prompts": _prompts(wf), "local_tools": _local_tools(wf),
                "connections": list(step_tools.wanted(wf, "connections")), "skills": list(step_tools.wanted(wf, "skills")),
                "cards": [str(why) for why in dict.fromkeys(needs.missing_cards(wf, home).values())],  # models of the sender's computer (cards.py)
                "models": found["models"], "reads_web": any(s["type"] == "url" for s in wf.inputs.values()),
                "exists": any(templates._path(source, wf.id, home).exists() for source in templates.SOURCES)})
    return out
