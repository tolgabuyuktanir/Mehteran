"""The socket "comfyui": a ComfyUI server on this computer runs a workflow that the user made there and exported with "Export (API)".

- A card's connect = {url, inputs}. url: only an address of this computer, without a proxy and without a redirect (openai_local.py). inputs says which
  inputs of the workflow's nodes get what: {"prompt" | "width" | "height" | "seed" | "picture": [[node id, input name], ...]}. propose() finds them, and
  the user confirms. The size keeps the area of the workflow as it was exported, because each model has its own; only the form changes.
- Cloud honesty (look): the server says for each node whether it calls a paid service (api_node) and where its code comes from (python_module). Only a
  workflow of ComfyUI's own nodes runs here and is free. A node that somebody else wrote may send anything anywhere: "unknown".
- A job (run): the workflow goes to the queue with a new seed; the queue and the history are asked until it ended. ComfyUI tells the steps of a node
  only over a WebSocket, so the progress is: waiting, working. A stop or a timeout ends our own job and no other one.
- A result is taken by its content, not by its name: a name from the server is only sent back to it.
What stays with ComfyUI: the result in its output folder, the job with its prompt in its history, and a start picture in its temporary folder.
"""

from __future__ import annotations

import copy
import http.client
import json
import math
import random
import time
import urllib.error
import urllib.request
import uuid
from dataclasses import replace
from pathlib import Path
from urllib.parse import quote, urlencode

from . import artifacts, images, paths
from .cards import Card, CardError
from .i18n import t
from .providers.openai_local import _OPENER, loopback_url

INPUTS = {"prompt": str, "width": int, "height": int, "seed": int, "picture": str}  # what a card may set -> the type of its value
TEXTS = ("text", "prompt", "text_g", "text_l", "clip_l", "clip_g", "t5xxl", "llama", "bert", "mt5xl")  # the text inputs of ComfyUI's text encoders
OWN_NODES = ("nodes", "comfy_extras")  # the python_module of the nodes that come with ComfyUI and work here
POLL = 1.0
ANSWER = 10            # seconds for one answer of the server
SILENT = 20            # seconds without an answer until the server counts as gone
JSON_LIMIT = 64 * 1024 * 1024
RESULT_LIMIT = {"image": 64 * 1024 * 1024, "video": 1024 * 1024 * 1024}
NO_ANSWER = (urllib.error.URLError, ConnectionError, TimeoutError, http.client.HTTPException, ValueError)  # ValueError: no JSON


class ComfyError(ValueError):
    """The message is shown to the user."""


# --- the card ----------------------------------------------------------------------------------------------------------

def _nodes(workflow) -> dict:
    """The nodes of an exported workflow: {id: {class_type, inputs}}. The normal save has another form, without the values' names."""
    if not isinstance(workflow, dict) or not workflow or not all(
            isinstance(node, dict) and isinstance(node.get("class_type"), str) and isinstance(node.get("inputs"), dict) for node in workflow.values()):
        raise CardError(t("comfy_not_api"))
    return workflow


def check(connect: dict, workflow, provides: str) -> tuple:
    """What the card reads. CardError names the field that is wrong."""
    nodes = _nodes(workflow)
    if unknown := [key for key in connect if key not in ("url", "inputs")]:
        raise CardError(t("card_unknown_field", field=f"connect.{unknown[0]}"[:80]))
    if not isinstance(connect.get("url"), str) or not loopback_url(connect["url"]):
        raise CardError(t("comfy_bad_url"))
    inputs = connect.get("inputs")
    if not isinstance(inputs, dict) or "prompt" not in inputs or ("width" in inputs) != ("height" in inputs):
        raise CardError(t("card_bad_value", field="connect.inputs"))
    for key, targets in inputs.items():
        if key not in INPUTS or (key == "picture" and provides != "video.generate"):  # only the video step gives a picture
            raise CardError(t("card_unknown_field", field=f"connect.inputs.{key}"[:80]))
        if not isinstance(targets, list) or not targets or not all(
                isinstance(target, list) and len(target) == 2 and all(isinstance(part, str) for part in target)
                and _is(nodes.get(target[0], {}).get("inputs", {}).get(target[1]), INPUTS[key]) for target in targets):
            raise CardError(t("card_bad_value", field=f"connect.inputs.{key}"))
        if key in ("width", "height") and any(nodes[node_id]["inputs"][name] <= 0 for node_id, name in targets):
            raise CardError(t("card_bad_value", field=f"connect.inputs.{key}"))
    return ("text", "image") if "picture" in inputs else ("text",)


