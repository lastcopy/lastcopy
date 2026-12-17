import unittest
from lastcopy.fragment import HEAD, pack, rebuild, sha, unpack

WORK = b"Someone once thought this was worth remembering."


def forge(f):
    """A fragment with a false body and a perfectly good check."""
    body = bytes(b ^ 0xFF for b in f[HEAD:])
    return f[:56] + sha(f[:56] + body) + body


class Forged(unittest.TestCase):
    def test_the_check_does_not_catch_a_lie(self):
        self.assertIsNotNone(unpack(forge(pack(WORK)[0])))

    def test_one_lie_among_thirty_one(self):
        fs = pack(WORK)[:31]
        for i in (0, 15, 30):
            heap = fs[:i] + [forge(fs[i])] + fs[i + 1:]
            self.assertEqual(rebuild(heap), {sha(WORK): WORK})

    def test_the_true_and_the_false_fragment_together(self):
        fs = pack(WORK)[:30]
        self.assertEqual(rebuild([forge(fs[0])] + fs), {sha(WORK): WORK})

    def test_one_lie_in_exactly_thirty_gives_nothing_rather_than_a_false_book(self):
        fs = pack(WORK)[:30]
        self.assertEqual(rebuild([forge(fs[0])] + fs[1:]), {})
