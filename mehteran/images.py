"""The images of an "image.generate" step (nodes.py): one picture from a description.

Sources:
- openai: OpenAI's image API (POST /v1/images/generations, GPT Image 2.6), with the key of Setup → Image and video services.
- gemini: Google's Gemini image models ("Nano Banana", POST /v1beta/interactions), with the Gemini key saved there.
- diagram: the step's own model (a command-line tool such as Claude Code, or a local model) writes an SVG drawing: a
  diagram, a chart, a scheme. The drawing is cleaned (svg_clean) before it is saved: only shapes, text and styles stay.
- local: stable-diffusion.cpp draws the picture on this computer (imagegen.py), installed on the Setup tab.
The keys are kept with the video keys (video_media.py). A cloud source is refused when the run accepts only models on
this computer (nodes.py).
"""

from __future__ import annotations

import base64
import binascii
import json
import re
import xml.etree.ElementTree as ET

from .i18n import t

OPENAI_MODEL = "gpt-image-2.6-sunburst"
GEMINI_MODEL = "gemini-nano-banana-3"
GEMINI_REVISION = "2026-05-20"  # the API revision of the documented request (Api-Revision header)
PROMPT_LIMIT = 32_000           # OpenAI's limit for the description
# shape: (OpenAI size, Gemini aspect ratio, SVG width and height)
SHAPES = {
    "square": ("1024x1024", "1:1", (1024, 1024)),
    "landscape": ("1536x1024", "3:2", (1536, 1024)),
    "portrait": ("1024x1536", "2:3", (1024, 1536)),
    "wide": ("1536x864", "16:9", (1536, 864)),
    "tall": ("864x1536", "9:16", (864, 1536)),
}
CLOUD = {"openai": "OpenAI Images", "gemini": "Gemini"}
MAGIC = {b"\x89PNG\r\n\x1a\n": "png", b"\xff\xd8\xff": "jpg"}


class ImageError(ValueError):
    pass


def _key(config: dict, source: str) -> str:
    key = config.get("openai_key" if source == "openai" else "gemini_key") or ""
    if not key:
        raise ImageError(t("image_needs_key", name=CLOUD[source]))
    return key


def _decoded(data: str, service: str) -> tuple[bytes, str]:
    try:
        raw = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError, TypeError):
        raise ImageError(t("image_bad_answer", name=service)) from None
    for magic, ext in MAGIC.items():
        if raw.startswith(magic):
            return raw, ext
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return raw, "webp"
    raise ImageError(t("image_bad_answer", name=service))


def _gemini_image(answer) -> str | None:
    """The base64 data of the first image in a Gemini answer. The Interactions API puts it in an output's content
    ({"type": "image", "data": ...}); the older generateContent answer in a part's inlineData. Both are read."""
    if isinstance(answer, dict):
        inline = answer.get("inlineData") or answer.get("inline_data")
        if isinstance(inline, dict) and str(inline.get("mimeType") or inline.get("mime_type") or "").startswith("image/"):
            return inline.get("data") if isinstance(inline.get("data"), str) else None
        if answer.get("type") == "image" and isinstance(answer.get("data"), str):
            return answer["data"]
        answer = list(answer.values())
    if isinstance(answer, list):
        for item in answer:
            found = _gemini_image(item)
            if found:
                return found
    return None


def cloud(source: str, prompt: str, shape: str, abort, config: dict) -> tuple[bytes, str]:
    """(image bytes, extension) from OpenAI or Gemini."""
    from .video_media import _post
    size, ratio, _ = SHAPES.get(shape, SHAPES["square"])
    prompt = prompt[:PROMPT_LIMIT]
    service = CLOUD[source]
    if source == "openai":
        data = _post("https://api.openai.com/v1/images/generations", {"Authorization": "Bearer " + _key(config, source)},
                     {"model": OPENAI_MODEL, "prompt": prompt, "n": 1, "quality": "high", "size": size, "output_format": "png"},
                     service, abort)
        try:
            found = json.loads(data)["data"][0]["b64_json"]
        except (ValueError, KeyError, IndexError, TypeError):
            raise ImageError(t("image_bad_answer", name=service)) from None
    else:
        data = _post("https://generativelanguage.googleapis.com/v1beta/interactions",
                     {"x-goog-api-key": _key(config, source), "Api-Revision": GEMINI_REVISION},
                     {"model": GEMINI_MODEL, "input": prompt,
                      "response_format": {"type": "image", "mime_type": "image/png", "aspect_ratio": ratio, "image_size": "1K"}},
                     service, abort)
        try:
            found = _gemini_image(json.loads(data))
        except ValueError:
            found = None
        if not found:
            raise ImageError(t("image_bad_answer", name=service))
    return _decoded(found, service)


# --- diagram: an SVG drawing written by a model ----------------------------------------------------------------------

