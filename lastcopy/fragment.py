"""Fragments: an 88-byte header, then a body. A work's name is its fingerprint."""
import hashlib
import random
from .curve import K, N, decode, encode

MAGIC, VERSION, HEAD = b"LASTCOPY", 1, 88


def sha(b):
    return hashlib.sha256(b).digest()


def pack(data, sealed=False):
    """All hundred fragments of a work, in order."""
    if not data:
        raise ValueError("an empty work has no fragments")
    out = []
    for j, body in enumerate(encode(data), 1):
        first = (MAGIC + bytes([VERSION, int(sealed), N, K, j, 0, 0, 0])
                 + len(data).to_bytes(8, "big") + sha(data))
        out.append(first + sha(first + body) + body)
    return out


def unpack(f):
    """(work's name, length, sealed, number, body), or None if this is not a sound fragment."""
    if len(f) <= HEAD or f[:8] != MAGIC or f[8] != VERSION or (f[10], f[11]) != (N, K):
        return None
    if f[9] > 1 or f[13:16] != b"\0\0\0" or not 1 <= f[12] <= N:
        return None
    if sha(f[:56] + f[HEAD:]) != f[56:HEAD]:
        return None
    length = int.from_bytes(f[16:24], "big")
    if len(f) - HEAD != -(-length // K):
        return None
    return f[24:56], length, f[9] == 1, f[12], f[HEAD:]


def rebuild(fragments, tries=1000):
    """{work's name: the work}. If a forged fragment got in, other sets of thirty are tried.

    The other sets are drawn by lot. Taking them in order kept the same first twenty-nine for a
    thousand tries, so one forged fragment with a low number was never left out (request 0014).
    """
    piles = {}
    for f in filter(None, map(unpack, fragments)):
        piles.setdefault(f[:3], set()).add(f[3:])
    done = {}
    for (name, length, _), got in piles.items():
        got, lot = sorted(got), random.Random(name)
        for t in range(0 if len(got) < K else 1 if len(got) == K else tries + 1):
            pick = got[:K] if t == 0 else lot.sample(got, K)
            if len({j for j, _ in pick}) == K:
                data = decode(dict(pick), length)
                if sha(data) == name:
                    done[name] = data
                    break
    return done
