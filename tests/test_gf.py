import unittest
from lastcopy.gf import EXP, LOG, div, mul


class Arithmetic(unittest.TestCase):
    def test_tables_visit_every_byte_but_zero_once(self):
        self.assertEqual(sorted(EXP), list(range(1, 256)))

    def test_division_undoes_multiplication(self):
        for a in range(256):
            for b in range(1, 256):
                self.assertEqual(div(mul(a, b), b), a)

    def test_agrees_with_long_multiplication(self):
        def slow(a, b):
            out = 0
            while b:
                if b & 1:
                    out ^= a
                a <<= 1
                if a > 255:
                    a ^= 0x11D
                b >>= 1
            return out
        for a in range(256):
            for b in range(256):
                self.assertEqual(mul(a, b), slow(a, b))

    def test_no_dividing_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            div(1, 0)
