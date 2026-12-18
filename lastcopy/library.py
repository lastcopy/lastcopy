"""A whole small library on one computer. Folders stand in for keepers. Nothing leaves this machine.

  python3 -m lastcopy.library new   LIBRARY [KEEPERS]    an empty library, with 150 keepers unless you say
  python3 -m lastcopy.library add   LIBRARY FILE...      take books in; each becomes a hundred fragments
  python3 -m lastcopy.library find  LIBRARY [WORDS]      look in the catalogue
  python3 -m lastcopy.library count LIBRARY              how many fragments of each book are left
  python3 -m lastcopy.library get   LIBRARY WORDS OUTFILE   rebuild one book from whoever still has it

Then delete some of the folders in LIBRARY/keepers, and count again.

The catalogue is a text file. The draw says which keeper holds which fragment, so a reader who has
the catalogue and the roll knows where to ask, and asks nobody for permission.
"""
import pathlib
import sys
from .draw import draw
from .fragment import pack, rebuild, sha, unpack
from .plainly import run

CATALOGUE, ROLL, KEEPERS = "CATALOGUE.txt", "ROLL.txt", "keepers"
SEASON = sha(b"season 1")  # one season only; a real library draws again each season


def roll(lib):
    return (lib / ROLL).read_text(encoding="utf-8").split()


def catalogue(lib):
    """[(title, name, length)], in the order the books came in."""
    books = []
    for entry in (lib / CATALOGUE).read_text(encoding="utf-8").split("\n\n"):
        fields = dict(line.split(": ", 1) for line in entry.splitlines() if ": " in line)
        if fields:
            books.append((fields["title"], fields["name"], int(fields["bytes"])))
    return books


def seats(lib, name):
    """Where each of the hundred fragments of this book belongs: [(number, file)]."""
    keepers = {sha(k.encode()): k for k in roll(lib)}
    seated = draw(SEASON, bytes.fromhex(name), list(keepers))
    return [(j, lib / KEEPERS / keepers[k] / f"{name[:16]}.{j:03}.fragment") for j, k in enumerate(seated, 1)]


def held(lib, name):
    """The fragments of this book that can still be read."""
    found = []
    for _, where in seats(lib, name):
        try:
            found.append(where.read_bytes())
        except OSError:
            pass  # that keeper has gone, or lost it
    return found


def sound(fragments):
    """Those that are what they say they are."""
    return [f for f in fragments if unpack(f)]


def matching(lib, words):
    wanted = words.lower().split()
    return [b for b in catalogue(lib) if b[1].startswith(words.lower()) or all(w in b[0].lower() for w in wanted)]


def add(lib, files):
    known = {name: title for title, name, _ in catalogue(lib)}
    for f in map(pathlib.Path, files):
        data = f.read_bytes()
        name, title = sha(data).hex(), "".join(c if c.isprintable() else " " for c in f.name)
        if name in known:
            print(f"{f.name}: already here as {known[name]}. The same book is kept once.")
            continue
        for (_, where), fragment in zip(seats(lib, name), pack(data)):
            if where.parent.is_dir():  # a keeper who has gone is not sent anything
                where.write_bytes(fragment)
        with (lib / CATALOGUE).open("a", encoding="utf-8") as c:
            c.write(f"title: {title}\nname: {name}\nbytes: {len(data)}\n\n")
        known[name] = title
        print(f"{title}: 100 fragments, with {len(set(w.parent for _, w in seats(lib, name)))} keepers")


def main(argv):
    if len(argv) < 2 or argv[0] not in ("new", "add", "find", "count", "get"):
        return __doc__
    lib = pathlib.Path(argv[1])
    if argv[0] == "new" and len(argv) in (2, 3):
        if lib.exists():
            return f"{lib} already exists; choose a new name"
        n = int(argv[2]) if len(argv) == 3 else 150
        if not 1 <= n <= 9999:
            return "between 1 and 9999 keepers"
        names = [f"keeper-{i:04}" for i in range(1, n + 1)]
        for k in names:
            (lib / KEEPERS / k).mkdir(parents=True)
        (lib / ROLL).write_text("\n".join(names) + "\n", encoding="utf-8")
        (lib / CATALOGUE).write_text("", encoding="utf-8")
        print(f"{lib}: an empty library with {n} keepers, each a folder in {lib / KEEPERS}")
        return 0
    if argv[0] == "add" and len(argv) > 2:
        add(lib, argv[2:])
        return 0
    if argv[0] == "find":
        books = matching(lib, " ".join(argv[2:]))
        for title, name, length in books:
            print(f"{name[:12]}  {length:>10} bytes  {title}")
        print(f"{len(books)} of {len(catalogue(lib))} books")
        return 0
    if argv[0] == "count" and len(argv) == 2:
        here = sum(1 for k in roll(lib) if (lib / KEEPERS / k).is_dir())
        lost = 0
        for title, name, _ in catalogue(lib):
            left = len(sound(held(lib, name)))
            lost += left < 30
            print(f"{left:>3} of 100  {'LOST' if left < 30 else 'safe'}  {title}")
        print(f"{here} of {len(roll(lib))} keepers are still here. {lost} of {len(catalogue(lib))} books cannot be rebuilt.")
        return 1 if lost else 0
    if argv[0] == "get" and len(argv) == 4:
        out = pathlib.Path(argv[3])
        if out.exists():
            return f"{out} already exists; choose a new name"
        books = matching(lib, argv[2])
        if len(books) != 1:
            return f"{len(books)} books match {argv[2]!r}; it has to be exactly one. Try find."
        title, name, _ = books[0]
        found = held(lib, name)
        work = rebuild(found).get(bytes.fromhex(name))
        if work is None:
            return f"{title}: only {len(sound(found))} sound fragments are left, and it takes thirty. It is lost."
        out.write_bytes(work)
        print(f"{out} rebuilt from {len(found)} fragments of {title}")
        print(f"fingerprint {name}")
        return 0
    return __doc__


if __name__ == "__main__":
    sys.exit(run(main))
