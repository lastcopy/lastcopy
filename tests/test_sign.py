import unittest
from lastcopy.fragment import sha
from lastcopy.sign import BITS, bits, key, sign, verify

SEED, HEIGHT = sha(b"a secret"), 3
KEY = key(SEED, HEIGHT)
NOTE = b"edition: 3\ncatalogue: what the librarian saw\n"


class Signatures(unittest.TestCase):
    def test_every_number_signs_and_checks(self):
        for n in range(2 ** HEIGHT):
            self.assertEqual(verify(KEY, NOTE, sign(SEED, HEIGHT, n, NOTE)), n)

    def test_another_message_is_refused(self):
        s = sign(SEED, HEIGHT, 2, NOTE)
        self.assertIsNone(verify(KEY, NOTE.replace(b"3", b"4"), s))

    def test_another_key_is_refused(self):
        self.assertIsNone(verify(key(sha(b"another secret"), HEIGHT), NOTE, sign(SEED, HEIGHT, 2, NOTE)))

    def test_any_changed_byte_is_refused(self):
        s = sign(SEED, HEIGHT, 5, NOTE)
        for at in list(range(0, len(s), 97)) + [len(s) - 1]:
            self.assertIsNone(verify(KEY, NOTE, s[:at] + bytes([s[at] ^ 1]) + s[at + 1:]), at)

    def test_a_cut_or_padded_signature_is_refused(self):
        s = sign(SEED, HEIGHT, 5, NOTE)
        for bad in (b"", s[:-1], s[:-32], s + b"\0", s + bytes(32)):
            self.assertIsNone(verify(KEY, NOTE, bad))

    def test_the_number_cannot_be_moved(self):
        s = sign(SEED, HEIGHT, 5, NOTE)
        self.assertIsNone(verify(KEY, NOTE, (4).to_bytes(4, "big") + s[4:]))

    def test_a_number_past_the_end_is_an_error(self):
        with self.assertRaises(ValueError):
            sign(SEED, HEIGHT, 2 ** HEIGHT, NOTE)

    def test_two_signatures_with_one_number_give_the_secrets_away(self):
        # This is why a number is used once: for every pair whose bit differs, both secrets are now public.
        other = b"something else"
        one, two = sign(SEED, HEIGHT, 1, NOTE), sign(SEED, HEIGHT, 1, other)
        both = [j for j, (a, b) in enumerate(zip(bits(NOTE), bits(other))) if a != b]
        self.assertGreater(len(both), 90)
        for j in both:
            self.assertNotEqual(one[4 + 64 * j:][:32], two[4 + 64 * j:][:32])
        self.assertEqual(len(bits(NOTE)), BITS)
