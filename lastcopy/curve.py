"""The curve: k bytes fix it, and any k of its points give them back."""
from .gf import div, mul

N, K = 100, 30


def weights(places, target):
    """How much each known place contributes to the target place."""
    out = []
    for p in places:
        w = 1
        for q in places:
            if q != p:
                w = mul(w, div(target ^ q, p ^ q))
        out.append(w)
    return out


def combine(ws, strips):
    out = bytearray(len(strips[0]))
    for w, strip in zip(ws, strips):
        if w:
            table = bytes(mul(w, b) for b in range(256))
            for r, b in enumerate(strip.translate(table)):
                out[r] ^= b
    return bytes(out)


def encode(data, n=N, k=K):
    """Bodies of fragments 1 to n. The work sits at places 0 to k-1, fragment j at k-1+j."""
    rows = -(-len(data) // k)
    data = data.ljust(rows * k, b"\0")
    strips = [data[i::k] for i in range(k)]
    return [combine(weights(range(k), k - 1 + j), strips) for j in range(1, n + 1)]


def decode(bodies, length, k=K):
    """bodies: {fragment number: body}, at least k of them."""
    if len(bodies) < k:
        raise ValueError(f"{len(bodies)} fragments; {k} are needed")
    js = sorted(bodies)[:k]
    places = [k - 1 + j for j in js]
    strips = [combine(weights(places, t), [bodies[j] for j in js]) for t in range(k)]
    return bytes(b for row in zip(*strips) for b in row)[:length]