def _is(value, kind: type) -> bool:
    return isinstance(value, kind) and not isinstance(value, bool)  # a link to another node is a list


def propose(workflow) -> dict:
    """What the user confirms: {"inputs": as in a card, "missing": of prompt, size and seed what was not found, and
    "picture" when the workflow loads pictures that no step can give, "provides"}."""
    nodes = _nodes(workflow)

    def end(node_id: str, name: str, kind: type) -> list | None:
        """The input that holds the value: this one, or the "value" of the node of a single value that it is linked to."""
        for _ in range(10):
            value = nodes.get(node_id, {}).get("inputs", {}).get(name)
            if not isinstance(value, list) or not value:
                return [node_id, name] if _is(value, kind) else None
            node_id, name = str(value[0]), "value"
        return None

    def ends(names, kind: type, among=None) -> list:
        found = [end(node_id, name, kind) for node_id in (nodes if among is None else among) for name in names if name in nodes[node_id]["inputs"]]
        return [target for n, target in enumerate(found) if target and target not in found[:n]]

    def before(names, among=None) -> list[str]:
        return [str(link[0]) for node_id in (nodes if among is None else among) for name, link in nodes[node_id]["inputs"].items()
                if name in names and isinstance(link, list) and link]

    unwanted, ahead = set(), before(("negative",))  # every node that the unwanted picture hangs on
    while ahead:
        node_id = ahead.pop()
        if node_id not in unwanted and node_id in nodes:
            unwanted.add(node_id)
            ahead += before(("negative",) if isinstance(nodes[node_id]["inputs"].get("negative"), list) else nodes[node_id]["inputs"], [node_id])
    texts, seen = [], set()
    ahead = before(("positive",)) or before(("conditioning", "cond"), [node_id for node_id in nodes if node_id not in unwanted])
    while ahead:  # from the sampler back to the text encoders of the wanted picture, never those of the unwanted
        node_id = ahead.pop()
        if node_id in seen or node_id not in nodes:
            continue
        seen.add(node_id)
        if found := ends(TEXTS, str, [node_id]):
            texts += [target for target in found if target not in texts]
            continue
        links = {name: str(link[0]) for name, link in nodes[node_id]["inputs"].items() if isinstance(link, list) and link}
        ahead += [links["positive"]] if "positive" in links else [link for name, link in links.items() if name.startswith("cond")]
    if not texts and len(every := ends(TEXTS, str)) == 1 and every[0][0] not in unwanted:
        texts = every
    sizes = [(node["class_type"], *pair) for node_id, node in nodes.items()
             if all(pair := (end(node_id, "width", int), end(node_id, "height", int)))]

    def size(width, height) -> tuple:
        return nodes[width[0]]["inputs"][width[1]], nodes[height[0]]["inputs"][height[1]]
    sizes = [one for one in sizes if min(size(*one[1:])) > 0]  # 0: a node that finds the size itself
    if len({size(w, h) for _, w, h in sizes}) > 1:  # e.g. also a scaled picture: the empty picture that the sampler fills says the size
        sizes = [one for one in sizes if one[0].startswith("Empty")]
        sizes = sizes if len({size(w, h) for _, w, h in sizes}) == 1 else []
    inputs = {"prompt": texts, "width": [], "height": [], "seed": ends(("seed", "noise_seed"), int)}
    for _, width, height in sizes:
        inputs["width"] += [width] if width not in inputs["width"] else []
        inputs["height"] += [height] if height not in inputs["height"] else []
    video = any(node["class_type"] in ("SaveVideo", "SaveWEBM") for node in nodes.values())
    pictures = [[node_id, "image"] for node_id, node in nodes.items() if node["class_type"] == "LoadImage" and _is(node["inputs"].get("image"), str)]
    if video and len(pictures) == 1:
        inputs["picture"] = pictures
    return {"inputs": {key: found for key, found in inputs.items() if found}, "provides": "video.generate" if video else "image.generate",
            "missing": [what for what, key in (("prompt", "prompt"), ("size", "width"), ("seed", "seed")) if not inputs[key]]
            + (["picture"] if pictures and "picture" not in inputs else [])}


