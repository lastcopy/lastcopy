import contextlib
import io
import pathlib
import tempfile
import unittest
from lastcopy.citecheck import main
from lastcopy.fragment import pack, rebuild

WORK = "The road stops at the weir.\nShe said,  \u201cNo.\u201d\n".encode()


class CiteCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.top = pathlib.Path(tmp.name)
        self.dir = self.top / "fragments"
        self.dir.mkdir()
        self.all = pack(WORK)
        for f in self.all[:30]:
            (self.dir / f"{f[12]:03}.fragment").write_bytes(f)

    def run_it(self, quotes, *flags):
        (self.top / "q.txt").write_text(quotes, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([str(self.dir), str(self.top / "q.txt"), *flags])
        return code, out.getvalue()

    def test_spacing_and_smart_quotes_are_forgiven(self):
        code, out = self.run_it('weir. She said, "No."\n', "--leave-nothing")
        self.assertEqual((code, "NOT FOUND" in out), (0, False))

    def test_a_wrong_word_is_not(self):
        code, out = self.run_it("The road stops at the river.\n", "--leave-nothing")
        self.assertEqual((code, "NOT FOUND" in out), (1, True))

    def test_leaves_one_true_fragment_behind_and_says_so(self):
        before = {p.name for p in self.dir.iterdir()}
        _, out = self.run_it("weir\n", "--leave-one")
        new = [p for p in self.dir.iterdir() if p.name not in before]
        self.assertEqual([p.read_bytes() for p in new], [self.all[30]])
        self.assertIn(str(new[0]), out)
        (self.dir / "001.fragment").unlink()
        self.assertEqual(list(rebuild(p.read_bytes() for p in self.dir.iterdir()).values()), [WORK])

    def test_writes_nowhere_else(self):
        self.run_it("weir\n")
        self.assertEqual({p.name for p in self.top.iterdir()}, {"fragments", "q.txt"})

    def test_leave_nothing(self):
        self.run_it("weir\n", "--leave-nothing")
        self.assertEqual(len(list(self.dir.iterdir())), 30)
