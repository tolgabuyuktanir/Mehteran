"""The rules of the cards, in one place: whether a request may use a card. The privacy, the cost and the trust of a card
are checked nowhere else; sockets.py adds that work which may cost money or leave this computer is what the card's trial found.

check() runs twice: when the work is accepted, and again right before it runs, then with `home`, because a card may have
changed in between. The limits of a folder and of commands stay with their own guards.
"""

from __future__ import annotations

from pathlib import Path

from . import cards
from .i18n import t
from .request import Request


def check(request: Request, card: cards.Card, home: Path | None = None) -> str | None:
    """The message for the user when the request may not use the card, or None. With `home`, the card as it is now must
    pass too, not only the one that the caller holds."""
    seen = [card]
    if home is not None:
        now = cards.find(card.id, home)
        if now is None:
            return cards.problem(card.id, home)
        seen.append(now)
    return next(filter(None, (_refusal(request, one) for one in seen)), None)


def _refusal(request: Request, card: cards.Card) -> str | None:
    if request.privacy == "local" and card.runs != "local":
        return t("card_runs_unknown" if card.runs != "cloud" else "chat_privacy_refused" if request.origin == "chat" else "privacy_refused", name=card.name)
    if card.cost not in ("free", "subscription") and card.id not in request.allow_paid:
        return t("card_paid_refused" if card.cost == "paid" else "card_cost_unknown", name=card.name)
    if card.kind == "agent" and request.access not in card.access:
        return t("chat_access_unsupported", name=card.name)
    if request.unattended and card.trust not in ("builtin", "verified"):
        return t("card_unverified", name=card.name)
    return None
