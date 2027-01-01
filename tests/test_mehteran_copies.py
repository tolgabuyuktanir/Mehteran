"""A task's copy of the folder (mehteran/copies.py): what is copied, how changes come back, and what is not put in."""

import json
import os
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mehteran_support import HomeCase  # noqa: E402

from mehteran import checkpoints, copies  # noqa: E402

TEXT = b"one\ntwo\nthree\nfour\nfive\nsix\nseven\n"


class CopyTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.home.mkdir(parents=True, exist_ok=True)
        self.folder = self.tmp / "work"
        (self.folder / "src").mkdir(parents=True)
        (self.folder / "src" / "a.txt").write_bytes(TEXT)
        (self.folder / "b.txt").write_bytes(b"b\n")

    def copy(self):
        copy = copies.Copy(self.home, str(self.folder))
        self.addCleanup(copy.drop)
        return copy

    def link(self, target, at, **more):
        try:
            os.symlink(target, at, **more)
        except OSError:
            self.skipTest("this account may not make links")

    def test_the_copy_has_the_files_and_not_the_hidden_parts(self):
        for name in (".git", "node_modules", "__pycache__"):
            (self.folder / name).mkdir()
            (self.folder / name / "x").write_text("x")
        copy = self.copy()
        self.assertEqual(copy.work.name, "work")
        self.assertEqual((copy.work / "src" / "a.txt").read_bytes(), TEXT)
        self.assertFalse((copy.work / ".git").exists() or (copy.work / "__pycache__").exists())
        if os.name == "posix":
            self.assertEqual((copy.work / "node_modules" / "x").read_text(), "x")  # a link, to be read
            self.assertEqual(copy.root.stat().st_mode & 0o777, 0o700)
        self.assertEqual(copy.put_in(), [])
        copy.drop()
        self.assertFalse(copy.root.exists())
        self.assertEqual((self.folder / "node_modules" / "x").read_text(), "x")

    def test_new_changed_and_deleted_files_come_into_the_folder(self):
        copy = self.copy()
        (copy.work / "src" / "a.txt").write_bytes(b"new\n")
        (copy.work / "new").mkdir()
        (copy.work / "new" / "c.txt").write_bytes(b"c\n")
        (copy.work / "b.txt").unlink()
        self.assertEqual(copy.put_in(), [])
        self.assertEqual((self.folder / "src" / "a.txt").read_bytes(), b"new\n")
        self.assertEqual((self.folder / "new" / "c.txt").read_bytes(), b"c\n")
        self.assertFalse((self.folder / "b.txt").exists())
        self.assertEqual([p.name for p in self.folder.rglob("*.tmp")], [])

    def test_changes_in_different_places_are_joined(self):
        first, second = self.copy(), self.copy()
        (first.work / "src" / "a.txt").write_bytes(TEXT.replace(b"two\n", b"TWO\nand more\n"))
        (second.work / "src" / "a.txt").write_bytes(TEXT.replace(b"six\n", b"") + b"eight")
        self.assertEqual((first.put_in(), second.put_in()), ([], []))
        self.assertEqual((self.folder / "src" / "a.txt").read_bytes(), b"one\nTWO\nand more\nthree\nfour\nfive\nseven\neight")

    def test_the_same_lines_are_not_put_in_and_the_rest_is(self):
        copy = self.copy()
        (self.folder / "src" / "a.txt").write_bytes(TEXT.replace(b"two", b"mine"))
        (copy.work / "src" / "a.txt").write_bytes(TEXT.replace(b"two", b"other"))
        (copy.work / "b.txt").write_bytes(b"B\n")
        left = copy.put_in()
        self.assertEqual([item["path"] for item in left], ["src/a.txt"])
        self.assertIn("-two\n+other", left[0]["diff"])
        self.assertIn(b"mine", (self.folder / "src" / "a.txt").read_bytes())
        self.assertEqual((self.folder / "b.txt").read_bytes(), b"B\n")

    def test_what_else_is_left_to_the_lead(self):
        (self.folder / "p.bin").write_bytes(b"\0\1")
        copy = self.copy()
        for name, mine, other in (("p.bin", b"\0\2", b"\0\3"), ("b.txt", None, b"x\n"), ("n.txt", b"a\n", b"b\n")):
            (copy.work / name).write_bytes(other)
            (self.folder / name).unlink(missing_ok=True)
            if mine is not None:
                (self.folder / name).write_bytes(mine)
        left = {item["path"]: item["diff"] for item in copy.put_in()}
        self.assertEqual(sorted(left), ["b.txt", "n.txt", "p.bin"])
        self.assertEqual(left["p.bin"], "")
        self.assertFalse((self.folder / "b.txt").exists())
        self.assertEqual((self.folder / "n.txt").read_bytes(), b"a\n")

    def test_the_same_change_twice_is_no_conflict_and_crlf_stays(self):
        (self.folder / "w.txt").write_bytes(b"a\r\nb\r\nc\r\nd\r\n")
        first, second = self.copy(), self.copy()
        (first.work / "w.txt").write_bytes(b"A\r\nb\r\nc\r\nd\r\n")
        (second.work / "w.txt").write_bytes(b"A\r\nb\r\nc\r\nD\r\n")
        self.assertEqual((first.put_in(), second.put_in()), ([], []))
        self.assertEqual((self.folder / "w.txt").read_bytes(), b"A\r\nb\r\nc\r\nD\r\n")

    def test_no_link_leads_a_change_out_of_the_folder(self):
        out = self.tmp / "out"
        out.mkdir()
        (out / "a.txt").write_text("safe")
        copy = self.copy()
        self.link(out / "a.txt", copy.work / "link.txt")  # a link that the task made
        (copy.work / "src" / "a.txt").write_bytes(b"x\n")
        (copy.work / "b.txt").write_bytes(b"x\n")
        (self.folder / "src" / "a.txt").unlink()
        (self.folder / "src").rmdir()
        self.link(out, self.folder / "src", target_is_directory=True)  # and one that came into the folder meanwhile
        (self.folder / "b.txt").unlink()
        self.link(out / "a.txt", self.folder / "b.txt")
        self.assertEqual([item["path"] for item in copy.put_in()], ["b.txt", "src/a.txt"])
        self.assertEqual((out / "a.txt").read_text(), "safe")
        self.assertFalse((self.folder / "link.txt").exists())

    def test_a_file_outside_does_not_come_in_through_a_link_of_the_task(self):
        out = self.tmp / "out"
        out.mkdir()
        (out / "a.txt").write_text("secret")
        copy = self.copy()
        (copy.work / "b.txt").unlink()
        self.link(out / "a.txt", copy.work / "b.txt")  # in the place of a file
        (copy.work / "src" / "a.txt").unlink()
        (copy.work / "src").rmdir()
        self.link(out, copy.work / "src", target_is_directory=True)  # and of a folder
        self.assertEqual(copy.put_in(), [{"path": "b.txt", "diff": ""}, {"path": "src/a.txt", "diff": ""}])
        self.assertEqual([(self.folder / "b.txt").read_bytes(), (self.folder / "src" / "a.txt").read_bytes()], [b"b\n", TEXT])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs named pipes")
    def test_a_pipe_in_the_place_of_a_file_does_not_hold_the_reply(self):
        copy = self.copy()
        (copy.work / "b.txt").unlink()
        os.mkfifo(copy.work / "b.txt")
        self.assertEqual(copy.put_in(), [{"path": "b.txt", "diff": ""}])

    def test_nothing_comes_into_git_or_the_packages_however_the_name_is_written(self):
        for name in (".git", "node_modules"):
            (self.folder / name).mkdir()
        copy = self.copy()
        for name in (".GIT", ".Git.", "Node_Modules.", ".git "):
            if (copy.work / name).exists():  # Windows drops the dot: this is the link to the installed packages, or one made before
                continue
            try:
                (copy.work / name / "hooks").mkdir(parents=True)
                (copy.work / name / "hooks" / "pre-commit").write_text("x")
            except OSError:
                continue
        with mock.patch.object(copies, "_hidden", lambda name: False):  # also when the first look misses it
            found = copy._changed()
        self.assertTrue(found)
        self.assertEqual(copy.put_in(), [])
        for rel in found:
            with self.assertRaises(copies.Refused):
                copy._one(rel)
        self.assertEqual({name: [p.name for p in (self.folder / name).iterdir()] for name in (".git", "node_modules")}, {".git": [], "node_modules": []})
        self.assertEqual({p.name for p in self.folder.iterdir()}, {".git", "node_modules", "src", "b.txt"})

    def test_nothing_comes_into_a_cache_folder(self):
        (self.folder / "target").mkdir()
        (self.folder / "target" / "CACHEDIR.TAG").write_bytes(checkpoints.CACHE_TAG)
        copy = self.copy()
        (copy.work / "target" / "deep").mkdir(parents=True)  # the task does not see that the folder has one
        (copy.work / "target" / "x.txt").write_text("x")
        (copy.work / "target" / "deep" / "y.txt").write_text("y")
        self.assertEqual([item["path"] for item in copy.put_in()], ["target/deep/y.txt", "target/x.txt"])
        self.assertEqual([p.name for p in (self.folder / "target").iterdir()], ["CACHEDIR.TAG"])

    def test_a_name_that_means_another_file_is_refused(self):
        if not (self.folder / "B.TXT").exists():
            self.skipTest("this disk tells B.TXT and b.txt apart")
        copy = self.copy()
        (copy.work / "b.txt").rename(copy.work / "B.TXT")
        (copy.work / "B.TXT").write_bytes(b"new\n")
        self.assertEqual([item["path"] for item in copy.put_in()], ["B.TXT"])
        self.assertEqual([p.name for p in self.folder.iterdir() if p.is_file()], ["b.txt"])

    @unittest.skipUnless(copies.STEPS, "Windows has no dir_fd")
    def test_a_folder_that_becomes_a_link_during_the_write_leads_nowhere(self):
        out = self.tmp / "out"
        out.mkdir()
        (out / "a.txt").write_bytes(TEXT)
        copy = self.copy()
        (copy.work / "src" / "a.txt").write_bytes(b"new\n")
        put = copies._put

        def swap(*args):
            (self.folder / "src").rename(self.folder / "moved")
            os.symlink(out, self.folder / "src")
            return put(*args)
        with mock.patch.object(copies, "_put", swap):
            copy.put_in()
        self.assertEqual((out / "a.txt").read_bytes(), TEXT)
        self.assertEqual([p.name for p in out.iterdir()], ["a.txt"])

    @unittest.skipUnless(os.name == "nt", "other systems hold the folder with dir_fd")
    def test_windows_keeps_the_folders_of_a_file_in_their_place(self):
        self.folder = self.folder.resolve()
        with copies._parent(self.folder, "src/a.txt", target=True) as (_, name):
            for held in (self.folder / "src", self.folder):
                with self.assertRaises(PermissionError):
                    held.rename(held.with_name("moved"))
            self.assertTrue(copies._put(None, name, b"new\n", 0o644, TEXT))
            (self.folder / "src" / "a.txt").unlink()
            with self.assertRaises(OSError):  # an open file is kept in it, so it does not get empty, and an empty one could become a link
                (self.folder / "src").rmdir()
        self.assertEqual(list((self.folder / "src").iterdir()), [])
        (self.folder / "src").rename(self.folder / "moved")

    @unittest.skipUnless(os.name == "nt", "other systems open a file from its folder")
    def test_windows_says_where_an_open_file_really_is(self):
        import _winapi
        out = (self.tmp / "out").resolve()
        (out / "deep").mkdir(parents=True)
        (out / "a.txt").write_bytes(b"secret")
        there = self.folder.resolve() / "there"
        _winapi.CreateJunction(str(out), str(there))
        self.assertEqual(copies._content(None, str(out / "a.txt"))[0], b"secret")
        with self.assertRaises(copies.Refused):
            copies._content(None, str(there / "a.txt"))
        with self.assertRaises(copies.Refused):
            copies._hold(str(there / "deep"))
        copies._release(copies._hold(str(out / "deep")))

    @unittest.skipUnless(os.name == "nt", "junctions are a thing of Windows")
    def test_a_junction_is_a_link(self):
        import _winapi
        out = self.tmp / "out"
        out.mkdir()
        (out / "a.txt").write_bytes(b"secret")
        _winapi.CreateJunction(str(out), str(self.folder / "there"))
        copy = self.copy()
        self.assertFalse((copy.work / "there").exists())
        (copy.work / "src" / "a.txt").unlink()
        (copy.work / "src").rmdir()
        _winapi.CreateJunction(str(out), str(copy.work / "src"))
        self.assertEqual(copy.put_in(), [{"path": "src/a.txt", "diff": ""}])
        self.assertEqual((self.folder / "src" / "a.txt").read_bytes(), TEXT)

    def test_a_copy_takes_the_place_of_an_earlier_one_only_when_it_is_complete(self):
        first = self.copy()
        name, work = first.root.name, first.work
        first.drop()
        made, rename = [], os.rename

        def look(source, target):
            made.append((Path(target).exists(), (Path(source) / "work" / "work" / "b.txt").read_bytes()))
            rename(source, target)
        with mock.patch.object(copies.os, "rename", look):
            second = copies.Copy(self.home, str(self.folder), name)
        self.addCleanup(second.drop)
        self.assertEqual((made, second.work), ([(False, b"b\n")], work))
        (second.work / "b.txt").write_bytes(b"new\n")
        third = copies.Copy(self.home, str(self.folder), name)  # its place is taken
        self.addCleanup(third.drop)
        self.assertNotEqual(third.root, second.root)
        self.assertEqual((third.work / "b.txt").read_bytes(), b"b\n")
        self.assertEqual(second.put_in(), [])
        self.assertEqual((self.folder / "b.txt").read_bytes(), b"new\n")

    def test_a_large_folder_has_no_copies(self):
        self.assertTrue(copies.fits(self.home, str(self.folder)))
        with mock.patch.object(copies, "MAX_FILES", 2):
            self.assertFalse(copies.fits(self.home, str(self.folder)))
        with mock.patch.object(copies, "MAX_BYTES", 5):
            self.assertFalse(copies.fits(self.home, str(self.folder)))
        self.assertFalse(copies.fits(self.home, str(self.tmp / "gone")))

    @unittest.skipUnless(copies.STEPS, "Windows has no such rights")
    def test_new_rights_of_a_file_come_in(self):
        for path in (self.folder / "b.txt", self.folder / "src" / "a.txt"):
            path.chmod(0o644)
        (self.folder / "c.txt").write_bytes(b"c\n")
        copy = self.copy()
        (copy.work / "b.txt").chmod(0o755)
        (copy.work / "src" / "a.txt").write_bytes(b"new\n")
        (self.folder / "src" / "a.txt").chmod(0o600)  # of somebody else meanwhile: the task did not touch it
        checkpoints.land(self.home, str(self.folder), "c", 1, copy.put_in, copy.planned)
        self.assertEqual([(self.folder / n).stat().st_mode & 0o777 for n in ("b.txt", "src/a.txt")], [0o755, 0o600])
        self.assertEqual((self.folder / "b.txt").read_bytes(), b"b\n")
        self.assertEqual([f["path"] for f in checkpoints.changes(self.home, str(self.folder), "c", 1)["files"]], ["b.txt", "src/a.txt"])

    @unittest.skipUnless(copies.STEPS, "Windows does not tell when a file changed")
    def test_a_change_that_keeps_size_and_time_is_seen(self):
        copy = self.copy()
        path = copy.work / "b.txt"
        times = path.stat()
        time.sleep(0.02)
        path.write_bytes(b"B\n")
        os.utime(path, ns=(times.st_atime_ns, times.st_mtime_ns))
        self.assertEqual(copy.put_in(), [])
        self.assertEqual((self.folder / "b.txt").read_bytes(), b"B\n")

    def killed(self, at: int, after: str = "") -> None:
        """A process that brings five files in and ends, without any cleaning up, before its write number `at`. Then the app starts."""
        code = f"""
import os, sys
from pathlib import Path
from mehteran import checkpoints, copies
home, folder = Path(sys.argv[1]), sys.argv[2]
copy = copies.Copy(home, folder)
checkpoints.begin(home, folder, "first", 1)
for n in range(4):
    (copy.work / f"n{{n}}.txt").write_text("new")
(copy.work / "src" / "a.txt").write_bytes({TEXT.replace(b"six", b"SIX")!r})
(copy.work / "b.txt").unlink()
put, count = copies._put, [0]
def stops(*args):
    if count[0] == {at}:
        Path(folder, ".0123456789ab.tmp").write_text("half")
        os._exit(9)
    count[0] += 1
    return put(*args)
copies._put = stops
checkpoints.land(home, folder, "second", 1, copy.put_in, copy.planned)
"""
        done = subprocess.run([sys.executable, "-c", code, str(self.home), str(self.folder)], cwd=Path(copies.__file__).parents[1])
        self.assertEqual(done.returncode, 9)
        exec(after, {"folder": self.folder})
        copies.finish(self.home)
        copies.sweep(self.home)

    def test_a_process_that_is_killed_while_changes_come_in_leaves_no_half_change(self):
        before = {p.name: p.read_bytes() for p in self.folder.rglob("*") if p.is_file()}
        for at in range(5):
            with self.subTest(at=at):
                self.killed(at)
                self.assertEqual({p.name for p in self.folder.rglob("*") if p.is_file()}, {"a.txt", *(f"n{n}.txt" for n in range(4))})
                self.assertIn(b"SIX", (self.folder / "src" / "a.txt").read_bytes())
                self.assertEqual(checkpoints.changes(self.home, str(self.folder), "second", 1)["total"], 6)
                self.assertIsNone(checkpoints.changes(self.home, str(self.folder), "first", 1))
                plan = checkpoints.plan(self.home, str(self.folder), "second", 1)
                checkpoints.undo(self.home, str(self.folder), "second", 1, plan["mark"])
                self.assertEqual({p.name: p.read_bytes() for p in self.folder.rglob("*") if p.is_file()}, before)
                self.assertEqual(list((self.home / "checkpoints").glob("*/landing.json")), [])
                shutil.rmtree(self.home / "checkpoints")

    def test_a_plan_of_work_that_was_done_is_not_done_again(self):
        """The process ended after the last step and before the plan was removed: what the user did since then stays."""
        copy, plans = self.copy(), []
        (copy.work / "b.txt").write_bytes(b"new\n")

        def put_in(note):
            left = copy.put_in(note)
            plans.extend((p, p.read_bytes()) for p in (self.home / "checkpoints").glob("*/landing.json"))
            return left
        checkpoints.land(self.home, str(self.folder), "c", 1, put_in, copy.planned)
        (path, plan), = plans
        self.assertFalse(path.exists())
        path.write_bytes(plan)
        (self.folder / "b.txt").write_bytes(b"b\n")  # back to what it was
        copies.finish(self.home)
        self.assertEqual((self.folder / "b.txt").read_bytes(), b"b\n")
        self.assertFalse(path.exists())

    def test_what_the_user_changed_after_the_stop_is_kept(self):
        other = TEXT.replace(b"two", b"TWO")
        self.killed(1, f"(folder / 'src' / 'a.txt').write_bytes({other!r}); (folder / 'n3.txt').write_text('of the user')")
        self.assertEqual((self.folder / "src" / "a.txt").read_bytes(), other.replace(b"six", b"SIX"))  # both
        self.assertEqual((self.folder / "n3.txt").read_text(), "of the user")
        self.assertEqual((self.folder / "n2.txt").read_text(), "new")
        names = [f["path"] for f in checkpoints.changes(self.home, str(self.folder), "second", 1)["files"]]
        self.assertEqual(names, ["b.txt", "n0.txt", "n1.txt", "n2.txt", "src/a.txt"])

    @unittest.skipUnless(copies.STEPS, "the temporary folder of a Windows computer may have a short name (RUNNER~1), which tests the same there")
    def test_a_folder_with_another_name_is_finished_too(self):
        real = self.folder.rename(self.tmp / "real")
        self.folder.symlink_to(real, target_is_directory=True)
        self.killed(1)
        self.assertEqual({p.name for p in real.rglob("*") if p.is_file()}, {"a.txt", *(f"n{n}.txt" for n in range(4))})
        self.assertIn(b"SIX", (real / "src" / "a.txt").read_bytes())

    def test_a_plan_that_cannot_be_read_stops_nothing(self):
        for text in ("{", "{}", '{"folder": 1, "entry": "x", "files": []}', f'{{"folder": {json.dumps(str(self.folder))}, "entry": "x", "files": {{"b.txt": [null, null]}}}}'):
            store = checkpoints._store(self.home, str(self.folder))
            store.mkdir(parents=True, exist_ok=True)
            (store / "landing.json").write_text(text)
            copies.finish(self.home)
            copies.sweep(self.home)
            self.assertFalse((store / "landing.json").exists())
        self.assertEqual((self.folder / "b.txt").read_bytes(), b"b\n")

    @unittest.skipUnless(copies.STEPS, "Windows has no such rights")
    def test_a_place_that_others_can_use_is_not_taken(self):
        place = copies.outside(self.home)
        self.addCleanup(shutil.rmtree, place, True)
        self.assertEqual(place.stat().st_mode & 0o777, 0o700)
        self.assertFalse(place.is_relative_to(self.home.resolve()))
        place.chmod(0o755)
        self.assertIsNone(copies.outside(self.home))
        place.rmdir()
        place.symlink_to(self.folder)
        self.assertIsNone(copies.outside(self.home))
        copies.finish(self.home)
        copies.sweep(self.home)
        self.assertTrue((self.folder / "b.txt").is_file())
        place.unlink()

    def test_a_crash_leaves_no_copy(self):
        from mehteran.chat import Chats
        self.copy()
        Chats(self.engine())
        self.assertFalse((self.home / "copies").exists())


if __name__ == "__main__":
    unittest.main()
