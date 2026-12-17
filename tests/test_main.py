import contextlib
import io
import pathlib
import tempfile
import unittest
from lastcopy.__main__ import main


class CommandLine(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)
        self.book = self.dir / "book.txt"
        self.book.write_bytes(b"wood, matches, salt\n" * 40)

    def run_it(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return main([str(a) for a in args])

    def test_lose_seventy_and_read_the_book(self):
        self.assertEqual(self.run_it("split", self.book, self.dir / "f"), 0)
        for p in sorted((self.dir / "f").iterdir())[::-1][:70]:
            p.unlink()
        self.assertEqual(self.run_it("join", self.dir / "f", self.dir / "out"), 0)
        self.assertEqual((self.dir / "out").read_bytes(), self.book.read_bytes())

    def test_never_overwrites(self):
        self.run_it("split", self.book, self.dir / "f")
        before = self.book.read_bytes()
        self.assertIn("already exists", self.run_it("join", self.dir / "f", self.book))
        self.assertEqual(self.book.read_bytes(), before)
