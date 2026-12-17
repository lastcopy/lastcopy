import random
import unittest
from lastcopy.fragment import pack, rebuild, sha, unpack

WORK = b"Someone once thought this was worth remembering."


class Fragments(unittest.TestCase):
    def test_the_name_is_the_fingerprint(self):
        self.assertEqual({unpack(f)[0] for f in pack(WORK)}, {sha(WORK)})

    def test_any_changed_byte_is_noticed(self):
        f = pack(WORK)[0]
        for i in range(len(f)):
            self.assertIsNone(unpack(f[:i] + bytes([f[i] ^ 1]) + f[i + 1:]), i)

    def test_two_works_in_one_heap(self):
        rng = random.Random(3)
        other = rng.randbytes(1000)
        heap = rng.sample(pack(WORK), 30) + rng.sample(pack(other), 30)
        rng.shuffle(heap)
        self.assertEqual(rebuild(heap), {sha(WORK): WORK, sha(other): other})

    def test_too_few_gives_nothing(self):
        self.assertEqual(rebuild(pack(WORK)[:29]), {})

    def test_an_empty_work_is_refused(self):
        with self.assertRaises(ValueError):
            pack(b"")