# --- the server --------------------------------------------------------------------------------------------------------

def _open(url: str, path: str, body: bytes | None = None, kind: str = "application/json", timeout: float = ANSWER):
    base = loopback_url(url)
    if not base:
        raise ComfyError(t("comfy_bad_url"))
    try:
        return _OPENER.open(urllib.request.Request(base + "/api" + path, data=body, headers={"Content-Type": kind}), timeout=timeout)
    except urllib.error.HTTPError as err:
        with err:
            err.answer = err.read(1_000_000)
        raise


def _ask(url: str, path: str, body=None, timeout: float = ANSWER):
    """The JSON of an answer, None for an empty one."""
    with _open(url, path, json.dumps(body).encode("utf-8") if body is not None else None, timeout=timeout) as res:
        data = res.read(JSON_LIMIT + 1)
    if len(data) > JSON_LIMIT:
        raise ValueError("too large")
    return json.loads(data) if data.strip() else None


def version(url: str) -> str:
    """The version of the ComfyUI at the address. ComfyError when none answers."""
    try:
        return str(_ask(url, "/system_stats", timeout=3)["system"]["comfyui_version"])
    except ComfyError:
        raise
    except (*NO_ANSWER, KeyError, TypeError):
        raise ComfyError(t("comfy_unreachable", url=url)) from None


def look(url: str, workflow, abort=None) -> dict:
    """What the running server says about the nodes of a workflow: {"runs", "cost", "missing": node types that it does not have,
    "cloud": those that call a paid service, "unknown": those that it cannot vouch for}."""
    missing, cloud, unknown = [], [], []
    for kind in sorted({node["class_type"] for node in _nodes(workflow).values()}):
        if abort is not None and abort.is_set():
            raise InterruptedError()
        try:
            info = (_ask(url, "/object_info/" + quote(kind, safe="")) or {}).get(kind)
        except ComfyError:
            raise
        except (*NO_ANSWER, AttributeError):
            raise ComfyError(t("comfy_unreachable", url=url)) from None
        if not isinstance(info, dict):
            missing.append(kind)
        elif info.get("api_node"):
            cloud.append(kind)
        elif str(info.get("python_module") or "").partition(".")[0] not in OWN_NODES:
            unknown.append(kind)
    runs, cost = ("cloud", "paid") if cloud else ("unknown", "unknown") if unknown or missing else ("local", "free")
    return {"runs": runs, "cost": cost, "missing": missing, "cloud": cloud, "unknown": unknown}


def ready(card: Card, home: Path) -> str | None:
    try:
        version(card.connect["url"])
    except ComfyError as err:
        return err.args[0]
    return None


def live(card: Card, home: Path, abort) -> Card:
    found = look(card.connect["url"], card.connect["workflow"], abort)
    if found["missing"]:
        raise ComfyError(t("comfy_nodes_missing", name=card.name, nodes=", ".join(found["missing"])[:500]))
    return replace(card, runs=found["runs"], cost=found["cost"])


# --- one job -----------------------------------------------------------------------------------------------------------

