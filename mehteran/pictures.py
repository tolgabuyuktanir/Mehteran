"""Pictures inside exported documents: the pictures of the image steps connected to an export step, and the figures
("```figure" blocks, mehteran/common/figure.py) of the text.

- The export step writes each connected picture as a Markdown image on a line of its own, "![caption](<file>)", where
  its connection puts it. Only the files of the connected image steps are read: an image line that names any other
  file, or an address, stays text. So a text cannot make the exporter read a file or fetch anything.
- prepare() puts a marker paragraph in place of each such picture and each figure; each writer puts the picture where
  its marker is: HTML as a data: URL, Word and PowerPoint as PNG or JPEG, PDF through Typst (PNG, JPEG and SVG),
  EPUB and Pandoc's Word through data: URLs (Pandoc runs in its sandbox). Word and PowerPoint cannot show an SVG (a
  diagram, a figure) by itself: Typst draws it as a PNG first (raster()); without Typst they show its description.
- restore() gives the markers back as text for the formats without pictures: a figure as its block (Markdown keeps it,
  the HTML page draws it) or its description in italics (e-mail), a picture as its description.
"""

from __future__ import annotations

import base64
import html
import re
import secrets
import struct
import threading
from dataclasses import dataclass
from pathlib import Path

from .common import figure

LINE = re.compile(r"^ {0,3}!\[([^\]\n]*)\]\(<?([^\n]+?)>?\)[ \t]*$")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
KINDS = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".svg": "svg"}
MIME = {"png": "image/png", "jpeg": "image/jpeg", "svg": "image/svg+xml"}
LIMIT = 25 * 1024 * 1024  # bytes of one picture file
SVG_SIZE = re.compile(r'<svg\b[^>]*?\bviewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)\s*"', re.S)
SVG_DESC = re.compile(r"<desc\b[^>]*>(.*?)</desc>", re.S)


@dataclass
class Picture:
    data: bytes
    kind: str              # png | jpeg | svg
    caption: str           # under the picture ("" for none)
    alt: str               # what a screen reader says, and the text of the formats without pictures
    width: int             # its size in pixels (an SVG: its viewBox)
    height: int
    source: str = ""       # a figure: its block, for Markdown and the HTML page
    png: bytes | None = None  # an SVG drawn as a PNG, for Word and PowerPoint (raster())

    def drawable(self, svg: bool) -> tuple[bytes, str] | None:
        """(bytes, kind) to put in a document that shows SVG (svg=True) or not; None: it shows the description."""
        if self.kind != "svg":
            return self.data, self.kind
        if svg:
            return self.data, "svg"
        return (self.png, "png") if self.png else None

    def data_url(self, svg: bool = True) -> str | None:
        found = self.drawable(svg)
        return f"data:{MIME[found[1]]};base64,{base64.b64encode(found[0]).decode('ascii')}" if found else None

    def description(self) -> str:
        return "*" + (self.alt or self.caption).replace("*", "∗") + "*" if (self.alt or self.caption) else ""


def size(data: bytes, kind: str) -> tuple[int, int]:
    """The width and height of a PNG, a JPEG or an SVG (its viewBox), in pixels; (0, 0) when they cannot be read."""
    if kind == "png" and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if kind == "jpeg" and data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                return 0, 0
            marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):  # a frame header: the size
                height, width = struct.unpack(">HH", data[i + 5:i + 9])
                return width, height
            i += 2 + length
        return 0, 0
    if kind == "svg":
        found = SVG_SIZE.search(data[:4096].decode("utf-8", "replace"))
        if found:
            return round(float(found[1])), round(float(found[2]))
    return 0, 0


