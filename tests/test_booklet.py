import html
import pathlib
import re
import unittest
from lastcopy.fragment import HEAD, pack

BOOKLET = pathlib.Path(__file__).resolve().parents[1] / "booklet" / "booklet.html"


class Booklet(unittest.TestCase):
    """The printed page and the program must agree. If they differ, one of them is wrong."""

    def test_the_hundred_bodies_are_the_ones_we_make(self):
        page = html.unescape(re.sub(r"<[^>]+>", " ", BOOKLET.read_text(encoding="utf-8")))
        printed = re.findall(r"\b[0-9a-f]{4}\b", page[page.index("bodies of all one hundred"):])[:100]
        made = [f[HEAD:].hex() for f in pack(b"Someone once thought this was worth remembering.")]
        self.assertEqual(printed, made)

    def test_the_signature_is_the_one_we_make(self):
        from lastcopy import sign
        from lastcopy.fragment import sha
        page = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", BOOKLET.read_text(encoding="utf-8"))))
        seed = sha(b"a secret")
        note = (f"LASTCOPY EDITION 1\nedition: 2\ncatalogue: {sha(b'Someone once thought this was worth remembering.').hex()}\n"
                f"roll: {sha(b'').hex()}\n").encode()
        spaced = lambda b: " ".join(f"{x:02x}" for x in b)
        signed = sign.sign(seed, 2, 1, note)
        for what in (sign.key(seed, 2), sha(note), signed[4:36], sha(signed)):
            self.assertIn(spaced(what), page[page.index("A small key to check against"):])
