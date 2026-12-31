"""Scheduled runs (mehteran/schedules.py) and the background server (mehteran/background.py).

The Scheduler is driven by tick(now) with a chosen time; no thread is started and no notification is sent (a list
takes them). The background service file is only written as text; no service is turned on.

Scheduled messages (the kind "prompt") go to a conversation of the Chat tab (mehteran/chat.py) through the real
worker and the fake tool.
"""

import contextlib
import io
import json
import os
import plistlib
import shutil
import sys
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, adapter_cfg, ai, ready_tools, workflow  # noqa: E402

from mehteran import agents, background, chat, cli, i18n, providers, schedules  # noqa: E402
from mehteran.engine import Engine, RunError  # noqa: E402
from mehteran.http_errors import HTTPError  # noqa: E402

TOPIC = "  - {id: topic, type: text, default: news}\n"
FLOW = workflow(ai("say", "TASK:say Say {{inputs.topic}}."), [], inputs=TOPIC).replace("id: test-flow", "id: daily")
FILE_FLOW = workflow(ai("say", "TASK:say Read {{inputs.doc}}."), [],
                     inputs="  - {id: doc, type: file}\n").replace("id: test-flow", "id: needs-file")
DAILY = {"days": [0, 1, 2, 3, 4, 5, 6], "time": "08:00"}


def at(text: str) -> float:
    return datetime.fromisoformat(text).timestamp()


def once(seconds: float = 2 * 86400) -> dict:
    """A one-off rule for a time that many seconds from now."""
    return {"at": datetime.fromtimestamp(time.time() + seconds).strftime("%Y-%m-%dT%H:%M")}


class RuleTests(unittest.TestCase):
    def test_the_next_time_of_days_and_a_time(self):
        weekdays = {"days": [0, 1, 2, 3, 4], "time": "08:30"}
        self.assertEqual(schedules.next_time(weekdays, at("2026-11-13 07:00")), at("2026-11-13 08:30"))  # Friday
        self.assertEqual(schedules.next_time(weekdays, at("2026-11-13 08:30")), at("2026-11-16 08:30"))  # then Monday
        self.assertEqual(schedules.next_time({"every_hours": 6}, 1000.0), 1000.0 + 6 * 3600)

    def test_the_refusal_of_a_rule_names_the_three_kinds(self):
        for lang, parts in (("en", ("day", "168", "date")), ("tr", ("gün", "168", "tarih"))):
            i18n.set_request(lang)
            try:
                with self.assertRaises(RunError) as caught:
                    schedules.clean_rule({"at": "tomorrow"})
            finally:
                i18n.set_request(None)
            for part in parts:
                self.assertIn(part, str(caught.exception.messages[0]), lang)

    def test_a_bad_rule_is_refused(self):
        for rule in (None, {}, {"days": [], "time": "08:00"}, {"days": [7], "time": "08:00"}, {"days": [1], "time": "8:00"},
                     {"days": [1], "time": "24:00"}, {"every_hours": 0}, {"every_hours": 169}, {"every_hours": True},
                     {"days": [True], "time": "08:00"}):
            with self.assertRaises(RunError, msg=rule):
                schedules.clean_rule(rule)
        self.assertEqual(schedules.clean_rule({"days": [3, 1, 1], "time": "07:05", "x": 1}), {"days": [1, 3], "time": "07:05"})

    def test_a_one_off_rule_names_one_time(self):
        rule = schedules.clean_rule({"at": "2026-12-31T08:05", "days": [1], "x": 1})
        self.assertEqual(rule, {"at": "2026-12-31T08:05"})
        self.assertEqual(schedules.next_time(rule, 0.0), at("2026-12-31 08:05"))
        self.assertEqual(schedules.next_time(rule, at("2027-06-01 00:00")), at("2026-12-31 08:05"))  # also when it passed
        for bad in ("2026-12-31", "2026-12-31 08:05", "2026-02-30T08:05", "2026-12-31T24:00", "2026-12-31T08:05:00",
                    "2026-12-31T08:05\n", 1798700000, None, ""):
            with self.assertRaises(RunError, msg=bad):
                schedules.clean_rule({"at": bad})


