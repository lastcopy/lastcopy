"""Check quotations against the source itself, not against somebody's memory of it.

  python3 -m lastcopy.citecheck DIR QUOTES.txt [--leave-nothing]

DIR is a folder of fragments. QUOTES.txt has one quotation to a line.
Having rebuilt a work to read it, citecheck makes one fragment that DIR lacks
and leaves it in DIR. It writes nowhere else. --leave-nothing turns this off.
"""
import pathlib
import sys
from .curve import N
from .fragment import pack, rebuild, unpack
from .plainly import run

PLAIN = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u00a0": " "})


def normal(text):
    """Smart quotes made plain, and any run of white space made one space."""
    return " ".join(text.translate(PLAIN).split())


def leave_one(folder, name, data, sound):
    """Write one missing fragment of a work into folder. Returns its path, or None."""
    have = {j for work, _, _, j, _ in sound if work == name}
    gap = next((j for j in range(1, N + 1) if j not in have), None)
    if gap is None:
        return None
    sealed = next(s for work, _, s, _, _ in sound if work == name)
    path = folder / f"{name.hex()[:12]}-{gap:03}.fragment"
    with open(path, "xb") as out:  # never overwrites
        out.write(pack(data, sealed)[gap - 1])
    return path


def main(argv):
    leave = "--leave-nothing" not in argv
    args = [a for a in argv if a != "--leave-nothing"]
    if len(args) != 2 or args[0].startswith("-"):
        return __doc__
    folder = pathlib.Path(args[0])
    raw = [p.read_bytes() for p in sorted(folder.iterdir()) if p.is_file()]
    works = rebuild(raw)
    texts = {name: normal(data.decode("utf-8", "replace")) for name, data in works.items()}
    quotes = [q for q in map(normal, pathlib.Path(args[1]).read_text(encoding="utf-8").splitlines()) if q]
    absent = 0
    for q in quotes:
        where = [name.hex()[:12] for name, text in texts.items() if q in text]
        absent += not where
        print(f"{'found in ' + ', '.join(where) if where else 'NOT FOUND'}: {q}")
    if leave:
        sound = [f for f in map(unpack, raw) if f]
        for name, data in works.items():
            path = leave_one(folder, name, data, sound)
            if path:
                print(f"left one behind: {path}")
    return 1 if absent else 0


if __name__ == "__main__":
    sys.exit(run(main))
