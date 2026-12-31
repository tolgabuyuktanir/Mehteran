"""The shared modules of the orchestrator: the rules of the cards (policy.py), the choice (resolver.py), the kinds of
files (artifacts.py), and that none of them names a product."""

import re
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mehteran import artifacts, cards, images, policy, providers, resolver  # noqa: E402
from mehteran.cards import Card  # noqa: E402
from mehteran.request import Request  # noqa: E402

HOME = Path("no-such-home")
FREE = Card("free", "capability", "Free", runs="local", cost="free", trust="builtin", provides="image.generate")
PAID = Card("paid", "capability", "Paid", runs="cloud", cost="paid", trust="builtin", provides="image.generate")
VOICE = replace(FREE, id="voice", provides="speech.synthesize")


def key(message):
    """The key of a message, whatever its text is."""
    return getattr(message, "key", message)


class PolicyTests(unittest.TestCase):
    def refused(self, card, home=None, **limits):
        return key(policy.check(Request(**limits), card, home))

    def test_privacy(self):
        allowed = {"allow_paid": {"paid"}}
        self.assertIsNone(self.refused(FREE, privacy="local"))
        self.assertIsNone(self.refused(PAID, **allowed))
        self.assertEqual(self.refused(PAID, privacy="local", **allowed), "chat_privacy_refused")
        self.assertEqual(self.refused(PAID, privacy="local", origin="run", **allowed), "privacy_refused")
        self.assertEqual(self.refused(replace(FREE, runs="unknown"), privacy="local"), "card_runs_unknown")

    def test_cost(self):
        self.assertEqual(self.refused(PAID), "card_paid_refused")
        self.assertEqual(self.refused(PAID, allow_paid={"another"}), "card_paid_refused")
        self.assertEqual(self.refused(replace(FREE, cost="unknown")), "card_cost_unknown")
        self.assertIsNone(self.refused(replace(PAID, cost="subscription")))

    def test_an_unverified_card_needs_somebody_there(self):
        new = replace(FREE, trust="unverified")
        self.assertIsNone(self.refused(new))
        for origin in ("schedule", "batch"):
            self.assertEqual(self.refused(new, origin=origin), "card_unverified")
            self.assertIsNone(self.refused(replace(new, trust="verified"), origin=origin))
            self.assertIsNone(self.refused(FREE, origin=origin))

    def test_a_card_that_says_nothing_gets_nothing(self):
        blank = Card("x", "capability", "X")
        self.assertEqual(self.refused(blank), "card_cost_unknown")
        self.assertEqual(self.refused(blank, privacy="local"), "card_runs_unknown")

    def test_with_the_home_the_card_is_read_again(self):
        for now, reason in ((replace(FREE, runs="cloud"), "chat_privacy_refused"), (replace(FREE, cost="paid"), "card_paid_refused"),
                            (PAID, "card_missing"), (FREE, None)):
            with self.subTest(reason), mock.patch.object(images, "CARDS", (now,)):
                self.assertEqual(self.refused(FREE, HOME, privacy="local"), reason)
        with mock.patch.object(images, "CARDS", (FREE,)):  # and the card that the caller holds must pass too
            self.assertEqual(self.refused(replace(FREE, cost="paid"), HOME), "card_paid_refused")


class ResolverTests(unittest.TestCase):
    def resolve(self, request, *found, named="", missing=()):
        with mock.patch.object(images, "CARDS", found), \
                mock.patch.object(images, "ready", side_effect=lambda card, home: "not installed" if card.id in missing else None):
            usable, refused = resolver.resolve(request, "image.generate", HOME, named)
        return [card.id for card in usable], {card_id: key(why) for card_id, why in refused.items()}

    def test_what_fits_the_local_ones_first_and_why_not_the_others(self):
        both = Request(allow_paid={"paid"})
        self.assertEqual(self.resolve(both, PAID, VOICE, FREE), (["free", "paid"], {}))
        self.assertEqual(self.resolve(Request(), PAID, VOICE, FREE), (["free"], {"paid": "card_paid_refused"}))
        self.assertEqual(self.resolve(both, PAID, FREE, missing=("free",)), (["paid"], {"free": "not installed"}))

    def test_a_named_card_is_never_replaced(self):
        self.assertEqual(self.resolve(Request(), PAID, FREE, named="paid"), ([], {"paid": "card_paid_refused"}))
        self.assertEqual(self.resolve(Request(allow_paid={"paid"}), PAID, FREE, named="paid"), (["paid"], {}))
        self.assertEqual(self.resolve(Request(), PAID, FREE, missing=("free",), named="free"), ([], {"free": "not installed"}))
        for wrong in ("gone", "voice"):
            self.assertEqual(self.resolve(Request(), FREE, VOICE, named=wrong), ([], {wrong: "card_missing"}))


class CardTests(unittest.TestCase):
    def test_the_built_in_pictures(self):
        self.assertEqual({card.id: (card.runs, card.cost) for card in cards.capabilities(HOME)},
                         {"image-local": ("local", "free"), "image-openai": ("cloud", "paid"), "image-gemini": ("cloud", "paid")})

    def test_an_unknown_card_is_not_ready(self):
        self.assertEqual(key(cards.ready(FREE, HOME)), "card_missing")

    def test_the_kind_of_a_file(self):
        for name, expected in (("a.PNG", ("image", "image/png")), ("a.svg", ("image", "image/svg+xml")), ("a.mp3", ("audio", "audio/mpeg")),
                               ("a.mp4", ("video", "video/mp4")), ("a.pdf", ("document", "application/pdf")), ("a.csv", ("data", "text/csv")),
                               ("a.b.xyz", ("data", "application/octet-stream")), ("a", ("data", "application/octet-stream"))):
            self.assertEqual(artifacts.kind_of(name), expected)

    def test_the_shared_modules_name_no_product(self):
        names = {*providers.ADAPTERS, "openai", "anthropic", "gemini", "ollama", "comfyui", "litellm", "elevenlabs", "stable-diffusion", "z-image"}
        for module in ("request", "policy", "cards", "resolver", "artifacts"):
            text = (Path(cards.__file__).parent / f"{module}.py").read_text(encoding="utf-8").lower()
            self.assertEqual([name for name in names if re.search(rf"\b{re.escape(name)}\b", text)], [], module)


if __name__ == "__main__":
    unittest.main()
