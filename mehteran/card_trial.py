"""What the Setup page needs for the cards of the user (cards.py), beside the routes of web.py: the trial of a card in the background, and the
inputs of a ComfyUI workflow in words.

- A trial (sockets.verify) makes one small result and takes minutes, so it runs in a thread: one at a time, with its progress, and the user
  can stop it. It starts only by a request of the page.
- The page shows a workflow to somebody who never read its file: for each input that a card sets, the node's title, the input's name and
  the value that stands there now (places). It sends back only pairs of a node and an input, and cards.py checks them again.
"""

from __future__ import annotations

import threading

from . import cards, comfyui, sockets
from .i18n import current, message_of, set_request, t

VALUE_CHARS = 120
TEXT_CHOICES = 40


class Trial:
    """One trial at a time, in a thread of this process."""

    def __init__(self, home):
        self.home, self.lock = home, threading.Lock()
        self.state: dict = {}
        self.stop = threading.Event()
        self.thread: threading.Thread | None = None

    def start(self, card_id: str, name: str, allow_paid: bool, command: list | None = None) -> None:
        """command: of an agent, the one that the user agreed to."""
        with self.lock:
            if self.running():
                raise cards.CardError(t("card_trial_running", name=self.state.get("name")))
            self.stop = threading.Event()
            self.state = {"id": card_id, "name": name, "lines": [], "done": False, "error": None, "cancelled": False}
            self.thread = threading.Thread(target=self._run, args=(card_id, allow_paid, command, self.state, self.stop, current()), name="card-trial", daemon=True)
            self.thread.start()

    def _run(self, card_id: str, allow_paid: bool, command: list | None, state: dict, stop: threading.Event, lang: str) -> None:
        set_request(lang)

        def emit(kind: str, **data) -> None:
            if kind == "progress":
                state["lines"] = [*state["lines"][-19:], str(data.get("text"))[:300]]
        try:
            sockets.verify(card_id, self.home, stop, emit, allow_paid, command=command)
        except InterruptedError:
            state["cancelled"] = True
        except (ValueError, RuntimeError, OSError) as err:  # a refusal, a failure of the part, a server that is gone
            state["error"] = str(message_of(err))[:2000] or type(err).__name__
        except Exception as err:  # noqa: BLE001 - the page gets the kind; the server stays
            print(f"[mehteran cards] {type(err).__name__}: {err}", flush=True)
            state["error"] = t("unexpected_error")
        finally:
            state["done"] = True

    def running(self) -> bool:
        return bool(self.thread and self.thread.is_alive())

    def cancel(self) -> bool:
        if self.running():
            self.stop.set()
            return True
        return False

    def end(self) -> None:
        """At the end of the server: the program of a trial does not stay behind."""
        if self.cancel():
            self.thread.join(10)

    def forget(self, card_id: str) -> None:
        """The card is gone or another one now: what its last trial said is not about it any more."""
        with self.lock:
            if not self.running() and self.state.get("id") == card_id:
                self.state = {}

    def info(self) -> dict:
        return {**self.state, "running": self.running()} if self.state else {}


def places(workflow: dict, inputs: dict) -> dict:
    """{what: [{node, input, title, value}]} of the inputs that a card sets, and under "texts" every text of the workflow that could be the
    description instead. Only for a workflow that comfyui.propose() took."""
    def place(node_id: str, name: str) -> dict:
        node = workflow.get(node_id) or {}
        meta = node.get("_meta") if isinstance(node.get("_meta"), dict) else {}
        value = (node.get("inputs") or {}).get(name)
        return {"node": node_id, "input": name, "title": str(meta.get("title") or node.get("class_type") or node_id)[:80],
                "value": " ".join(str(value).split())[:VALUE_CHARS]}
    texts = [[node_id, name] for node_id, node in workflow.items() for name, value in node["inputs"].items() if comfyui._is(value, str)]
    first = [target for target in inputs.get("prompt", []) if target in texts]
    return {**{key: [place(*target) for target in targets] for key, targets in inputs.items()},
            "texts": [place(*target) for target in [*first, *sorted((target for target in texts if target not in first), key=lambda target: target[1] not in comfyui.TEXTS)][:TEXT_CHOICES]]}
