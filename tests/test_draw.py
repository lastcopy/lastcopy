import unittest
from collections import Counter
from lastcopy.draw import draw
from lastcopy.fragment import sha

SEASON, WORK = sha(b"season one"), sha(b"a work")


def keepers(n):
    return [sha(f"keeper {i}".encode()) for i in range(1, n + 1)]


class Draw(unittest.TestCase):
    def test_the_order_of_the_roll_does_not_matter(self):
        roll = keepers(150)
        self.assertEqual(draw(SEASON, WORK, roll), draw(SEASON, WORK, roll[::-1]))

    def test_nobody_sits_twice_while_others_stand(self):
        self.assertEqual(len(set(draw(SEASON, WORK, keepers(150)))), 100)

    def test_with_few_keepers_the_seats_are_shared_evenly(self):
        self.assertEqual(sorted(Counter(draw(SEASON, WORK, keepers(40))).values()), [2] * 20 + [3] * 20)

    def test_another_season_is_another_draw(self):
        roll = keepers(150)
        self.assertNotEqual(draw(SEASON, WORK, roll), draw(sha(b"season two"), WORK, roll))

    def test_an_empty_roll_is_an_error(self):
        with self.assertRaises(ValueError):
            draw(SEASON, WORK, [])