def load(path: Path, caption: str) -> Picture | None:
    """The picture of an image step's file; None when it is not a picture that a document can hold."""
    kind = KINDS.get(path.suffix.lower())
    try:
        if not kind or path.stat().st_size > LIMIT:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    width, height = size(data, kind)
    if not (width and height):
        return None
    alt = caption
    if kind == "svg":  # a diagram says what it shows (images.diagram_prompt asks the model for it)
        desc = SVG_DESC.search(data.decode("utf-8", "replace"))
        text = " ".join(html.unescape(desc[1]).split()) if desc else ""
        alt = f"{caption}: {text}" if caption and text else text or caption
    return Picture(data, kind, caption, alt, width, height)


def from_figure(block: str, text: str) -> Picture | None:
    svg = figure.standalone(text)
    if svg is None:
        return None
    spec = figure.load(text)
    width, height = size(svg.encode("utf-8"), "svg")
    return Picture(svg.encode("utf-8"), "svg", figure.caption(spec), figure.alt_text(text) or "", width, height, source=block)


def picture_line(caption: str, path: Path) -> str:
    """The Markdown line of a connected picture, as the export step writes it."""
    return f"![{' '.join(caption.replace('[', '(').replace(']', ')').split())}](<{path}>)"


def prepare(markdown: str, allowed: list[Path] | tuple = ()) -> tuple[str, dict[str, Picture]]:
    """The Markdown with a marker paragraph for each figure and each picture of an allowed file, and {marker: Picture}.
    An image line of any other file or address stays as it is (no writer reads it)."""
    files = {str(path): path for path in allowed}
    nonce = secrets.token_hex(4)
    found: dict[str, Picture] = {}

    def marker(picture: Picture) -> str:
        name = f"MPIC{nonce}N{len(found)}X"
        found[name] = picture
        return name

    def a_figure(m: re.Match) -> str:
        picture = from_figure(m.group(0), m.group(2))
        return marker(picture) if picture else m.group(0)
    text = figure.FENCE.sub(a_figure, markdown.replace("\r\n", "\n"))
    # a marker is a paragraph of its own: a blank line before and after it, never two
    out: list[str] = []
    fence, after = "", False
    for line in text.split("\n"):
        opened = _FENCE.match(line)
        if fence:
            if opened and opened[1][0] == fence[0] and len(opened[1]) >= len(fence) and not line.strip().strip(fence[0]):
                fence = ""
        elif opened:
            fence = opened[1]
        elif (m := LINE.match(line)) and m[2].strip() in files:
            picture = load(files[m[2].strip()], " ".join(m[1].split()))
            line = marker(picture) if picture else f"*{' '.join(m[1].split())}*"
        if line.strip() in found:
            if out and out[-1].strip():
                out.append("")
            out.append(line.strip())
            after = True
            continue
        if after and line.strip():
            out.append("")
        after = False
        out.append(line)
    return "\n".join(out), found


def restore(text: str, found: dict[str, Picture], figures: str = "text", pictures: str = "text") -> str:
    """The markers back as Markdown, for a figure and for a picture: "source" (a figure's block), "text" (the
    description in italics) or "marker" (kept, for a writer that draws it)."""
    def back(picture: Picture, name: str) -> str:
        how = figures if picture.source else pictures
        return name if how == "marker" else picture.source if how == "source" and picture.source else picture.description()
    for name, picture in found.items():
        text = text.replace(name, back(picture, name))
    return text


def raster(found: dict[str, Picture], abort: threading.Event | None = None) -> bool:
    """Each SVG drawn as a PNG by Typst, for Word and PowerPoint. False when there is an SVG and Typst is missing."""
    from . import typst
    svgs = [p for p in found.values() if p.kind == "svg" and p.png is None]
    if svgs and typst.binary()[0] is None:
        return False
    for picture in svgs:
        picture.png = typst.to_png(picture.data, abort)
    return True


def fit(width: int, height: int, box_w: int, box_h: int, natural: int) -> tuple[int, int]:
    """A picture's size in a box (any unit), keeping its proportions; never larger than its natural size (natural: the
    unit's length of one pixel)."""
    scale = min(box_w / width, box_h / height, natural)
    return max(1, round(width * scale)), max(1, round(height * scale))
