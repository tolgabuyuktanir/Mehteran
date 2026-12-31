"""The local tools that a run needs and that are not installed yet, found before the run starts.

Nobody writes this list into a workflow: it follows from the steps and the files the user chose, so it is also right for
a workflow that came from somebody else. The page (ui/needs.js) shows the tools with their size and source, installs
them after the user agreed, and then starts the run. What only a step can find out (a PDF turns out to be scanned)
fails that step with one of the messages in ERRORS: the run page then offers the tool and goes on from there.

The AI tools are not here: they need the user's account (the Setup tab).
"""

from __future__ import annotations

from pathlib import Path

from . import browser, cards, imagegen, ocr, pandoc, policy, pycode, schema, speech, typst
from .nodes import REGISTRY
from .placeholders import only_reference
from .placeholders import parse as parse_ref
from .request import Request

# tool -> True when it can do its work now
READY = {
    "pdf": lambda: bool(ocr.pdftotext()),
    "ocr": lambda: bool(ocr.tesseract() and ocr.pdftoppm()),
    "speech": lambda: bool(speech.whisper()[0] and speech.ffmpeg()[0] and speech.installed_models()),
    "ffmpeg": lambda: bool(speech.ffmpeg()[0]),
    "pandoc": lambda: bool(pandoc.binary()[0]),
    "typst": lambda: bool(typst.binary()[0]),
    "browser": lambda: bool(browser.installed_version() and browser.node()[0] and browser.chrome()),
    "image": lambda: bool(imagegen.binary()[0] and imagegen.models_ready()),
    "python": pycode.ready,  # and the packages of the steps: packages()
}
INSTALLED_BY = {"ffmpeg": "speech"}  # FFmpeg has no install of its own: speech to text brings it
# the messages of a step that failed because a tool is missing
ERRORS = {"pdftotext_missing": "pdf", "ocr_needed": "ocr", "ocr_missing": "ocr", "ocr_need_poppler": "ocr", "speech_missing": "speech",
          "speech_no_model": "speech", "pandoc_missing": "pandoc", "pandoc_missing_export": "pandoc", "typst_missing": "typst",
          "video_needs_typst": "typst", "video_needs_ffmpeg": "ffmpeg", "browser_not_installed": "browser", "image_local_missing": "image",
          "python_missing": "python", "python_packages_missing": "python"}


def _reads(names: list[str], mode: str) -> set[str]:
    """The tools that read files with these names. mode: the step's text recognition (auto, always, never)."""
    found = set()
    for name in names:
        ext = Path(name).suffix.lower().lstrip(".")
        if ext in speech.FORMATS:
            found.add("speech")
        elif ext in pandoc.READS:
            found.add("pandoc")
        elif ext in ocr.IMAGE_FORMATS:
            found |= {"ocr"} if mode != "never" else set()
        elif ext == "pdf":
            found |= {"pdf", "ocr"} if mode == "always" else {"pdf"}
    return found


def _of_step(wf: schema.Workflow, node: dict, files: dict[str, list[str]]) -> set[str]:
    config = node.get("config") or {}
    if node["type"] == "document.extract":
        ref = parse_ref(only_reference(str(config.get("file") or "")) or "")
        input_id = ref[1] if ref and ref[0] == "inputs" else None
        if ref is None:  # no file named: the workflow's only file input (nodes._extract)
            input_id = next((i for i, spec in wf.inputs.items() if spec.get("type") in ("file", "url")), None)
        return _reads(files.get(input_id, []), config.get("ocr") or "auto")
    if node["type"] == "document.export":
        formats = config.get("formats") or []
        by_pandoc = "epub" in formats or ("docx" in formats and config.get("converter") == "pandoc")
        return ({"typst"} if "pdf" in formats else set()) | ({"pandoc"} if by_pandoc else set())
    if node["type"] == "video.make":
        return {"typst", "ffmpeg"}
    if node["type"] == "ai.agent":
        return {"browser"}
    if node["type"] == "code.python":
        return {"python"}
    return {"image"} if node["type"] == "image.generate" and config.get("source") == "local" else set()


def packages(wf: schema.Workflow) -> dict[str, list[str]]:
    """{code step: its Python packages}, of the steps that cannot run yet."""
    wanted = {node_id: pycode.packages((wf.nodes[node_id].get("config") or {}).get("packages") or "") for node_id in wf.order if wf.nodes[node_id]["type"] == "code.python"}
    return {node_id: names for node_id, names in wanted.items() if not pycode.prepared(names)}


def card_of(node: dict) -> str | None:
    """The id of the user's card that a step names (cards.py)."""
    config = node.get("config") or {}
    named = (str(config.get(key) or "") for key, spec in REGISTRY[node["type"]].config.items() if spec.cards)
    return next((value.removeprefix("card:") for value in named if value.startswith("card:")), None)


def missing_cards(wf: schema.Workflow, home: Path) -> dict[str, str]:
    """{step: why its card cannot be used}, of the steps that name a card of the user which is not there, is off or cannot be read. A workflow
    that came from somebody else names cards of their computer."""
    named = {node_id: card_of(wf.nodes[node_id]) for node_id in wf.order}
    return {node_id: cards.problem(card_id, home) for node_id, card_id in named.items() if card_id and not cards.find(card_id, home)}


def card_problems(wf: schema.Workflow, home: Path, unattended: bool) -> list[str]:
    """Why a run of this workflow cannot start, by its cards: one is missing, or nobody watches the run and one was not tried."""
    found = missing_cards(wf, home)
    if unattended:
        for node_id in wf.order:
            if node_id not in found and (card_id := card_of(wf.nodes[node_id])):
                card = cards.find(card_id, home)  # None: it was removed since the look above
                refused = policy.check(Request(origin="schedule", allow_paid=frozenset({card_id})), card) if card else cards.problem(card_id, home)
                found.update({node_id: refused} if refused else {})
    return [f"nodes.{node_id}: {why}" for node_id, why in found.items()]


def missing(wf: schema.Workflow, files: dict[str, list[str]]) -> dict[str, list[str]]:
    """{tool to install: [the steps that need it]}, in the order of READY. files: {input id: [file names]}."""
    wanted: dict[str, list[str]] = {}
    for node_id in wf.order:
        for tool in _of_step(wf, wf.nodes[node_id], files):
            wanted.setdefault(tool, []).append(node_id)
    out: dict[str, list[str]] = {}
    for tool, ready in READY.items():
        if tool in wanted and not ready():
            steps = out.setdefault(INSTALLED_BY.get(tool, tool), [])
            steps += [node_id for node_id in wanted[tool] if node_id not in steps]
    if "python" in wanted and (steps := list(packages(wf))):  # the sandbox may be there without the packages of a step
        out["python"] = steps
    return out
