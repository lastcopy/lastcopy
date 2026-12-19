"""Goes to tests/ with merge request 14. The two readers must agree, to the byte."""
import pathlib, random, shutil, subprocess, tempfile, unittest
from lastcopy.fragment import HEAD, pack, rebuild, sha


def liar(f):
    """The same fragment with every byte of its body changed, and sealed again so that it looks sound."""
    body = bytes(b ^ 1 for b in f[HEAD:])
    return f[:56] + sha(f[:56] + body) + body


BOOK = b"a book that somebody would like to spoil. " * 40


class OneLiar(unittest.TestCase):
    """What the second reader found in the first. The liar has a low number on purpose."""

    def test_first_reader_leaves_the_liar_out(self):
        for where in (0, 14, 29, 60):
            fragments = pack(BOOK)
            fragments[where] = liar(fragments[where])
            self.assertEqual(rebuild(fragments), {sha(BOOK): BOOK}, where)

    def test_first_reader_keeps_both_when_two_claim_one_number(self):
        fragments = pack(BOOK)
        self.assertEqual(rebuild([liar(fragments[0])] + fragments), {sha(BOOK): BOOK})

READER = pathlib.Path(__file__).resolve().parents[1] / "readers/reader.mjs"


@unittest.skipUnless(shutil.which("node"), "needs node")
class SecondReader(unittest.TestCase):
    def run_reader(self, fragments):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "in").mkdir()
            for i, f in enumerate(fragments):
                (d / "in" / str(i)).write_bytes(f)
            done = subprocess.run(["node", READER, d / "in", d / "out"], capture_output=True, text=True)
            return done.returncode, {p.name: p.read_bytes() for p in (d / "out").iterdir()}

    def test_any_thirty(self):
        r = random.Random(14)
        for size in (1, 29, 30, 31, 5000):
            data = r.randbytes(size)
            code, out = self.run_reader(r.sample(pack(data), 30))
            self.assertEqual((code, out), (0, {sha(data).hex(): data}))

    def test_twenty_nine_are_not_enough(self):
        self.assertEqual(self.run_reader(pack(b"nearly")[:29]), (1, {}))

    def test_a_damaged_fragment_is_not_used(self):
        bad = bytearray(pack(b"a book")[0])
        bad[-1] ^= 1
        self.assertEqual(self.run_reader([bytes(bad)] + pack(b"a book")[1:30]), (1, {}))

    def test_second_reader_leaves_the_liar_out(self):
        for where in (0, 14, 29, 60):
            fragments = pack(BOOK)
            fragments[where] = liar(fragments[where])
            self.assertEqual(self.run_reader(fragments), (0, {sha(BOOK).hex(): BOOK}), where)

    def test_second_reader_keeps_both_when_two_claim_one_number(self):
        fragments = pack(BOOK)
        self.assertEqual(self.run_reader([liar(fragments[0])] + fragments), (0, {sha(BOOK).hex(): BOOK}))
