"""Satchels: whole books, in a cupboard. No algebra.

  python3 -m lastcopy.satchel pack  NEWDIR FILE...   copy files, each named by its fingerprint
  python3 -m lastcopy.satchel check DIR [OTHERDIR]   read every file; compare two satchels
"""
import pathlib
import sys
from .fragment import sha
from .plainly import run

INDEX = "INDEX.txt"


def pack(folder, files):
    folder = pathlib.Path(folder)
    books = [(pathlib.Path(f).name, pathlib.Path(f).read_bytes()) for f in files]
    folder.mkdir()
    entries = []
    for title, data in books:
        name = sha(data).hex()
        (folder / name).write_bytes(data)
        entries.append(f"title: {title}\nname: {name}\nstate: held\n")
    (folder / INDEX).write_text("\n".join(entries), encoding="utf-8")


def listed(folder):
    lines = (pathlib.Path(folder) / INDEX).read_text(encoding="utf-8").splitlines()
    return {line[6:] for line in lines if line.startswith("name: ")}


def check(folder):
    """(sound, damaged, missing), as sets of names."""
    folder = pathlib.Path(folder)
    sound, damaged, missing = set(), set(), set()
    for name in listed(folder):
        try:
            data = (folder / name).read_bytes()
        except FileNotFoundError:
            missing.add(name)
            continue
        (sound if sha(data).hex() == name else damaged).add(name)
    return sound, damaged, missing


def main(argv):
    if len(argv) >= 3 and argv[0] == "pack":
        if pathlib.Path(argv[1]).exists():
            return f"{argv[1]} already exists; choose a new name"
        pack(argv[1], argv[2:])
        print(f"{len(argv) - 2} books. Now make a second one, and keep it in another building.")
        return 0
    if len(argv) in (2, 3) and argv[0] == "check":
        good, bad = set(), set()
        for folder in argv[1:]:
            sound, damaged, missing = check(folder)
            good |= sound
            bad |= damaged | missing
            print(f"{folder}: {len(sound)} sound, {len(damaged)} damaged, {len(missing)} missing")
        for name in sorted(bad & good):
            print(f"copy {name} from the satchel that still has it")
        return 1 if bad else 0
    return __doc__


if __name__ == "__main__":
    sys.exit(run(main))
