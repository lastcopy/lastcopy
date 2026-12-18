"""Builds booklet.html and booklet.pdf. Every table and example is computed here, never typed.

Needs Chrome or Chromium, and pdftotext (to find the page numbers for the contents).
"""
import hashlib, html, os, pathlib, re, shutil, subprocess, sys
from math import isqrt
from types import SimpleNamespace
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lastcopy import curve, draw, fragment, gf, sign

R = SimpleNamespace(**(vars(gf) | vars(curve) | vars(fragment) | vars(draw)))

here = pathlib.Path(__file__).resolve().parent
CHROME = (os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
          or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
hx = lambda b: " ".join(f"{x:02x}" for x in b)
blk = lambda b: "\n".join(hx(b[i:i + 16]) for i in range(0, len(b), 16))
def grid(head, rows): 
    return ('<table class="n"><tr><th></th>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" +
            "".join(f"<tr><th>{a}</th>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for a, r in rows) + "</table>")

S = {}
on = {(i * 37 + 11) % 100 for i in range(30)}
S["GRID"] = "".join(f'<i class="{"on" if i in on else ""}"></i>' for i in range(100))
H = "0123456789abcdef"
S["ASCII"] = grid(H, [(H[r] + "_", [html.escape(chr(r * 16 + c)) if 32 < r * 16 + c < 127 else "" for c in range(16)]) for r in range(2, 8)])
S["EXP"] = grid([f"+{c}" for c in range(10)], [(r, [f"{R.EXP[r + c]:02x}" if r + c < 255 else "" for c in range(10)]) for r in range(0, 255, 10)])
S["LOG"] = grid(H, [(H[r] + "_", [R.LOG[r * 16 + c] if r + c else "–" for c in range(16)]) for r in range(16)])

a, b = 0x43, 0x54
la, lb = R.LOG[a], R.LOG[b]
d = la - lb
S["MULEX"] = (f"43 × 54:  logs {la} and {lb}; sum {la + lb}" + (f"; less 255 is {la + lb - 255}" if la + lb >= 255 else "") +
              f"\n          Power[{(la + lb) % 255}] = {R.mul(a, b):02x}\n"
              f"43 ÷ 54:  {la} − {lb} = {d}" + (f"; plus 255 is {d + 255}" if d < 0 else "") +
              f"\n          Power[{d % 255}] = {R.div(a, b):02x}")

cat = b"CAT"
frs = R.encode(cat, 5, 3)
def lines(places, vals, targets, label):
    out = []
    for t in targets:
        w = R.weights(places, t)
        prods = [R.mul(x, y) for x, y in zip(w, vals)]
        res = prods[0] ^ prods[1] ^ prods[2]
        out.append(f"place {t}:  weights {hx(w)}\n  " + " ⊕ ".join(f"{x:02x}×{y:02x}" for x, y in zip(w, vals)) +
                   f"\n  = {' ⊕ '.join(f'{p:02x}' for p in prods)} = {res:02x}   {label(t, res)}")
    return "\n".join(out)
w0 = R.div(3 ^ 1, 0 ^ 1), R.div(3 ^ 2, 0 ^ 2)
S["CATENC"] = (f"Place 3, weight of place 0, in full:\n  (3⊕1)÷(0⊕1) × (3⊕2)÷(0⊕2)\n  = 02÷01 × 01÷02\n  = {w0[0]:02x} × {w0[1]:02x} = {R.mul(*w0):02x}\n\n" +
               lines([0, 1, 2], cat, range(3, 8), lambda t, r: f"fragment {t - 2}"))
ks = [2, 4, 5]
S["CATDEC"] = lines([k + 2 for k in ks], [frs[k - 1][0] for k in ks], range(3), lambda t, r: f"the letter {chr(r)}")
assert R.decode({k: frs[k - 1] for k in ks}, 3, 3) == cat

primes = [p for p in range(2, 312) if all(p % q for q in range(2, isqrt(p) + 1))]
def cbrt(n):
    lo, hi = 0, n
    while lo < hi:
        m = (lo + hi + 1) // 2
        lo, hi = (m, hi) if m ** 3 <= n else (lo, m - 1)
    return lo
M = 2 ** 32
H0 = [isqrt(p << 64) % M for p in primes[:8]]
KK = [cbrt(p << 96) % M for p in primes]
def sha_by_the_booklet(msg):
    turn = lambda x, n: (x >> n | x << 32 - n) % M
    m = msg + b"\x80" + b"\0" * ((55 - len(msg)) % 64) + (8 * len(msg)).to_bytes(8, "big")
    st = H0[:]
    for o in range(0, len(m), 64):
        W = [int.from_bytes(m[o + 4 * i:o + 4 * i + 4], "big") for i in range(16)]
        for t in range(16, 64):
            x, y = W[t - 15], W[t - 2]
            W.append((W[t - 16] + (turn(x, 7) ^ turn(x, 18) ^ x >> 3) + W[t - 7] + (turn(y, 17) ^ turn(y, 19) ^ y >> 10)) % M)
        a, b, c, d, e, f, g, h = st
        for t in range(64):
            T1 = h + (turn(e, 6) ^ turn(e, 11) ^ turn(e, 25)) + (e & f ^ (M - 1 - e) & g) + KK[t] + W[t]
            T2 = (turn(a, 2) ^ turn(a, 13) ^ turn(a, 22)) + (a & b ^ a & c ^ b & c)
            a, b, c, d, e, f, g, h = (T1 + T2) % M, a, b, c, (d + T1) % M, e, f, g
        st = [(p + q) % M for p, q in zip(st, (a, b, c, d, e, f, g, h))]
    return b"".join(x.to_bytes(4, "big") for x in st)
for n in (0, 3, 48, 55, 56, 64, 119, 120, 500):
    assert sha_by_the_booklet(b"q" * n) == hashlib.sha256(b"q" * n).digest()
words = lambda ws: '<table class="k">' + "".join("<tr>" + "".join(f"<td>{w:08x}</td>" for w in ws[i:i + 4]) + "</tr>" for i in range(0, len(ws), 4)) + "</table>"
S["H"], S["KT"] = words(H0), words(KK)
S["SHAEX"] = f"The empty message (no bytes):\n{blk(R.sha(b''))}\n\nabc   (61 62 63):\n{blk(R.sha(b'abc'))}"

motto = b"Someone once thought this was worth remembering."
assert len(motto) == 48
fr = list(R.pack(motto))
S["MOTTO"], S["MNAME"], S["FRAG1"] = motto.decode(), blk(R.sha(motto)), blk(fr[0])
S["BODIES"] = grid([f"+{c}" for c in range(1, 11)], [(r, [fr[r + c][88:].hex() for c in range(10)]) for r in range(0, 100, 10)])

season, roll = R.sha(b"season one"), [R.sha(f"keeper {i}".encode()) for i in range(1, 7)]
seats = R.draw(season, R.sha(motto), roll, 3)
S["DRAW"] = ("A small draw to check against: six keepers, three seats.\n"
             "Season number: fingerprint of the text  season one\n"
             "Keepers: fingerprints of the texts  keeper 1  to  keeper 6\n"
             "Work: the sentence in Part 7\n\n" +
             "\n".join(f"Seat {j} goes to keeper {roll.index(c) + 1}; its result begins {hx(R.sha(season + R.sha(motto) + bytes([j]) + c)[:4])}" for j, c in enumerate(seats, 1)))

seed, levels, edition = R.sha(b"a secret"), 2, 2
said = (f"LASTCOPY EDITION 1\nedition: {edition}\ncatalogue: {R.sha(motto).hex()}\nroll: {R.sha(b'').hex()}\n").encode()
signed = sign.sign(seed, levels, edition - 1, said)
assert sign.verify(sign.key(seed, levels), said, signed) == edition - 1 and len(signed) == 4 + 512 * 32 + levels * 32
first = sign.bits(said)[:8]
S["SIGN"] = ("A small key to check against: four sets, so two halvings.\n"
             "Seed: the fingerprint of the text  a secret\n\n"
             f"The key:\n{blk(sign.key(seed, levels))}\n\n"
             f"The note is edition {edition}. Its catalogue is the sentence\nin Part 7, and its roll is the empty message. The note's fingerprint:\n{blk(R.sha(said))}\n"
             f"Its first eight bits are {''.join(map(str, first))}, so pair 0 shows its {first[0]}:\n{blk(signed[4:36])}\n\n"
             f"It is signed with set {edition - 1}, whose leaf is:\n{blk(sign.tree(seed, levels)[0][edition - 1])}\n\n"
             "The path:\n" + "\n".join(blk(signed[-32 * k:][:32]) for k in range(levels, 0, -1)) + "\n\n"
             f"The fingerprint of the whole signature, {len(signed):,} bytes:\n{blk(R.sha(signed))}")

tpl = (here / "template.html").read_text()
heads = [re.sub("<.*?>", "|", h).strip("|").split("||") for h in re.findall(r"<h2>(.*?)</h2>", tpl)]
heads = [re.sub(r"\|+", "|", "|".join(h)).split("|") for h in heads]
def render(pages):
    S["TOC"] = "".join(f"<tr><td>{h[0] if len(h) > 1 else ''}</td><td>{h[-1]}</td><td>{pages.get(h[-1], '')}</td></tr>" for h in heads)
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: S[m[1]], tpl)
    (here / "booklet.html").write_text(out)
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={here/'booklet.pdf'}",
                    (here / "booklet.html").as_uri()], check=True, capture_output=True, timeout=120)
    txt = subprocess.run(["pdftotext", "-layout", here / "booklet.pdf", "-"], check=True, capture_output=True, text=True).stdout.split("\f")
    found = {}
    for h in heads:
        for n, page in enumerate(txt, 1):
            top = [l.strip() for l in page.splitlines() if l.strip()][:2]
            if h[-1] in top and n > 2: found[h[-1]] = n; break
    assert len(found) == len(heads), set(h[-1] for h in heads) - set(found)
    return found, len(txt) - 1
first, _ = render({})
second, pages = render(first)
assert first == second
print(pages, "pages;", second)