def diagram_prompt(description: str, shape: str) -> str:
    width, height = SHAPES.get(shape, SHAPES["square"])[2]
    return (f"Draw the picture described below as one SVG image of {width} by {height} pixels: a clear diagram, chart or "
            "illustration made of shapes and text. Answer with only the SVG, from <svg to </svg>, with "
            f'xmlns="http://www.w3.org/2000/svg" and viewBox="0 0 {width} {height}". Use only shapes, paths, gradients, '
            "text and inline style attributes: no script, no link, no image, no external font, no foreignObject. "
            "Keep every text inside the picture, large enough to read, and do not let texts overlap. Begin the SVG with "
            "a <title> and a <desc> that says in one or two sentences what the picture shows, in the language of the "
            "description: it is read to people who cannot see the picture. What to draw:"
            f"\n\n{description}")


SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ELEMENTS = {"svg", "g", "defs", "title", "desc", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon",
            "text", "tspan", "textPath", "linearGradient", "radialGradient", "stop", "marker", "clipPath", "mask", "pattern",
            "symbol", "use", "filter", "feGaussianBlur", "feOffset", "feBlend", "feFlood", "feComposite", "feMerge",
            "feMergeNode", "feDropShadow"}
ATTRIBUTES = {
    "id", "class", "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "fx", "fy", "width", "height", "d",
    "points", "viewBox", "preserveAspectRatio", "transform", "fill", "fill-opacity", "fill-rule", "stroke",
    "stroke-width", "stroke-opacity", "stroke-dasharray", "stroke-dashoffset", "stroke-linecap", "stroke-linejoin",
    "stroke-miterlimit", "opacity", "font-family", "font-size", "font-weight", "font-style", "text-anchor",
    "dominant-baseline", "alignment-baseline", "letter-spacing", "text-decoration", "dx", "dy", "rotate",
    "offset", "stop-color", "stop-opacity", "gradientUnits", "gradientTransform", "spreadMethod", "markerWidth",
    "markerHeight", "refX", "refY", "orient", "markerUnits", "marker-start", "marker-mid", "marker-end",
    "clip-path", "clipPathUnits", "mask", "maskUnits", "patternUnits", "patternTransform", "style", "visibility",
    "display", "stdDeviation", "in", "in2", "result", "mode", "operator", "flood-color", "flood-opacity",
    "filterUnits", "filter", "href", "startOffset", "lengthAdjust", "textLength", "xml:space", "direction",
    "writing-mode", "unicode-bidi", "vector-effect", "paint-order", "color"}
# A url() that is not a reference inside the drawing (url(#arrow)), an @import or an expression: not kept.
UNSAFE_VALUE = re.compile(r"url\s*\(\s*(?!['\"]?#)|@import|expression\s*\(|javascript:|data:", re.I)
SVG_LIMIT = 2 * 1024 * 1024


def svg_clean(answer: str) -> bytes:
    """The SVG of a model's answer with only the allowed elements and attributes: no script, no event handler, no
    link out of the drawing, no external image or font. Raises ImageError when the answer has no readable SVG."""
    from .common.documents import _parse_xml
    found = re.search(r"<svg\b.*</svg>", answer, re.S | re.I)
    if not found or len(found.group(0)) > SVG_LIMIT:
        raise ImageError(t("image_no_svg"))
    text = found.group(0)
    if "xmlns=" not in text[:text.find(">")]:
        text = text.replace("<svg", f'<svg xmlns="{SVG}"', 1)
    try:
        root = _parse_xml(text.encode("utf-8"))
    except (ET.ParseError, ValueError):
        raise ImageError(t("image_no_svg")) from None

    def local(name: str) -> str:
        return name.rpartition("}")[2]

    def copy(source: ET.Element) -> ET.Element | None:
        tag = local(source.tag) if isinstance(source.tag, str) else ""
        if tag not in ELEMENTS or (source.tag.startswith("{") and not source.tag.startswith("{" + SVG)):
            return None
        out = ET.Element(tag)
        for name, value in source.attrib.items():
            key = "href" if name in ("{%s}href" % XLINK, "href") else ("xml:space" if name.endswith("}space") else name)
            if key not in ATTRIBUTES or UNSAFE_VALUE.search(value) or (key == "href" and not value.startswith("#")):
                continue
            out.set(key, value)
        out.text = source.text if tag in ("text", "tspan", "textPath", "title", "desc") else None
        for child in source:
            kept = copy(child)
            if kept is not None:
                kept.tail = child.tail if tag in ("text", "tspan", "textPath") else None
                out.append(kept)
        return out

    clean = copy(root)
    if clean is None or local(root.tag) != "svg":
        raise ImageError(t("image_no_svg"))
    clean.set("xmlns", SVG)
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(clean, encoding="utf-8", xml_declaration=False)
