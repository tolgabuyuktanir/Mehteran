"""Pictures that a model makes in a chat: the tools make_image and wait_for_image.

- The drawing runs in Mehteran (images.make), not in the process of the model's tool. That process writes a call into a file and reads the
  answer from one, as for the tasks of asks.py (asks.Client there, Served here). It gets no key, no picture and no path: a file name and a sentence.
- A card does the work (cards.py), found by resolver.py for the request of the turn. That request allows no paid card, and only a free card that runs
  on this computer is taken: a file that the model reads may make it ask for pictures, so a call can neither cost money nor send anything out.
- The limits are checked here, whatever the call says: MAX_IMAGES for one message, over all the passes of its turn, the shapes, and the length
  of the description.
- A picture lands with the files that the code of the turn made (chat_code.place), under a name that no file of the chat has: the reply shows
  it, and run_python opens it by that name, in this turn and later.
- A call answers after SECONDS at the latest. The drawing goes on, and wait_for_image gets it. One that still runs when the turn ends is stopped.
"""

from __future__ import annotations

import re
import shutil
import threading
from pathlib import Path

from . import asks, i18n, images, localtools, nodes, paths, resolver
from .cards import Card
from .request import Request

TOOL, WAIT = "make_image", "wait_for_image"
MAX_IMAGES = 3
SECONDS = 50  # of one call: Codex ends a call after 60
DESCRIPTION_LIMIT = 2000
# Words of a message that may ask for a picture, in the languages of the web interface: a model on this computer has little room for tools.
WANTED = re.compile(r"picture|image|illustrat|\bdraw|drawing|photo|\blogo|poster|\bicon|wallpaper|sketch|\bpaint|portrait"
                    r"|resim|görsel|çiz|fotoğraf|illüstrasyon|afiş|\bbild|zeichn|\bfoto|plakat|imagen|dibuj|ilustra|cartel|dessin|affiche"
                    r"|immagin|disegn|illustr|imagem|desenh|\bslik|crta|imazh|vizat|pikturë|şəkil|rəsm|gambar|lukis"
                    r"|картин|изображ|рисун|рисов|нарису|фото|иллюстр|صورة|صور|رسم|تصویر|عکس|نقاشی|بکش|خاکہ"
                    r"|图片|圖片|图像|圖像|插图|插圖|照片|画|畫|画像|イラスト|写真|絵|描", re.I)
SYSTEM = (f"You can make pictures with {TOOL}: an illustration, a photo-like image, a logo, when the user asks for one. It is not for charts of data. "
          "The picture is shown to the user under your reply: write no link to it and no path. Say that you made a picture only after the tool said so.")


def wanted(messages: list[dict]) -> bool:
    """May one of the user's last messages ask for a picture, by its words."""
    return any(WANTED.search(m["text"]) for m in [m for m in messages if m["role"] == "user"][-3:])


def card(request: Request, home: Path) -> Card | None:
    """The card that draws for this request, or None: the first free one on this computer that finds the memory it needs there.
    No server is asked: this runs for each message, and a server that is off for a moment must not end the session of the model's tool."""
    for found in resolver.resolve(request, "image.generate", home, ask=False)[0]:
        ram = localtools.memory() if found.needs.get("memory") else None
        if found.runs == "local" and found.cost == "free" and not (ram and ram < found.needs["memory"]):
            return found
    return None


def definitions() -> list[dict]:
    """The two tools for the model."""
    return [
        {"name": TOOL, "description": "Draws one picture from a description, with a model on the user's computer, and shows it to the user under your reply. "
                                      f"A picture takes a minute or more. One message may have at most {MAX_IMAGES} pictures.",
         "inputSchema": {"type": "object", "required": ["description"], "properties": {
             "description": {"type": "string", "description": f"What the picture shows, in English, in at most {DESCRIPTION_LIMIT} characters: the subject, the "
                                                              "style, the light, the colours, and a text that stands in it in quotes."},
             "shape": {"type": "string", "enum": list(images.SHAPES), "description": "Its form. Without it: square."}}},
         "annotations": {"readOnlyHint": True, "destructiveHint": False}},
        {"name": WAIT, "description": f"Waits for the pictures of {TOOL} that are still being drawn, and says what became of them.",
         "inputSchema": {"type": "object", "properties": {}}, "annotations": {"readOnlyHint": True, "destructiveHint": False}}]