class FolderRuleTests(HomeCase):
    """A folder rule: a new file in a folder starts a run with it. The Scheduler is driven by tick(now) with a fake
    clock that moves 15 seconds at each look; the model is the fake tool."""

    def setUp(self):
        super().setUp()
        (self.home / "templates").mkdir(parents=True, exist_ok=True)
        (self.home / "templates" / "needs-file.yaml").write_text(FILE_FLOW, encoding="utf-8")
        (self.home / "templates" / "daily.yaml").write_text(FLOW, encoding="utf-8")
        self.eng = self.engine()
        self.sent = []
        self.scheduler = schedules.Scheduler(self.eng, notify_fn=lambda title, text: self.sent.append(text))
        self.watched = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.watched, True)
        self.clock = time.time()

    def rule(self, pattern="*"):
        return {"kind": "folder", "path": str(self.watched), "pattern": pattern}

    def make(self, pattern="*"):
        return schedules.create(self.eng, "user:needs-file", {}, self.rule(pattern))

    def drop(self, name, text="x"):
        (self.watched / name).write_text(text, encoding="utf-8")

    def look(self):
        self.clock += schedules.FOLDER_POLL
        started = self.scheduler.tick(self.clock)
        for run_id in started:
            self.assertEqual(self.eng.wait(run_id, 30), "succeeded")
        return started

    def test_the_rule_is_checked(self):
        rule = schedules.clean_rule({"kind": "folder", "path": str(self.watched), "x": 1})
        self.assertEqual(rule, {"kind": "folder", "path": str(self.watched), "pattern": "*"})
        self.assertEqual(schedules.clean_rule(self.rule(" *.pdf "))["pattern"], "*.pdf")
        for bad in ({"kind": "folder"}, {"kind": "folder", "path": "relative/folder"}, {"kind": "folder", "path": 3},
                    {"kind": "folder", "path": str(self.watched / "missing")},
                    {"kind": "folder", "path": str(self.watched / "x") + "\0"},
                    {**self.rule(), "pattern": "sub/*.pdf"}, {**self.rule(), "pattern": "a\\b"},
                    {**self.rule(), "pattern": "  "}, {**self.rule(), "pattern": 5}, {**self.rule(), "pattern": "x" * 101}):
            with self.assertRaises(RunError, msg=bad):
                schedules.clean_rule(bad)
        self.drop("a.txt")
        with self.assertRaises(RunError):  # a path that is a file, not a folder
            schedules.clean_rule({"kind": "folder", "path": str(self.watched / "a.txt")})

    def test_the_workflow_needs_a_file_input(self):
        with self.assertRaises(RunError):
            schedules.create(self.eng, "user:daily", {"topic": "x"}, self.rule())
        item = self.make()
        self.assertEqual(item["rule"], self.rule())
        self.assertNotIn("seen", schedules.listing(self.eng)[0])
        with self.assertRaises(RunError):  # no file to give it: "Run now" has no meaning
            schedules.run_now(self.eng, item["id"])

    def test_files_there_at_the_start_do_not_run_and_a_new_one_runs_after_two_looks(self):
        self.drop("old.txt")
        item = self.make()
        self.assertEqual(self.look(), [])
        self.assertEqual(self.look(), [])
        self.drop("new.txt")
        self.assertEqual(self.look(), [])  # seen once: it may still be growing
        [run_id] = self.look()  # the same at the second look
        self.assertIn("new.txt", json.dumps(self.eng.get(run_id)["inputs"]))
        self.assertEqual(self.eng.store.run(run_id)["schedule"], item["id"])
        self.assertEqual(self.look(), [])  # once only
        self.assertEqual(sorted(p.name for p in self.watched.iterdir()), ["new.txt", "old.txt"])  # nothing written

    def test_a_file_that_still_grows_waits(self):
        self.make()
        self.drop("big.txt", "a")
        self.assertEqual(self.look(), [])
        self.drop("big.txt", "a longer text")
        self.assertEqual(self.look(), [])  # the size changed since the last look
        self.assertEqual(len(self.look()), 1)

    def test_what_is_not_a_new_file_is_skipped(self):
        self.make()
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, outside, True)
        (outside / "target.txt").write_text("x", encoding="utf-8")
        for name in (".hidden.txt", "~$draft.txt", "a.part", "b.crdownload", "c.TMP"):
            self.drop(name)
        (self.watched / "sub").mkdir()
        (self.watched / "sub" / "inside.txt").write_text("x", encoding="utf-8")
        (self.watched / "dir.txt").mkdir()
        try:
            (self.watched / "link.txt").symlink_to(outside / "target.txt")
        except OSError:
            pass  # no links on this system
        self.drop("real.txt")
        self.assertEqual(self.look(), [])
        [run_id] = self.look()
        self.assertIn("real.txt", json.dumps(self.eng.get(run_id)["inputs"]))
        self.assertEqual(self.look(), [])
        self.assertEqual(self.look(), [])

    def test_a_file_that_becomes_another_one_after_the_look_is_not_read(self):
        self.make()
        private = self.tmp / "private.txt"
        private.write_text("mine", encoding="utf-8")
        look = schedules._look

        def swapped(how):
            def then(rule):
                found = look(rule)
                (self.watched / "a.txt").unlink()
                how()
                return found
            return then

        def link():
            try:
                (self.watched / "a.txt").symlink_to(private)
            except OSError:
                self.skipTest("no links on this system")
        for how in (link, lambda: self.drop("a.txt", "another text"), lambda: None):
            self.drop("a.txt", "mine")
            self.look()
            with mock.patch.object(schedules, "_look", swapped(how)):
                self.assertEqual(self.look(), [])
            (self.watched / "a.txt").unlink(missing_ok=True)
            self.assertIsNone(schedules.load(self.home)[0]["last_error"])
            self.look()  # it is gone: forgotten
        self.drop("a.txt", "mine")
        self.look()
        [run_id] = self.look()
        [stored] = (self.eng.run_dir(run_id) / "inputs").rglob("a.txt")
        self.assertEqual(stored.read_text(encoding="utf-8"), "mine")
        self.assertTrue((self.watched / "a.txt").exists(), "the folder is not changed")

    def test_a_file_that_no_run_can_take_is_not_copied_and_does_not_hold_the_others(self):
        self.make()
        self.drop("a.txt", "x" * 100)
        self.drop("b.txt", "small")
        self.look()
        with mock.patch.object(schedules, "FILES_SIZE_LIMIT", 50), mock.patch.object(schedules, "open", side_effect=open, create=True) as opened:
            [run_id] = self.look()
            self.assertEqual(len(self.sent), 1)
            self.assertIn("a.txt", self.sent[0])
            self.assertIn("a.txt", schedules.load(self.home)[0]["last_error"])
            self.assertIn("b.txt", json.dumps(self.eng.get(run_id)["inputs"]))
            self.assertEqual([Path(call.args[0]).name for call in opened.call_args_list if call.args[1:] == ("xb",)], ["b.txt"])
            self.assertEqual(self.look(), [])
        self.assertEqual(len([text for text in self.sent if "a.txt" in text]), 1)  # told once

    def test_a_copy_that_fails_or_a_full_disk_keeps_the_file_waiting(self):
        self.make()
        self.drop("a.txt")
        self.look()
        full = mock.patch.object(schedules.shutil, "disk_usage", return_value=mock.Mock(free=0))
        broken = mock.patch.object(schedules, "open", side_effect=OSError(28, "No space left on device"), create=True)
        for problem in (full, broken):
            with problem:
                self.assertEqual(self.look(), [])
            self.assertTrue(schedules.load(self.home)[0]["last_error"])
        self.assertEqual(len(self.look()), 1)

    def test_the_pattern_and_the_formats_choose_the_files(self):
        self.make("*.csv")
        self.drop("a.txt")
        self.drop("B.CSV")
        self.look()
        [run_id] = self.look()
        self.assertIn("B.CSV", json.dumps(self.eng.get(run_id)["inputs"]))
        schedules.update(self.eng, schedules.load(self.home)[0]["id"], {"rule": self.rule("*")})  # a new rule: a new start
        self.drop("c.xyz")  # a format that no input reads
        self.look()
        self.assertEqual(self.look(), [])
        self.assertIsNone(schedules.load(self.home)[0]["last_error"])

    def test_at_most_five_runs_start_at_a_look(self):
        self.make()
        for number in range(7):
            self.drop(f"f{number}.txt")
        self.assertEqual(self.look(), [])
        self.assertEqual(len(self.look()), schedules.FOLDER_RUNS)
        self.assertEqual(len(self.look()), 2)  # the others waited
        self.assertEqual(self.look(), [])

    def test_a_restart_does_not_run_old_files_again(self):
        self.make()
        self.drop("a.txt")
        self.look()
        self.assertEqual(len(self.look()), 1)
        self.drop("b.txt")
        self.look()  # b is seen once, then Mehteran closes
        again = schedules.Scheduler(self.eng, notify_fn=lambda title, text: None)
        self.clock += 3600
        [run_id] = again.tick(self.clock)  # b, as it was the same; a does not run again
        self.assertEqual(self.eng.wait(run_id, 30), "succeeded")
        self.clock += 3600
        self.assertEqual(again.tick(self.clock), [])

    def test_a_missing_folder_is_marked_and_the_loop_goes_on(self):
        self.make()
        shutil.rmtree(self.watched)
        self.assertEqual(self.look(), [])
        [saved] = schedules.load(self.home)
        self.assertTrue(saved["folder_gone"] and saved["last_error"] and saved["enabled"])
        self.assertEqual(len(self.sent), 1)
        self.assertEqual(self.look(), [])
        self.assertEqual(len(self.sent), 1)  # told once
        self.watched.mkdir()
        self.drop("again.txt")
        self.look()
        self.assertEqual(len(self.look()), 1)
        [saved] = schedules.load(self.home)
        self.assertFalse(saved["folder_gone"])
        self.assertIsNone(saved["last_error"])

    def test_a_workflow_that_cannot_start_keeps_the_file_waiting(self):
        self.make()
        (self.home / "templates" / "needs-file.yaml").unlink()
        self.drop("a.txt")
        self.look()
        self.assertEqual(self.look(), [])
        self.assertTrue(schedules.load(self.home)[0]["last_error"])
        (self.home / "templates" / "needs-file.yaml").write_text(FILE_FLOW, encoding="utf-8")
        self.assertEqual(len(self.look()), 1)
        self.assertIsNone(schedules.load(self.home)[0]["last_error"])

    def test_a_looks_wake_up_is_not_a_second_look(self):
        self.make()
        self.drop("a.txt")
        self.clock += 100
        self.scheduler.tick(self.clock)
        self.assertEqual(self.scheduler.tick(self.clock + 1), [])  # one second later: the same look
        [run_id] = self.scheduler.tick(self.clock + schedules.FOLDER_POLL)
        self.assertEqual(self.eng.wait(run_id, 30), "succeeded")


