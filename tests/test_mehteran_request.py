"""The limits of a piece of work (mehteran/request.py): what a request accepts, and that narrow() widens nothing."""

import dataclasses
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mehteran.request import Request  # noqa: E402

TIGHT = Request(origin="schedule", workspace_id="p1", memory_scopes=frozenset({"project"}), privacy="local", access="read",
                allow_paid=frozenset({"a"}), subscriptions=False, timeout=60)


class RequestTests(unittest.TestCase):
    def test_nothing_paid_and_no_folder_unless_said(self):
        plain = Request()
        self.assertEqual((plain.owner_id, plain.access, plain.allow_paid), ("local", "chat", frozenset()))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            plain.privacy = ""

    def test_schedules_and_batches_are_unattended(self):
        self.assertEqual([Request(origin=o).unattended for o in ("chat", "run", "schedule", "batch")], [False, False, True, True])

    def test_an_unknown_value_is_refused(self):
        for bad in ({"privacy": "Local"}, {"privacy": None}, {"access": "root"}, {"origin": "web"}, {"timeout": 0}, {"timeout": float("nan")}):
            with self.subTest(bad), self.assertRaises(ValueError):
                Request(**bad)

    def test_a_set_of_the_caller_cannot_widen_it_later(self):
        paid = {"a"}
        request = Request(allow_paid=paid)
        paid.add("b")
        self.assertEqual(request.allow_paid, {"a"})


class NarrowTests(unittest.TestCase):
    WIDER = {
        "owner_id": ["other"], "origin": ["chat", "run", "batch"], "workspace_id": ["p2", ""],
        "memory_scopes": [frozenset({"personal"}), frozenset({"personal", "project"})], "privacy": [""], "access": ["edit"],
        "allow_paid": [frozenset({"b"}), frozenset({"a", "b"})], "subscriptions": [True], "timeout": [61, float("inf"), float("nan"), 0],
    }

    def test_no_field_can_be_widened(self):
        # A new field needs its line here: actor_id is the only one that is free.
        self.assertEqual({f.name for f in dataclasses.fields(Request)}, {*self.WIDER, "actor_id"})
        for name, values in self.WIDER.items():
            for value in values:
                with self.subTest(name, value=value), self.assertRaises(ValueError):
                    TIGHT.narrow(**{name: value})

    def test_one_wider_field_refuses_the_narrower_ones_with_it(self):
        with self.assertRaisesRegex(ValueError, "timeout"):
            TIGHT.narrow(access="chat", timeout=61)

    def test_a_project_cannot_be_taken_on(self):
        with self.assertRaises(ValueError):
            Request().narrow(workspace_id="p1")

    def test_less_is_allowed(self):
        less = Request(access="edit", allow_paid=frozenset({"a", "b"})).narrow(
            actor_id="agent:x", memory_scopes=frozenset(), privacy="local", access="read", allow_paid=frozenset({"b"}), timeout=10)
        self.assertEqual((less.actor_id, less.memory_scopes, less.privacy, less.access, less.allow_paid, less.timeout),
                         ("agent:x", frozenset(), "local", "read", {"b"}, 10))
        self.assertEqual(TIGHT.narrow(), TIGHT)
        self.assertTrue(TIGHT.narrow(actor_id="agent:x").unattended)


if __name__ == "__main__":
    unittest.main()