def run(card: Card, prompt: str, shape: str, stem: Path, home: Path, abort, timeout: float, tell, picture: Path | None, small: bool) -> Path:
    url, inputs, workflow = card.connect["url"], card.connect["inputs"], copy.deepcopy(card.connect["workflow"])
    if (picture is None) != ("picture" not in inputs):
        raise ComfyError(t("card_needs_picture" if picture is None else "card_no_picture", name=card.name))

    def fill(key: str, value) -> None:
        for node_id, name in inputs.get(key, ()):
            workflow[node_id]["inputs"][name] = value
    fill("prompt", prompt[:images.PROMPT_LIMIT])
    fill("seed", random.randrange(2 ** 31))
    if "width" in inputs:
        old = [workflow[node_id]["inputs"][name] for node_id, name in (inputs["width"][0], inputs["height"][0])]
        for key, value in zip(("width", "height"), _size(old[0] * old[1], shape, small)):
            fill(key, value)
    deadline = time.monotonic() + timeout
    job, ended = str(uuid.uuid4()), False
    try:
        if picture is not None:
            fill("picture", _upload(card, url, picture))
        try:
            job = str((_ask(url, "/prompt", {"prompt": workflow, "prompt_id": job}, timeout=30) or {}).get("prompt_id") or job)  # an old server makes its own
        except urllib.error.HTTPError as err:
            ended = True
            raise ComfyError(t("comfy_rejected", name=card.name, error=_rejection(err))) from None
        entry = _wait(card, url, job, abort, deadline, timeout, tell)
        ended = True
        return _result(card, url, entry, stem, abort)
    except (ComfyError, InterruptedError):
        raise
    except (*NO_ANSWER, AttributeError, KeyError, IndexError, TypeError):  # also an answer of another form
        raise ComfyError(t("comfy_unreachable", url=url)) from None
    finally:
        if not ended:
            _cancel(url, job)


