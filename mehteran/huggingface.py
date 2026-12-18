"""Hugging Face: finding a model that Ollama can download (a GGUF file) on huggingface.co.

Ollama downloads such a model itself, under the name "hf.co/<user>/<repository>:<tag>" (ollama.py, Pull). This module
only reads the public lists of huggingface.co, and only when the user asks on the Setup tab: the search, the GGUF files
of a repository with their sizes, and the size of one download. No account and no token are used. The address is always
https://huggingface.co; a redirect (a renamed repository) is followed only there.
"""

from __future__ import annotations

import http.client
import json
import re
import urllib.error
import urllib.request
from urllib.parse import quote, urlencode, urlsplit

from .i18n import t
from .localtools import ToolError
from .ollama import GB, HF_HOST, MODEL_RE

SITE = "https://huggingface.co"
TIMEOUT = 15
MAX_BYTES = 8 * 1024 * 1024
MAX_RESULTS = 12
REPO_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}/[A-Za-z0-9][A-Za-z0-9._-]{0,79}\Z")
SHARD_RE = re.compile(r"-\d{5}-of-\d{5}\.gguf\Z", re.I)
# The part of a file name that says how far the model is compressed: "…-Q4_K_M.gguf", "….IQ3_M.gguf", "…-f16.gguf".
QUANT_RE = re.compile(r"(?:^|[-._])((?:UD-)?I?Q\d+(?:_[A-Z0-9]+)*|BF16|FP?16|F32)\.gguf\Z", re.I)
NO_TAG_RE = re.compile(r"Q[345]_K\Z|Q[4-9]_K_L\Z", re.I)  # Hugging Face takes these only as a whole file name


class HuggingFaceError(ToolError):
    def __init__(self, message: str, code: int = 0):
        super().__init__(message)
        self.code = code  # the HTTP status, 0 when there was no answer


class _SameSite(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parts = urlsplit(newurl)
        if (parts.scheme, parts.netloc) != ("https", "huggingface.co"):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _get(path: str):
    request = urllib.request.Request(SITE + path, headers={"User-Agent": "mehteran", "Accept": "application/json"})
    try:
        with urllib.request.build_opener(_SameSite()).open(request, timeout=TIMEOUT) as res:
            body = res.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise HuggingFaceError(t("hf_failed", error="> 8 MB"))
        return json.loads(body)
    except urllib.error.HTTPError as e:
        with e:
            try:
                detail = str(json.loads(e.read(10_000)).get("error") or e)
            except (OSError, ValueError, AttributeError):
                detail = str(e)
        raise HuggingFaceError(t("hf_failed", error=detail[:300]), e.code) from None
    except (OSError, http.client.HTTPException, ValueError) as e:
        raise HuggingFaceError(t("hf_failed", error=getattr(e, "reason", None) or e)) from None


def repo_of(text: str) -> str | None:
    """"user/repository" from a link, from "hf.co/user/repository:tag" or from the name itself; None: search words."""
    text = re.sub(r"\A(?:https?://)?(?:www\.)?(?:huggingface\.co|hf\.co)/", "", text.strip())
    name = "/".join(re.split(r"[?#:]", text)[0].split("/")[:2])
    return name if REPO_RE.match(name) else None


def memory_needed(size: int) -> int:
    """Roughly what running a model file of this size takes, as in ollama.RECOMMENDED: the file and its context."""
    return int(size * 1.2) + GB


def search(words: str) -> list[dict]:
    """[{repo, downloads}]: the most downloaded repositories with GGUF files for these words."""
    found = _get("/api/models?" + urlencode({"search": words, "filter": "gguf", "sort": "downloads", "direction": -1,
                                             "limit": MAX_RESULTS}))
    return [{"repo": m["id"], "downloads": m.get("downloads") or 0} for m in found if isinstance(m, dict)
            and REPO_RE.match(str(m.get("id") or ""))]


def files(repo: str) -> dict:
    """{repo, gated, files: [{name, file, tag, size, ram}], split}: the GGUF files that Ollama can download, smallest first.
    split: how many versions it cannot, because they are cut into several files."""
    data = _get(f"/api/models/{quote(repo)}?blobs=true")
    out, split = [], set()
    for item in data.get("siblings") or []:
        path, size = str(item.get("rfilename") or ""), item.get("size")
        file = path.rpartition("/")[2]
        if not file.lower().endswith(".gguf") or not isinstance(size, int) or re.search("mmproj|imatrix", file, re.I):
            continue  # mmproj: the image part of a model; imatrix: data for making the files
        if SHARD_RE.search(file):
            split.add(SHARD_RE.sub("", path))
            continue
        quant = QUANT_RE.search(file)
        out.append({"file": file, "tag": quant[1] if quant else file, "size": size, "ram": memory_needed(size)})
    tags = [f["tag"].lower() for f in out]
    for f in out:  # the short tag, or the whole file name (always valid) when the short one is refused or not unique
        short = not NO_TAG_RE.match(f["tag"]) and tags.count(f["tag"].lower()) == 1
        f["name"] = f"{HF_HOST}/{repo}:{f['tag'] if short else f['file']}"
    out = [f for f in out if MODEL_RE.match(f["name"])]
    return {"repo": repo, "gated": bool(data.get("gated")), "files": sorted(out, key=lambda f: f["size"]), "split": len(split)}


def find(text: str) -> dict:
    """What the Setup tab shows for a link, a name or search words: {"model": files(...)} or {"results": [...], "repo"}.
    repo: the repository the user named, when Ollama can download nothing from it (often the original model: the
    results are then the GGUF versions of it that others made)."""
    repo = repo_of(text)
    if repo:
        try:
            model = files(repo)
            if model["files"] or model["split"]:
                return {"model": model}
        except HuggingFaceError as e:
            if e.code not in (401, 403, 404):  # no such repository, or a private one
                raise
    return {"results": search(repo.partition("/")[2] if repo else text), "repo": repo}


def download_size(name: str) -> int:
    """The bytes that Ollama will download for "hf.co/user/repository:tag". HuggingFaceError with the site's own reason
    when it cannot (a repository that asks for permission, a model cut into several files, a wrong tag)."""
    path, _, tag = name.partition("/")[2].partition(":")
    layers = _get(f"/v2/{quote(path)}/manifests/{quote(tag or 'latest')}").get("layers") or []
    return sum(layer.get("size") or 0 for layer in layers)