class ScheduleTests(HomeCase):
    def setUp(self):
        super().setUp()
        (self.home / "templates").mkdir(parents=True, exist_ok=True)
        (self.home / "templates" / "daily.yaml").write_text(FLOW, encoding="utf-8")
        (self.home / "templates" / "needs-file.yaml").write_text(FILE_FLOW, encoding="utf-8")
        self.sent = []
        self.eng = self.engine()
        self.scheduler = schedules.Scheduler(self.eng, notify_fn=lambda title, text: self.sent.append(text))

    def make(self, **more):
        return schedules.create(self.eng, "user:daily", {"topic": "rain"}, more.pop("rule", DAILY), **more)

    def test_a_schedule_starts_its_run_at_its_time_with_its_inputs(self):
        item = self.make(name="Morning")
        self.assertEqual(self.scheduler.tick(item["next_at"] - 60), [])
        [run_id] = self.scheduler.tick(item["next_at"] + 1)
        self.assertEqual(self.eng.wait(run_id, 30), "succeeded")
        run = self.eng.get(run_id)
        self.assertEqual(run["inputs"]["topic"], "rain")
        self.assertEqual(self.eng.store.run(run_id)["schedule"], item["id"])
        saved = schedules.load(self.home)[0]
        self.assertEqual(saved["last_run"], run_id)
        self.assertGreater(saved["next_at"], item["next_at"])
        self.scheduler.tick(item["next_at"] + 2)
        self.assertEqual(self.sent, ["“Morning” is ready."])  # once per status
        self.scheduler.tick(item["next_at"] + 3)
        self.assertEqual(len(self.sent), 1)

    def test_times_missed_while_closed_start_one_run(self):
        item = self.make()
        started = self.scheduler.tick(item["next_at"] + 5 * 86400)  # five days later
        self.assertEqual(len(started), 1)
        self.eng.wait(started[0], 30)
        self.assertEqual(self.scheduler.tick(item["next_at"] + 5 * 86400 + 60), [])

    def test_a_running_previous_run_skips_the_time(self):
        item = self.make()
        [first] = self.scheduler.tick(item["next_at"] + 1)
        self.eng.wait(first, 30)
        self.eng.store.update_run(first, status="running")
        later = schedules.load(self.home)[0]["next_at"]
        self.assertEqual(self.scheduler.tick(later + 1), [])
        self.assertIn("still running", schedules.load(self.home)[0]["last_error"])
        self.eng.store.update_run(first, status="waiting_approval")  # waiting for a person does not hold it up
        [second] = self.scheduler.tick(schedules.load(self.home)[0]["next_at"] + 1)
        self.eng.wait(second, 30)

    def test_a_paused_schedule_does_not_start_and_resumes_from_now(self):
        item = self.make()
        schedules.update(self.eng, item["id"], {"enabled": False})
        self.assertEqual(self.scheduler.tick(item["next_at"] + 86400 * 3), [])
        resumed = schedules.update(self.eng, item["id"], {"enabled": True})
        self.assertGreater(resumed["next_at"], time.time())

    def test_a_workflow_that_no_longer_starts_is_reported(self):
        item = self.make()
        (self.home / "templates" / "daily.yaml").unlink()
        self.assertEqual(self.scheduler.tick(item["next_at"] + 1), [])
        self.assertTrue(schedules.load(self.home)[0]["last_error"])
        self.assertTrue(self.sent and "could not start" in self.sent[0])

    def test_each_run_uses_the_workflow_as_it_is_then(self):
        item = self.make()
        old = {**item, "workflow_yaml": FLOW}  # older versions kept a copy in the schedule
        schedules._save(self.home, [old])
        changed = FLOW.replace("Say {{inputs.topic}}", "Sing {{inputs.topic}}")
        (self.home / "templates" / "daily.yaml").write_text(changed, encoding="utf-8")
        [timed] = self.scheduler.tick(item["next_at"] + 1)
        self.assertEqual(self.eng.wait(timed, 30), "succeeded")
        by_hand = schedules.run_now(self.eng, item["id"])
        self.assertEqual(self.eng.wait(by_hand, 30), "succeeded")
        self.assertEqual([self.eng.get(r)["workflow_yaml"] for r in (timed, by_hand)], [changed, changed])

    def test_a_workflow_that_became_invalid_or_needs_a_file_is_reported(self):
        item = self.make()
        for number, text in enumerate(("nodes: [", FILE_FLOW)):
            (self.home / "templates" / "daily.yaml").write_text(text, encoding="utf-8")
            schedules._change(self.home, item["id"], lambda s: s.update(next_at=item["next_at"], last_error=None))
            self.assertEqual(self.scheduler.tick(item["next_at"] + 1), [])
            self.assertTrue(schedules.load(self.home)[0]["last_error"])
            self.assertEqual(len(self.sent), number + 1)

    def test_what_cannot_be_scheduled(self):
        with self.assertRaises(RunError) as caught:
            schedules.create(self.eng, "user:needs-file", {}, DAILY)
        self.assertIn("file", caught.exception.messages[0])
        with self.assertRaises(RunError):
            schedules.create(self.eng, "user:daily", {"nope": "x"}, DAILY)
        with self.assertRaises(RunError):
            schedules.create(self.eng, "user:daily", {}, {"every_hours": 0})

    def test_a_one_off_run_starts_once_and_is_then_off(self):
        with self.assertRaises(RunError) as caught:
            self.make(rule=once(-3600))
        self.assertIn("future", caught.exception.messages[0])
        item = self.make(rule=once())
        self.assertEqual(self.scheduler.tick(item["next_at"] - 60), [])
        [run_id] = self.scheduler.tick(item["next_at"] + 5 * 86400)  # missed while Mehteran was closed: one run
        self.assertEqual(self.eng.wait(run_id, 30), "succeeded")
        [saved] = schedules.load(self.home)
        self.assertEqual((saved["enabled"], saved["next_at"], saved["last_run"]), (False, item["next_at"], run_id))
        self.assertEqual(self.scheduler.tick(item["next_at"] + 6 * 86400), [])
        self.assertEqual(schedules.update(self.eng, item["id"], {"name": "Renamed", "rule": item["rule"]})["name"], "Renamed")
        with mock.patch("mehteran.schedules.time.time", return_value=item["next_at"] + 60):
            with self.assertRaises(RunError):  # its time has passed: it would start at once
                schedules.update(self.eng, item["id"], {"enabled": True})
            later = once(9 * 86400)
            with self.assertRaises(RunError):
                schedules.update(self.eng, item["id"], {"rule": once(-86400)})
            again = schedules.update(self.eng, item["id"], {"rule": later, "enabled": True})
        self.assertEqual((again["enabled"], again["next_at"]), (True, schedules.next_time(later, 0)))
        self.assertTrue(schedules.load(self.home)[0]["enabled"])

    def test_run_now_delete_and_the_web_routes(self):
        from mehteran.web import App
        with mock.patch("mehteran.history.Automation.kick"):
            app = App(self.eng)
        item = app.schedule_create(None, {"template": "user:daily", "values": {"topic": "sun"}, "rule": {"every_hours": 2}})
        self.assertEqual([s["id"] for s in app.schedule_list(None, {})], [item["id"]])
        run_id = app.schedule_run([None, item["id"]], {})["id"]
        self.assertEqual(self.eng.wait(run_id, 30), "succeeded")
        self.assertEqual(app.schedule_list(None, {})[0]["last_status"], "succeeded")
        self.assertFalse(app.schedule_update([None, item["id"]], {"enabled": False})["enabled"])
        app.schedule_delete([None, item["id"]], {})
        self.assertEqual(app.schedule_list(None, {}), [])
        with self.assertRaises(RunError):
            app.schedule_delete([None, item["id"]], {})