class Served(asks.Serving):
    """Mehteran's side, for one attempt of a turn: `with Served(...)` draws the pictures that the model asks for until the block ends, and
    then stops those that are still being drawn. folder: where the calls come in; stage: where a drawing is written; place: where the
    finished picture goes; taken: the names of the chat's files. items: the pictures of the turn so far, [{name, status, error}]; they
    change under `lock`, and those of an earlier pass count."""

    def __init__(self, folder: Path, request: Request, card: Card, home: Path, stage: Path, place: Path, taken: set[str], lang: str, items: list, lock):
        self.request, self.card, self.home, self.stage, self.place = request, card, home, stage, place
        self.taken, self.items, self.lock = {name.casefold() for name in taken}, items, lock
        self.changed = threading.Condition(lock)
        self.first = len(items)                 # the pictures from here on are of this attempt
        self.given = set(range(self.first))     # the pictures whose outcome the model has
        shutil.rmtree(folder, ignore_errors=True)  # a retry or a later pass: the calls of the one before
        super().__init__(folder, lang, definitions())

    def ended(self) -> None:
        with self.changed:
            self.changed.notify_all()

    def forget(self) -> None:
        """Takes back the pictures of this attempt: the model starts anew and does not know them."""
        with self.lock:
            for item in self.items[self.first:]:
                if item["name"]:
                    (self.place / item["name"]).unlink(missing_ok=True)
            del self.items[self.first:]

    def answer(self, tool: str, given: dict) -> dict:
        if tool == WAIT:
            with self.lock:
                mine = [n for n in range(len(self.items)) if n not in self.given]
            return {"text": self._results(mine) if mine else "No picture is being drawn, and you have all results."}
        if tool != TOOL:
            return {"error": "There is no such tool."}
        description, shape = given.get("description"), given.get("shape") or "square"
        if not isinstance(description, str) or not description.strip() or len(description) > DESCRIPTION_LIMIT:
            return {"error": f"A picture needs a description of at most {DESCRIPTION_LIMIT} characters."}
        if shape not in images.SHAPES:
            return {"error": "\"shape\" is one of: " + ", ".join(images.SHAPES)}
        with self.lock:
            if len(self.items) >= MAX_IMAGES:
                return {"error": f"One message may ask for at most {MAX_IMAGES} pictures, and it did. Answer the user with what there is."}
            n = len(self.items)
            self.items.append({"name": "", "status": "running", "error": ""})
        self._thread(self._draw, n, description.strip(), shape)
        return {"text": self._results([n])}

    def _draw(self, n: int, description: str, shape: str) -> None:
        item, changes = self.items[n], {"status": "failed"}
        try:
            made = images.make(self.request, self.card, description, shape, self.stage, str(n + 1), self.home, self.abort)
            with self.lock:  # one name is chosen at a time
                if self.abort.is_set():  # a drawing that came to its end after the turn: the folder may serve the next one
                    raise InterruptedError()
                name = self._name(made.path.suffix)
                self.place.mkdir(parents=True, exist_ok=True)
                paths.replace(made.path, self.place / name)
            changes = {"status": "ok", "name": name}
        except InterruptedError:
            changes = {"status": "stopped"}
        except Exception as e:  # noqa: BLE001 - the picture failed; the model goes on without it
            changes["error"] = str(i18n.message_of(e))[:2000] or type(e).__name__
        finally:
            with self.changed:
                item.update(changes)
                self.changed.notify_all()

    def _name(self, ext: str) -> str:
        """A name that no file of the chat and none of this turn has: of two files with one name, code would open only the newer one."""
        number = 1
        while f"picture-{number}{ext}".casefold() in self.taken or (self.place / f"picture-{number}{ext}").exists():
            number += 1
        self.taken.add(f"picture-{number}{ext}".casefold())
        return f"picture-{number}{ext}"

    def _results(self, mine: list[int]) -> str:
        """What became of these pictures, when all ended or SECONDS are over."""
        def running() -> list[int]:
            return [n for n in mine if self.items[n]["status"] == "running"]
        with self.changed:
            self.changed.wait_for(lambda: self.abort.is_set() or not running(), SECONDS)
            left = running()
            ended = [(n + 1, dict(self.items[n])) for n in mine if n not in left and n not in self.given]
            self.given.update(n - 1 for n, _ in ended)
        parts = []
        for number, item in ended:
            if item["status"] == "ok":
                parts.append(f"Picture {number} is made. The user sees it under your reply; its file is {item['name']}.")
            elif item["status"] == "stopped":
                parts.append(f"Picture {number} was stopped.")
            else:
                parts.append(f"Picture {number} was not made.\n" + nodes.wrap_data("reason", item["error"].replace(str(Path.home()), "~")))
        if left:
            parts.append(f"Still being drawn: {', '.join(f'picture {n + 1}' for n in left)}. Call {WAIT} for the outcome. A picture that is still "
                         "being drawn when you answer the user is stopped.")
        return "\n\n".join(parts) or "Another call of yours already gave these results."
