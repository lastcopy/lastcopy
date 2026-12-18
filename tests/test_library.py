import contextlib
import io
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock
from lastcopy import library
from lastcopy.library import catalogue, held, main, seats


class Library(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)
        self.lib = self.dir / "library"
        self.books = {}
        few = mock.patch.object(library, "HEIGHT", 2)  # a key for four editions is made quickly
        few.start()
        self.addCleanup(few.stop)
        for title, text in (("The Hut.txt", b"wood, matches, salt\n" * 30), ("Goats, a Manual.pdf", bytes(range(256)) * 9),
                            ("The Hut, again.txt", b"wood, matches, salt\n" * 30)):
            (self.dir / title).write_bytes(text)
            self.books[title] = text
        self.say("new", self.lib, 60)

    def say(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([str(a) for a in args])
        return code, out.getvalue()

    def keepers(self):
        return sorted((self.lib / "keepers").iterdir())

    def test_the_same_book_is_kept_once(self):
        _, said = self.say("add", self.lib, *(self.dir / t for t in self.books))
        self.assertIn("already here as The Hut.txt", said)
        self.assertEqual([t for t, _, _ in catalogue(self.lib)], ["The Hut.txt", "Goats, a Manual.pdf"])
        self.assertEqual(sum(1 for _ in self.lib.rglob("*.fragment")), 200)

    def test_any_file_comes_back_after_most_keepers_have_gone(self):
        self.say("add", self.lib, self.dir / "Goats, a Manual.pdf")
        name = catalogue(self.lib)[0][1]
        for k in self.keepers():  # keepers go, one by one, for as long as thirty fragments are left
            if len(held(self.lib, name)) - sum(1 for _ in k.iterdir()) >= 30:
                shutil.rmtree(k)
        self.assertLess(len(self.keepers()), 25)
        code, said = self.say("get", self.lib, "goats", self.dir / "out.pdf")
        self.assertEqual(code, 0, said)
        self.assertEqual((self.dir / "out.pdf").read_bytes(), self.books["Goats, a Manual.pdf"])
        self.assertEqual(self.say("count", self.lib)[0], 0)

    def test_a_lost_book_is_called_lost_and_nothing_is_written(self):
        self.say("add", self.lib, self.dir / "The Hut.txt", self.dir / "Goats, a Manual.pdf")
        for k in self.keepers()[5:]:
            shutil.rmtree(k)
        code, said = self.say("count", self.lib)
        self.assertEqual(code, 1)
        self.assertIn("2 of 2 books cannot be rebuilt", said)
        self.assertIn("It is lost", self.say("get", self.lib, "hut", self.dir / "out.txt")[0])
        self.assertFalse((self.dir / "out.txt").exists())

    def test_the_draw_says_where_to_look(self):
        self.say("add", self.lib, self.dir / "The Hut.txt")
        name = catalogue(self.lib)[0][1]
        on_disk = sorted(self.lib.rglob("*.fragment"))
        self.assertEqual(sorted(where for _, where in seats(self.lib, name)), on_disk)
        self.assertEqual(len({p.parent for p in on_disk}), 60)  # every keeper holds one or two

    def test_a_forged_fragment_does_not_hide_the_book(self):
        self.say("add", self.lib, self.dir / "The Hut.txt")
        name = catalogue(self.lib)[0][1]
        victim = seats(self.lib, name)[0][1]
        victim.write_bytes(victim.read_bytes()[:-1] + b"\0")
        self.assertIn(" 99 of 100  safe", self.say("count", self.lib)[1])
        self.assertEqual(self.say("get", self.lib, "hut", self.dir / "out.txt")[0], 0)

    def test_find_and_get_want_exactly_one_book(self):
        self.say("add", self.lib, self.dir / "The Hut.txt", self.dir / "Goats, a Manual.pdf")
        self.assertIn("1 of 2 books", self.say("find", self.lib, "GOATS", "manual")[1])
        self.assertIn("2 of 2 books", self.say("find", self.lib)[1])
        self.assertIn("exactly one", self.say("get", self.lib, "t", self.dir / "out")[0])
        self.assertIn("already exists", self.say("get", self.lib, "hut", self.dir / "The Hut.txt")[0])
        self.assertIn("already exists", self.say("new", self.lib)[0])

    def test_it_writes_nowhere_but_the_library(self):
        before = sorted(p.name for p in self.dir.iterdir())
        self.say("add", self.lib, self.dir / "The Hut.txt")
        self.say("count", self.lib)
        self.say("find", self.lib, "hut")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), before)

    def test_a_changed_catalogue_is_not_read(self):
        self.say("add", self.lib, self.dir / "The Hut.txt")
        self.assertEqual(self.say("check", self.lib)[0], 0)
        for name in ("CATALOGUE.txt", "ROLL.txt"):
            f = self.lib / name
            true = f.read_text()
            f.write_text(true.replace("The Hut", "The Hat").replace("keeper-0001", "keeper-9999"))
            for command in (["find"], ["count"], ["check"], ["get", "h", self.dir / "out"], ["add", self.dir / "Goats, a Manual.pdf"]):
                self.assertIn("Somebody has changed it", self.say(command[0], self.lib, *command[1:])[0], (name, command))
            f.write_text(true)
        self.assertFalse((self.dir / "out").exists())
        self.assertEqual(len(catalogue(self.lib)), 1)

    def test_a_forger_with_another_key_is_caught_by_the_key_you_wrote_down(self):
        self.say("add", self.lib, self.dir / "The Hut.txt")
        mine = (self.lib / "KEY.txt").read_text().strip()
        self.assertEqual(self.say("check", self.lib, mine)[0], 0)
        self.say("new", self.dir / "forgery", 60)
        self.say("add", self.dir / "forgery", self.dir / "Goats, a Manual.pdf")
        self.assertEqual(self.say("check", self.dir / "forgery")[0], 0)  # it agrees with itself
        self.assertIn("another key", self.say("check", self.dir / "forgery", mine)[0])
        (self.dir / "forgery" / "KEY.txt").write_text(mine + "\n")  # and it cannot borrow ours
        self.assertIn("was not signed by the key", self.say("find", self.dir / "forgery")[0])

    def test_without_the_secret_it_can_be_read_and_not_added_to(self):
        self.say("add", self.lib, self.dir / "The Hut.txt")
        shutil.rmtree(self.lib / "librarian")
        self.assertEqual(self.say("get", self.lib, "hut", self.dir / "out.txt")[0], 0)
        self.assertIn("nobody here can sign", self.say("add", self.lib, self.dir / "Goats, a Manual.pdf")[0])
        self.assertEqual(len(catalogue(self.lib)), 1)

    def test_every_edition_has_its_own_number_and_the_key_runs_out(self):
        numbers = [self.say("check", self.lib)[1].split()[1].rstrip(",")]
        for n in range(4):
            (self.dir / f"{n}.txt").write_bytes(b"book %d" % n)
            said = self.say("add", self.lib, self.dir / f"{n}.txt")
            if n < 3:
                numbers.append(self.say("check", self.lib)[1].split()[1].rstrip(","))
        self.assertEqual(numbers, ["1", "2", "3", "4"])
        self.assertIn("all 4 of its editions", said[0])
        self.assertEqual(len(catalogue(self.lib)), 3)
        self.say("add", self.lib, self.dir / "0.txt")  # nothing new, so nothing is signed
        self.assertEqual(self.say("check", self.lib)[1].split()[1], "4,")

    def test_an_old_edition_still_checks_which_is_why_you_remember_the_number(self):
        self.say("add", self.lib, self.dir / "The Hut.txt")
        old = {n: (self.lib / n).read_bytes() for n in ("CATALOGUE.txt", "EDITION.txt")}
        self.say("add", self.lib, self.dir / "Goats, a Manual.pdf")
        self.assertIn("edition 3", self.say("check", self.lib)[1])
        for n, was in old.items():
            (self.lib / n).write_bytes(was)
        code, said = self.say("check", self.lib)
        self.assertEqual(code, 0)
        self.assertIn("edition 2", said)