class PromptScheduleTests(HomeCase):
    """A scheduled message: sent to its conversation at its time, with the checks of an unattended turn."""

    def setUp(self):
        super().setUp()
        self.sent = []
        self.eng = self.engine()
        self.chats = chat.Chats(self.eng)
        self.scheduler = schedules.Scheduler(self.eng, notify_fn=lambda title, text: self.sent.append(text), chats=self.chats)

    def make(self, prompt="TASK:news Say hello.", model="fake/small", rule=DAILY, **more):
        return schedules.create_prompt(self.chats, prompt, model, rule, **more)

    def subscriptions(self) -> chat.Chats:
        """Chats whose tools are the adapters "claude" and "codex", signed in with a subscription."""
        engine = Engine(self.home, adapter_cfg())
        engine.awake = False
        engine.tool_states = ready_tools
        return chat.Chats(engine)

    def allow(self, value: bool) -> None:
        user = providers.read_settings(self.home)
        user["unattended_subscriptions"] = value
        providers.write_settings(self.home, user)

    def refused(self, call, part: str) -> None:
        with self.assertRaises(RunError) as caught:
            call()
        self.assertIn(part, caught.exception.messages[0])

    def test_a_prompt_schedule_sends_its_message_to_its_conversation_at_its_time(self):
        conv = self.chats.create(title="Daily news")
        i18n.set_request("tr")
        try:
            item = self.make(name="Morning", conversation=conv["id"])
        finally:
            i18n.set_request(None)
        self.assertEqual((item["kind"], item["conversation"], item["lang"]), ("prompt", conv["id"], "tr"))
        self.assertEqual(self.chats.get(conv["id"])["schedule"], item["id"])  # the clock mark of the conversation
        self.assertEqual(self.scheduler.tick(item["next_at"] - 60), [])
        self.assertEqual(self.chats.messages(conv["id"]), [])
        self.assertEqual(self.scheduler.tick(item["next_at"] + 1), [conv["id"]])
        self.wait_for(lambda: self.sent)
        asked, reply = self.chats.messages(conv["id"])
        self.assertEqual((asked["text"], asked["source"], asked["model"]), ("TASK:news Say hello.", "schedule", "fake/small"))
        self.assertEqual((reply["role"], reply["status"]), ("assistant", "ok"))
        self.assertEqual(self.tags(), ["news"])
        [saved] = schedules.load(self.home)
        self.assertEqual((saved["last_message"], saved["last_error"]), (asked["id"], None))
        self.assertGreater(saved["next_at"], item["next_at"])
        self.assertEqual(self.sent, ["“Morning” hazır."])  # in the schedule's language
        [shown] = schedules.listing(self.eng, self.chats)
        self.assertEqual((shown["kind"], shown["last_status"], shown["prompt"]), ("prompt", "ok", "TASK:news Say hello."))
        self.assertEqual(self.chats.get(conv["id"])["model"], "")  # the model the user chose there stays theirs
        self.chats.send(conv["id"], "TASK:mine hello", "fake/small")  # the user's own message: no notification
        self.wait_for(lambda: len(self.chats.messages(conv["id"])) == 4 and not self.chats.busy())
        self.assertEqual(len(self.sent), 1)

    def test_a_new_conversation_is_made_when_none_is_given(self):
        item = self.make(prompt="  Summarise   the news\nof today.  ")
        self.assertEqual((item["prompt"], item["name"]), ("Summarise   the news\nof today.", "Summarise the news of today."))
        conv = self.chats.get(item["conversation"])
        self.assertEqual((conv["title"], conv["schedule"]), ("Summarise the news of today.", item["id"]))
        self.refused(lambda: self.make(conversation="20260101-000000-abcdef"), "not found")
        self.assertEqual(len(self.chats.listing()), 1)

    def test_a_new_conversation_gets_the_rights_chosen_for_it(self):
        work = self.tmp / "project"
        work.mkdir()
        from mehteran.web import App
        with mock.patch("mehteran.history.Automation.kick"):
            app = App(self.eng)
        with mock.patch.object(agents, "access", return_value=("chat", "read", "edit")):
            item = self.make(access="read", folder=str(work))
            conv = self.chats.get(item["conversation"])
            self.assertEqual((conv["access"], conv["folder"], conv["privacy"]), ("read", str(work.resolve()), ""))
            # they are checked as the turn will be, before anything is made
            self.refused(lambda: self.make(access="edit", folder=str(work)), "cannot change files")
            self.refused(lambda: self.make(access="read"), "folder")
            self.refused(lambda: self.make(access="root"), "request")
            self.refused(lambda: self.make(privacy="local"), "does not run on this computer")
            self.refused(lambda: self.make(conversation=item["conversation"], access="chat"), "request")  # only a new one
            self.assertEqual((len(schedules.load(self.home)), len(self.chats.listing())), (1, 1))
            made = app.schedule_create(None, {"kind": "prompt", "prompt": "TASK:web Say hello.", "model": "fake", "rule": DAILY,
                                              "access": "read", "folder": str(work), "privacy": ""})
            self.assertEqual(app.chats.get(made["conversation"])["access"], "read")
        with self.assertRaises(HTTPError):
            app.schedule_create(None, {"kind": "prompt", "prompt": "TASK:web", "model": "fake", "rule": DAILY, "access": 5})

    def test_run_now_during_the_reply_keeps_its_notification(self):
        item = self.make(prompt="TASK:slow SLEEP=1 Say hello.", name="Morning")
        self.assertEqual(self.scheduler.tick(item["next_at"] + 1), [item["conversation"]])
        with self.assertRaises(chat.Busy):
            schedules.run_now(self.eng, item["id"], chats=self.chats)
        self.wait_for(lambda: not self.chats.busy(), 30)
        self.wait_for(lambda: self.sent)
        self.assertEqual(self.sent, ["“Morning” is ready."])

    def test_a_message_without_a_reply_has_no_status(self):
        item = self.make()
        self.chats.on_finish = None
        self.assertEqual(self.scheduler.tick(item["next_at"] + 1), [item["conversation"]])
        self.wait_for(lambda: not self.chats.busy(), 30)
        self.assertEqual(schedules.listing(self.eng, self.chats)[0]["last_status"], "ok")
        path = self.home / "conversations" / item["conversation"] / "messages.jsonl"
        path.write_text(path.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")  # the server ended in the turn
        again = chat.Chats(self.eng)
        self.assertEqual([m["role"] for m in again.messages(item["conversation"])], ["user"])
        self.assertIsNone(schedules.listing(self.eng, again)[0]["last_status"])

    def test_an_edit_during_the_start_is_kept(self):
        item = self.make(rule=once())
        later = once(5 * 86400)
        send = schedules._send

        def edited(chats, due):  # the user moves the one-off while its message is being sent
            schedules.update(self.eng, item["id"], {"rule": later}, self.chats)
            return send(chats, due)

        with mock.patch.object(schedules, "_send", edited):
            self.assertEqual(self.scheduler.tick(item["next_at"] + 1), [item["conversation"]])
        self.wait_for(lambda: not self.chats.busy(), 30)
        [saved] = schedules.load(self.home)
        self.assertEqual((saved["rule"], saved["enabled"], saved["last_message"]), (later, True, 1))
        self.assertEqual(saved["next_at"], schedules.next_time(later, 0))

    def test_what_cannot_be_scheduled(self):
        for prompt in ("", "   ", None, 5):
            self.refused(lambda p=prompt: self.make(prompt=p), "message")
        self.refused(lambda: self.make(prompt="x" * (schedules.PROMPT_LIMIT + 1)), "too long")
        for model in ("", None, "no such model!", "nobody"):
            with self.assertRaises(RunError, msg=model):
                self.make(model=model)
        self.refused(lambda: self.make(rule={"every_hours": 0}), "schedule")
        self.refused(lambda: self.make(rule=once(-60)), "future")
        work = self.tmp / "project"
        work.mkdir()
        edit = self.chats.create(access="edit", folder=str(work))
        self.refused(lambda: self.make(conversation=edit["id"]), "cannot change files")
        self.assertEqual((schedules.load(self.home), len(self.chats.listing())), ([], 1))  # nothing made on the way

    def test_a_subscription_tool_is_refused_unless_the_user_allowed_it(self):
        chats = self.subscriptions()
        self.refused(lambda: schedules.create_prompt(chats, "TASK:no", "claude", DAILY), "Claude")
        self.refused(lambda: schedules.create_prompt(chats, "TASK:no", "auto", DAILY), "scheduled or batch run")
        self.assertEqual((schedules.load(self.home), chats.listing()), ([], []))
        self.allow(True)
        item = schedules.create_prompt(chats, "TASK:yes", "codex", DAILY)
        schedules.create_prompt(chats, "TASK:yes", "auto", DAILY)
        # an edit repeats the checks: allowed no longer, the model cannot change to another subscription tool
        self.allow(False)
        self.refused(lambda: schedules.update(chats.engine, item["id"], {"model": "claude"}, chats), "Claude")
        self.assertEqual(schedules.load(self.home)[0]["model"], "codex")
        # and at its time the turn is refused: reported, nothing sent
        scheduler = schedules.Scheduler(chats.engine, notify_fn=lambda title, text: self.sent.append(text), chats=chats)
        self.assertEqual(scheduler.tick(item["next_at"] + 1), [])
        self.assertEqual(chats.messages(item["conversation"]), [])
        self.assertIn("could not start", self.sent[0])
        self.assertIn("subscription", schedules.load(self.home)[0]["last_error"])

    def test_the_time_is_skipped_while_the_conversation_is_busy(self):
        item = self.make()
        late = self.make(prompt="TASK:late Say hello.", rule=once(), conversation=item["conversation"])
        self.chats.turns[item["conversation"]] = object()  # a turn runs there
        try:
            self.assertEqual(self.scheduler.tick(late["next_at"] + 86400), [])
            daily, one_off = schedules.load(self.home)
            self.assertIn("still running", daily["last_error"])
            self.assertGreater(daily["next_at"], item["next_at"])
            self.assertEqual((one_off["enabled"], one_off["last_at"]), (True, None))  # a one-off is not lost
            with self.assertRaises(chat.Busy):
                schedules.run_now(self.eng, item["id"], chats=self.chats)
        finally:
            del self.chats.turns[item["conversation"]]
        self.assertEqual(self.chats.messages(item["conversation"]), [])
        self.assertEqual(self.scheduler.tick(late["next_at"] + 86400 + 20), [item["conversation"]])  # the one-off, now
        self.wait_for(lambda: self.sent)
        self.assertEqual(self.chats.messages(item["conversation"])[0]["text"], "TASK:late Say hello.")
        self.assertEqual(schedules.load(self.home)[1]["enabled"], False)

    def test_the_at_rule_fires_once_and_a_missed_one_fires_once(self):
        item = self.make(rule=once())
        self.assertEqual(self.scheduler.tick(item["next_at"] - 60), [])
        self.assertEqual(self.scheduler.tick(item["next_at"] + 30 * 86400), [item["conversation"]])  # a month late
        self.wait_for(lambda: self.sent)
        [saved] = schedules.load(self.home)
        self.assertEqual((saved["enabled"], saved["next_at"], saved["last_message"]), (False, item["next_at"], 1))
        self.assertEqual(self.scheduler.tick(item["next_at"] + 31 * 86400), [])
        self.assertEqual(len(self.chats.messages(item["conversation"])), 2)
        with mock.patch("mehteran.schedules.time.time", return_value=item["next_at"] + 60):
            self.refused(lambda: schedules.update(self.eng, item["id"], {"enabled": True}, self.chats), "future")

    def test_a_sent_one_off_leaves_no_clock_mark_and_a_new_time_puts_it_back(self):
        item = self.make(rule=once())
        conv = item["conversation"]
        self.assertEqual(self.chats.get(conv)["schedule"], item["id"])
        self.scheduler.tick(item["next_at"] + 1)
        self.wait_for(lambda: self.sent)
        self.assertEqual(self.chats.get(conv)["schedule"], "")  # nothing more will be sent there
        schedules.update(self.eng, item["id"], {"rule": once(3 * 86400), "enabled": True}, self.chats)  # "Edit"
        self.assertEqual(self.chats.get(conv)["schedule"], item["id"])
        schedules.update(self.eng, item["id"], {"enabled": False}, self.chats)  # a one-off paused: nothing will be sent
        self.assertEqual(self.chats.get(conv)["schedule"], "")
        daily = self.make(conversation=conv)
        schedules.update(self.eng, daily["id"], {"enabled": False}, self.chats)  # a repeating one paused keeps it
        self.assertEqual(self.chats.get(conv)["schedule"], daily["id"])
        self.chats.update(conv, {"schedule": item["id"]})  # a mark an older version left: set right at the start
        schedules.refresh_marks(self.home, self.chats)
        self.assertEqual(self.chats.get(conv)["schedule"], daily["id"])

    def test_an_edit_repeats_the_checks(self):
        item = self.make(name="Morning")
        update = lambda changes: schedules.update(self.eng, item["id"], changes, self.chats)  # noqa: E731
        self.refused(lambda: update({"prompt": "  "}), "message")
        self.refused(lambda: update({"prompt": "x" * (schedules.PROMPT_LIMIT + 1)}), "too long")
        self.refused(lambda: update({"model": "nobody"}), "nobody")
        self.refused(lambda: update({"rule": {"days": [], "time": "08:00"}}), "schedule")
        self.refused(lambda: update({"rule": once(-60)}), "future")
        self.refused(lambda: update({"name": ""}), "too long")
        self.refused(lambda: schedules.update(self.eng, item["id"], {"prompt": "x"}), "request")  # no chats given
        self.assertEqual(schedules.load(self.home), [item])
        changed = update({"prompt": " TASK:other Say more. ", "model": "fake/large", "name": "Evening", "rule": {"every_hours": 3}})
        self.assertEqual((changed["prompt"], changed["model"], changed["name"], changed["rule"]),
                         ("TASK:other Say more.", "fake/large", "Evening", {"every_hours": 3}))
        self.assertEqual(update({"name": "Night", "rule": {"every_hours": 3}})["next_at"], changed["next_at"])  # the same rule
        work = self.tmp / "project"
        work.mkdir()
        self.chats.update(item["conversation"], {"access": "edit", "folder": str(work)})
        self.refused(lambda: update({"prompt": "TASK:edit"}), "cannot change files")
        self.chats.delete(item["conversation"])
        with self.assertRaises(chat.NotFound):
            update({"model": "fake/small"})

    def test_a_failed_reply_and_a_deleted_conversation_are_reported(self):
        item = self.make(prompt=f"TASK:bad FAIL=9:{self.tmp / 'count'}", name="Morning")
        self.assertEqual(self.scheduler.tick(item["next_at"] + 1), [item["conversation"]])
        self.wait_for(lambda: self.sent)
        self.assertEqual(self.sent, ["“Morning” did not finish. Open Mehteran to see why."])
        self.assertEqual(self.chats.messages(item["conversation"])[-1]["status"], "failed")
        [saved] = schedules.load(self.home)
        self.assertTrue(saved["last_error"])
        self.assertEqual(schedules.listing(self.eng, self.chats)[0]["last_status"], "failed")
        self.wait_for(lambda: not self.chats.busy())
        self.chats.delete(item["conversation"])
        self.assertEqual(self.scheduler.tick(saved["next_at"] + 1), [])
        [saved] = schedules.load(self.home)
        self.assertEqual(saved["enabled"], False)  # no later time can work
        self.assertIn("could not start", self.sent[1])
        self.assertEqual(schedules.listing(self.eng, self.chats)[0]["last_status"], None)
        schedules.delete(self.home, item["id"], self.chats)

    def test_old_schedule_files_still_load_next_to_a_prompt_item(self):
        (self.home / "templates").mkdir(parents=True, exist_ok=True)
        (self.home / "templates" / "daily.yaml").write_text(FLOW, encoding="utf-8")
        old = {"id": "0123456789ab", "name": "Old", "template": "user:daily", "values": {"topic": "rain"}, "every_step": "",
               "privacy": "", "output_dir": None, "lang": "en", "rule": DAILY, "enabled": True, "created": 1.0,
               "next_at": at("2026-01-05 08:00"), "last_at": None, "last_run": None, "last_error": None}  # no kind
        schedules._save(self.home, [old])
        item = self.make(name="Morning")
        self.assertEqual(schedules.load(self.home), [old, item])
        self.assertEqual([s["kind"] for s in schedules.listing(self.eng)], ["workflow", "prompt"])  # also without chats
        self.assertNotIn("workflow_yaml", schedules.listing(self.eng)[0])
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(cli.cmd_schedules(None, self.home), 0)
        self.assertIn("user:daily", printed.getvalue())
        self.assertIn("fake/small", printed.getvalue())
        self.assertIn("Morning", printed.getvalue())
        plain = schedules.Scheduler(self.eng, notify_fn=lambda title, text: self.sent.append(text))  # no chats
        [run_id] = plain.tick(item["next_at"] + 1)  # the workflow starts; the scheduled message stays due
        self.assertEqual(self.eng.wait(run_id, 30), "succeeded")
        self.assertEqual(schedules.load(self.home)[1], item)
        self.assertEqual(self.scheduler.tick(item["next_at"] + 2), [item["conversation"]])
        self.wait_for(lambda: any("Morning" in text for text in self.sent))

    def test_the_web_routes_take_a_prompt_schedule(self):
        from mehteran.web import App
        with mock.patch("mehteran.history.Automation.kick"):
            app = App(self.eng)
        item = app.schedule_create(None, {"kind": "prompt", "prompt": "TASK:web Say hello.", "model": "fake",
                                          "rule": {"every_hours": 2}})
        self.assertTrue(item["next_at"] and item["conversation"])
        conv = item["conversation"]
        self.assertEqual(app.chats.get(conv)["schedule"], item["id"])
        second = app.schedule_create(None, {"kind": "prompt", "prompt": "TASK:two Say hello.", "model": "fake",
                                            "rule": once(), "name": "Second", "conversation": conv})
        self.assertEqual(second["conversation"], conv)
        for body, code in (({"conversation": "20260101-000000-abcdef"}, 404), ({"files": ["x"]}, 400), ({"prompt": ""}, None),
                           ({"conversation": 5}, 400)):
            with self.assertRaises((HTTPError, RunError)) as caught:
                app.schedule_create(None, {"kind": "prompt", "prompt": "TASK:x", "model": "fake", "rule": DAILY, **body})
            self.assertEqual(getattr(caught.exception, "code", None), code, body)
        self.assertEqual(app.schedule_run([None, item["id"]], {}), {"id": 1})
        with self.assertRaises(HTTPError) as caught:  # its turn runs, or ended: only a running one refuses
            app.chats.turns.setdefault(conv, object())
            app.schedule_run([None, item["id"]], {})
        self.assertEqual(caught.exception.code, 409)
        if not isinstance(app.chats.turns.get(conv), chat.Turn):
            del app.chats.turns[conv]
        self.wait_for(lambda: not app.chats.busy())
        first, other = app.schedule_list(None, {})
        self.assertEqual((first["last_status"], first["last_message"], other["last_status"]), ("ok", 1, "ok"))
        changed = app.schedule_update([None, item["id"]], {"prompt": "TASK:new Say hello.", "model": "fake/large", "enabled": False})
        self.assertEqual((changed["prompt"], changed["model"], changed["enabled"]), ("TASK:new Say hello.", "fake/large", False))
        app.schedule_delete([None, second["id"]], {})
        self.assertEqual(app.chats.get(conv)["schedule"], item["id"])  # one schedule is left for it
        app.schedule_delete([None, item["id"]], {})
        self.assertEqual((app.chats.get(conv)["schedule"], app.schedule_list(None, {})), ("", []))
        # deleting the conversation deletes the schedules that send to it (they have nowhere to go), not the others
        from mehteran import chat_routes
        other = app.schedule_create(None, {"kind": "prompt", "prompt": "TASK:other Say hello.", "model": "fake", "rule": DAILY})
        app.schedule_create(None, {"kind": "prompt", "prompt": "TASK:x Say hello.", "model": "fake", "rule": DAILY, "conversation": conv})
        self.assertEqual(chat_routes.chat_delete(app, [None, conv], {}), {"ok": True})
        self.assertEqual([item["id"] for item in app.schedule_list(None, {})], [other["id"]])


class BackgroundTests(HomeCase):
    def test_the_service_file_starts_the_interface_without_keys(self):
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "secret-value", "PATH": "/opt/tools/bin:/usr/bin"}):
            for platform in ("darwin", "linux", "win32"):
                with mock.patch.object(sys, "platform", platform):
                    text = background.service_text(self.home)
                    shown = text.decode("utf-16" if platform == "win32" else "utf-8")
                    self.assertNotIn("secret-value", shown, platform)
                    self.assertIn("/opt/tools/bin", shown, platform)
                    self.assertIn("--no-browser", shown, platform)
                    self.assertIn(background.ENV_FLAG, shown, platform)
        with mock.patch.object(sys, "platform", "darwin"), \
                mock.patch.dict(os.environ, {"PATH": "/usr/bin"}):
            plist = plistlib.loads(background.service_text(self.home))
        self.assertEqual(plist["ProgramArguments"][1:], ["-m", "mehteran", "ui", "--no-browser"])
        self.assertTrue(plist["RunAtLoad"])
        self.assertEqual(plist["EnvironmentVariables"][background.ENV_FLAG], "1")

    def test_the_status_reads_the_process_id(self):
        self.home.mkdir(parents=True)
        self.assertFalse(background.status(self.home)["running"])
        background.pid_file(self.home).write_text(str(os.getpid()))
        self.assertTrue(background.status(self.home)["running"])
        background.pid_file(self.home).write_text("999999999")
        self.assertFalse(background.status(self.home)["running"])
        json.dumps(background.status(self.home))


if __name__ == "__main__":
    unittest.main()
