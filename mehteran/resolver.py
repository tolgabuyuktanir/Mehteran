"""Which cards can do a piece of work for a request, and why the others cannot. It scores nothing, calls no model and
starts nothing: the same input gives the same answer.
"""

from __future__ import annotations

from pathlib import Path

from . import cards, policy
from .request import Request


def resolve(request: Request, wanted: str, home: Path, named: str = "", ask: bool = True) -> tuple[list[cards.Card], dict[str, str]]:
    """(the cards that provide `wanted` and can be used now, the local ones first; {card id: why not} of the others).
    named: the card that the user chose. Only that one is looked at: when it cannot be used, no other takes its place.
    ask: False asks no server whether it answers, so that nothing waits for one; the work itself then says that it does not."""
    found = [card for card in cards.capabilities(home) if card.provides == wanted and named in ("", card.id)]
    if named and not found:
        return [], {named: cards.problem(named, home)}
    refused = {card.id: problem for card in found if (problem := policy.check(request, card) or ((ask or card.socket == "builtin") and cards.ready(card, home)))}
    return sorted((card for card in found if card.id not in refused), key=lambda card: card.runs != "local"), refused
