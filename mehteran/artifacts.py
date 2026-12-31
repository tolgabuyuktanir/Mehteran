"""What a capability gives back: the events while it works and the files it makes.

A file travels with its kind, the card that made it and the privacy of the request: what was made for a "local" request
may not go to a cloud model later.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

EVENTS = ("progress", "text", "artifact", "approval", "done")
# Written here: the types of the operating system (mimetypes) differ from computer to computer.
MIME = {
    "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp", "gif": "image/gif", "svg": "image/svg+xml",
    "mp3": "audio/mpeg", "wav": "audio/wav", "m4a": "audio/mp4", "ogg": "audio/ogg", "flac": "audio/flac",
    "mp4": "video/mp4", "webm": "video/webm", "mov": "video/quicktime",
    "pdf": "application/pdf", "txt": "text/plain", "md": "text/markdown", "html": "text/html",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "csv": "text/csv", "json": "application/json",
}
DATA = ("csv", "json", "xlsx")


@dataclass(frozen=True)
class Artifact:
    kind: str       # image | audio | video | document | data
    path: Path
    mime: str
    made_by: str    # the id of the card
    privacy: str    # of the request it was made for


def kind_of(name: str) -> tuple[str, str]:
    """(kind, MIME type) by the file extension; an unknown one is data."""
    ext = Path(name).suffix.lower().lstrip(".")
    mime = MIME.get(ext)
    if mime is None:
        return "data", "application/octet-stream"
    kind = mime.partition("/")[0]
    return kind if kind in ("image", "audio", "video") else "data" if ext in DATA else "document", mime