def _size(area: int, shape: str, small: bool) -> tuple[int, int]:
    """Width and height of the shape with about this area, in steps of 32, which the video models want too."""
    wide, high = map(int, images.SHAPES.get(shape, images.SHAPES["square"])[1].split(":"))
    if small:
        area = max(area // 4, 256 * 256)
    return tuple(max(64, round(math.sqrt(area * one / other) / 32) * 32) for one, other in ((wide, high), (high, wide)))


def _upload(card: Card, url: str, picture: Path) -> str:
    """Puts the start picture into ComfyUI's temporary folder and gives the name for a node that loads pictures."""
    data = picture.read_bytes()
    ext = images.extension(data)
    if ext is None:
        raise ComfyError(t("card_needs_picture", name=card.name))
    mark = uuid.uuid4().hex
    head = (f'--{mark}\r\nContent-Disposition: form-data; name="type"\r\n\r\ntemp\r\n--{mark}\r\nContent-Disposition: form-data; name="image"; '
            f'filename="mehteran-{mark}.{ext}"\r\nContent-Type: application/octet-stream\r\n\r\n')
    with _open(url, "/upload/image", head.encode() + data + f"\r\n--{mark}--\r\n".encode(), f"multipart/form-data; boundary={mark}", 60) as res:
        saved = json.loads(res.read(100_000))
    return "/".join(filter(None, (saved.get("subfolder"), saved["name"] if "name" in saved else f"mehteran-{mark}.{ext}"))) + " [temp]"


def _rejection(err: urllib.error.HTTPError) -> str:
    """Why the server did not take the workflow: the errors of its nodes."""
    try:
        answer = json.loads(err.answer)
        nodes = [f"{node.get('class_type')} (#{node_id}): " + "; ".join(f"{e.get('message')} {e.get('details')}".strip() for e in node["errors"])
                 for node_id, node in (answer.get("node_errors") or {}).items()]
        text = "; ".join(nodes) or f"{answer['error'].get('message')} {answer['error'].get('details')}"
    except (*NO_ANSWER, KeyError, TypeError, AttributeError):
        text = f"HTTP {err.code}"
    return text.strip()[:600]


def _state(url: str, job: str) -> tuple[dict | None, int | None]:
    """(its entry in the history, None) of a job that ended, (None, how many are before it) of one that did not; (None, None): it is gone."""
    for _ in range(2):  # it may move from the queue to the history between the two questions
        entry = (_ask(url, "/history/" + job, timeout=5) or {}).get(job)
        if entry:
            return entry, None
        queue = _ask(url, "/queue", timeout=5)
        running, pending = queue["queue_running"], queue["queue_pending"]
        if any(item[1] == job for item in running):
            return None, 0
        if mine := next((item for item in pending if item[1] == job), None):
            return None, len(running) + sum(item[0] < mine[0] for item in pending)
    return None, None


def _wait(card: Card, url: str, job: str, abort, deadline: float, timeout: float, tell) -> dict:
    told, answered = None, time.monotonic()
    while True:
        now = time.monotonic()
        if now > deadline:
            raise ComfyError(t("tool_timeout", name=card.name, seconds=int(timeout)))
        try:
            entry, place = _state(url, job)
            answered = now
            if entry:
                return entry
            if place is None:
                raise ComfyError(t("comfy_stopped", name=card.name))
            if place != told:
                tell(t("comfy_waiting", name=card.name, count=place) if place else t("comfy_working", name=card.name))
                told = place
        except ComfyError:
            raise
        except (*NO_ANSWER, KeyError, IndexError, TypeError, AttributeError):
            if now - answered > SILENT:
                raise ComfyError(t("comfy_unreachable", url=url)) from None
        if abort.wait(POLL):
            raise InterruptedError()


def _cancel(url: str, job: str) -> None:
    """Ends our job, whether it waits or works. An old server has no such call, and there /interrupt ends whatever runs: only when that is ours."""
    try:
        try:
            _ask(url, f"/jobs/{job}/cancel", {}, timeout=5)
        except urllib.error.HTTPError as err:
            if err.code not in (404, 405):
                return
            _ask(url, "/queue", {"delete": [job]}, timeout=5)
            if any(item[1] == job for item in _ask(url, "/queue", timeout=5)["queue_running"]):
                _ask(url, "/interrupt", {"prompt_id": job}, timeout=5)
    except (*NO_ANSWER, KeyError, IndexError, TypeError):
        pass  # a server that does not answer cannot be asked


def _result(card: Card, url: str, entry: dict, stem: Path, abort) -> Path:
    """The first file of the kind that the card makes; a saved one before a preview."""
    status = entry.get("status") or {}
    if status.get("status_str") == "error":
        for event, data in status.get("messages") or []:
            if event == "execution_error":
                raise ComfyError(t("comfy_failed", name=card.name, error=f"{data.get('node_type')}: {str(data.get('exception_message')).strip()}"[:600]))
        raise ComfyError(t("comfy_stopped", name=card.name))
    files = [item for node in (entry.get("outputs") or {}).values() if isinstance(node, dict) for items in node.values() if isinstance(items, list)
             for item in items if isinstance(item, dict) and isinstance(item.get("filename"), str) and item.get("type") in ("output", "temp")]
    for item in sorted(files, key=lambda item: item["type"] != "output"):
        if artifacts.kind_of(item["filename"])[0] == card.makes and (path := _fetch(card, url, item, stem, abort)):
            return path
    raise ComfyError(t("comfy_no_result", name=card.name, size=RESULT_LIMIT[card.makes] // 1024 ** 2))


def _fetch(card: Card, url: str, item: dict, stem: Path, abort) -> Path | None:
    """Writes the file to <stem>.<ext>, with the ending of what it is; None when it is not whole, too large or of another kind."""
    query = urlencode({"filename": item["filename"], "subfolder": str(item.get("subfolder") or ""), "type": item["type"]})
    part, size, head = stem.with_name(stem.name + ".part"), 0, b""
    try:
        with _open(url, "/view?" + query, timeout=60) as res, open(part, "wb") as out:
            whole = int(res.headers.get("Content-Length") or -1)
            while data := res.read1(1024 * 1024):  # what is there: a slow server must not hold back a stop
                if abort.is_set():
                    raise InterruptedError()
                size += len(data)
                if size > RESULT_LIMIT[card.makes]:
                    return None
                head += data[:64 - len(head)]  # the first piece may be shorter than what tells the kind
                out.write(data)
        ext = images.extension(head) if card.makes == "image" else _video(head)
        if not ext or whole not in (-1, size):
            return None
        path = stem.with_name(f"{stem.name}.{ext}")
        paths.replace(part, path)
        return path
    except urllib.error.HTTPError:  # the file is not there any more
        return None
    finally:
        part.unlink(missing_ok=True)


def _video(head: bytes) -> str | None:
    if head[4:8] == b"ftyp":
        return "mov" if head[8:12] == b"qt  " else "mp4"
    return "webm" if head.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in head else None
