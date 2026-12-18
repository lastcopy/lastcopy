"""Split a file into a hundred fragments, or rebuild it from any thirty. No network.

  python3 -m lastcopy split FILE DIR       write 100 fragments into a new folder
  python3 -m lastcopy join  DIR OUTFILE    rebuild the one work in a folder
"""
import pathlib
import sys
from .fragment import pack, rebuild
from .plainly import run


def main(argv):
    if len(argv) != 3 or argv[0] not in ("split", "join"):
        return __doc__
    src, dst = map(pathlib.Path, argv[1:])
    if dst.exists():
        return f"{dst} already exists; choose a new name"
    if argv[0] == "split":
        fragments = pack(src.read_bytes())
        dst.mkdir()
        for f in fragments:
            (dst / f"{f[12]:03}.fragment").write_bytes(f)
        print(f"100 fragments of {src} written to the new folder {dst}")
        print(f"fingerprint {fragments[0][24:56].hex()}")
    else:
        found = [p.read_bytes() for p in sorted(src.iterdir()) if p.is_file()]
        works = rebuild(found)
        if not works:
            return f"nothing in {src} can be rebuilt; it takes thirty fragments of the same work"
        if len(works) != 1:
            return f"rebuilt {len(works)} works; expected exactly 1"
        name, data = works.popitem()
        dst.write_bytes(data)
        print(f"{dst} rebuilt from the {len(found)} files in {src}, {len(data)} bytes")
        print(f"fingerprint {name.hex()}")
    return 0


if __name__ == "__main__":
    sys.exit(run(main))
