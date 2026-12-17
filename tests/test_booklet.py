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
