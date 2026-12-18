"""Signatures made of fingerprints and nothing else. A key signs a fixed number of editions, each once.

The method is Lamport's one-time signature (1979) under Merkle's tree (1979). The booklet, Part 12,
explains it for someone with no program. Never sign two different things with the same number:
whoever sees both signatures can forge a third.
"""
from .fragment import sha

BITS, HALF = 256, 32


def secret(seed, number, j, side):
    return sha(seed + number.to_bytes(4, "big") + bytes([j, side]))


def bits(message):
    """The 256 bits of the message's fingerprint, the highest bit of the first byte first."""
    return [byte >> (7 - k) & 1 for byte in sha(message) for k in range(8)]


def leaf(publics):
    """One number's 512 public halves, as a single fingerprint."""
    return sha(b"\0" + b"".join(publics))


def join(left, right):
    return sha(b"\1" + left + right)


def tree(seed, height):
    """Every level, from the leaves up to the key."""
    levels = [[leaf(sha(secret(seed, n, j, side)) for j in range(BITS) for side in (0, 1))
               for n in range(2 ** height)]]
    while len(levels[-1]) > 1:
        row = levels[-1]
        levels.append([join(row[k], row[k + 1]) for k in range(0, len(row), 2)])
    return levels


def key(seed, height):
    return tree(seed, height)[-1][0]


def sign(seed, height, number, message):
    """number counts from 0. The signature is 4 + 256 × 64 + height × 32 bytes."""
    if not 0 <= number < 2 ** height:
        raise ValueError("this key has no such number")
    out = [number.to_bytes(4, "big")]
    for j, bit in enumerate(bits(message)):
        out += [secret(seed, number, j, bit), sha(secret(seed, number, j, 1 - bit))]
    place = number
    for row in tree(seed, height)[:-1]:
        out.append(row[place ^ 1])
        place //= 2
    return b"".join(out)


def verify(public, message, signature):
    """The number it was signed with, or None if this key did not sign this message."""
    body = len(signature) - 4 - BITS * 2 * HALF
    if body < 0 or body % HALF:
        return None
    number, place = int.from_bytes(signature[:4], "big"), int.from_bytes(signature[:4], "big")
    if number >= 2 ** (body // HALF):
        return None
    publics = []
    for j, bit in enumerate(bits(message)):
        shown, other = (signature[4 + (2 * j + k) * HALF:][:HALF] for k in (0, 1))
        publics += [sha(shown), other] if bit == 0 else [other, sha(shown)]
    node = leaf(publics)
    for k in range(body // HALF):
        sibling = signature[4 + BITS * 2 * HALF + k * HALF:][:HALF]
        node = join(node, sibling) if place % 2 == 0 else join(sibling, node)
        place //= 2
    return number if node == public else None
