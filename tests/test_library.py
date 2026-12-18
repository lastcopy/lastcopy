import contextlib
import io
import pathlib
import shutil
import tempfile
import unittest
from lastcopy.library import catalogue, held, main, seats


class Library(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)
        self.lib = self.dir / "library"
        self.books = {}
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
