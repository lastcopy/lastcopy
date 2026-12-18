import contextlib
import io
import pathlib
import tempfile
import unittest
from lastcopy.__main__ import main
from lastcopy.plainly import run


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

    def test_a_wrong_name_gets_one_plain_line(self):
        # The first person to try the README typed the name of a file that was not there.
        f = self.dir / "f"
        for args, word in ((["split", self.dir / "no-such-book.txt", f], "no file or folder"),
                           (["split", self.dir, f], "is a folder"),
                           (["join", self.dir / "nowhere", self.dir / "out"], "no file or folder"),
                           (["join", self.book, self.dir / "out"], "is a file")):
            said = run(main, [str(a) for a in args])
            self.assertIn(word, said)
            self.assertNotIn("\n", said)
        self.assertFalse(f.exists())

    def test_too_few_fragments_says_so(self):
        self.run_it("split", self.book, self.dir / "f")
        for p in sorted((self.dir / "f").iterdir())[29:]:
            p.unlink()
        self.assertIn("thirty", self.run_it("join", self.dir / "f", self.dir / "out"))
        self.assertFalse((self.dir / "out").exists())

    def test_it_says_where_things_went(self):
        # The same person then could not find the fragments, or tell what to compare.
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            main(["split", str(self.book), str(self.dir / "f")])
            for p in sorted((self.dir / "f").iterdir())[:70]:
                p.unlink()
            main(["join", str(self.dir / "f"), str(self.dir / "out")])
        split, print1, join, print2 = said.getvalue().splitlines()
        self.assertIn(str(self.dir / "f"), split)
        self.assertIn("100", split)
        self.assertIn(str(self.dir / "out"), join)
        self.assertIn("30 files", join)
        self.assertEqual(print1, print2)
