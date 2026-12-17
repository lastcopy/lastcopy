import random
import unittest
from itertools import combinations
from lastcopy.curve import decode, encode


class Curve(unittest.TestCase):
    def test_cat_from_every_three_of_five(self):
        bodies = dict(enumerate(encode(b"CAT", 5, 3), 1))
        for pick in combinations(bodies, 3):
            self.assertEqual(decode({j: bodies[j] for j in pick}, 3, 3), b"CAT")

    def test_any_thirty_of_a_hundred(self):
        rng = random.Random(1960)
        for size in (1, 29, 30, 31, 5000):
            data = rng.randbytes(size)
            bodies = dict(enumerate(encode(data), 1))
            for _ in range(5):
                pick = rng.sample(sorted(bodies), 30)
                self.assertEqual(decode({j: bodies[j] for j in pick}, size), data)

    def test_twenty_nine_are_refused(self):
        bodies = dict(enumerate(encode(b"x" * 90)[:29], 1))
        with self.assertRaises(ValueError):
            decode(bodies, 90)
