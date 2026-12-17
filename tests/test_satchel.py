import contextlib
import io
import pathlib
import tempfile
import unittest
from lastcopy import satchel


class Satchel(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)
        self.books = []
        for title in ("bees.txt", "bridges.txt"):
            (self.dir / title).write_text(f"all about {title}")
            self.books.append(self.dir / title)
        self.one, self.two = self.dir / "one", self.dir / "two"
        satchel.pack(self.one, self.books)
        satchel.pack(self.two, self.books)

    def test_packed_books_are_sound(self):
        self.assertEqual([len(s) for s in satchel.check(self.one)], [2, 0, 0])

    def test_damage_and_loss_are_told_apart(self):
        first, second = sorted(satchel.listed(self.one))
        (self.one / first).write_text("mice")
        (self.one / second).unlink()
        self.assertEqual(satchel.check(self.one), (set(), {first}, {second}))

    def test_the_second_satchel_says_what_to_copy(self):
        name = min(satchel.listed(self.one))
        (self.one / name).write_text("mice")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(satchel.main(["check", str(self.one), str(self.two)]), 1)
        self.assertIn(f"copy {name}", out.getvalue())
