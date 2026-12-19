// A second reader for Last Copy fragments, written from the booklet and not from the Python.
//   node reader.mjs DIR OUTDIR     rebuild every work in DIR that has thirty sound fragments
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const N = 100, K = 30, HEAD = 88;
const sha = (...parts) => parts.reduce((h, p) => h.update(p), createHash("sha256")).digest();

// Part 3 of the booklet: double, and fold back with 0x11d
const power = new Uint8Array(255), log = new Uint8Array(256);
for (let i = 0, x = 1; i < 255; i++) {
  power[i] = x;
  log[x] = i;
  x = x * 2 > 255 ? (x * 2) ^ 0x11d : x * 2;
}
const times = (a, b) => (a && b ? power[(log[a] + log[b]) % 255] : 0);
const over = (a, b) => (a ? power[(log[a] - log[b] + 255) % 255] : 0);

// Part 4: the weight of each known place, for the value at place t
export const weights = (places, t) =>
  places.map((p) => places.reduce((w, q) => (q === p ? w : times(w, over(t ^ q, p ^ q))), 1));

export function sound(f) {
  if (f.length <= HEAD || f.toString("latin1", 0, 8) !== "LASTCOPY" || f[8] !== 1 || f[9] > 1) return null;
  if (f[10] !== N || f[11] !== K || f[12] < 1 || f[12] > N || f[13] || f[14] || f[15]) return null;
  if (!sha(f.subarray(0, 56), f.subarray(HEAD)).equals(f.subarray(56, HEAD))) return null;
  const length = Number(f.readBigUInt64BE(16));
  if (f.length - HEAD !== Math.ceil(length / K)) return null;
  return { name: f.toString("hex", 24, 56), sealed: f[9] === 1, length, number: f[12], body: f.subarray(HEAD),
    seal: f.toString("hex", 56, HEAD) };
}

export function rebuild(pieces) {
  const places = pieces.map((p) => K - 1 + p.number);
  const out = Buffer.alloc(pieces[0].body.length * K);
  for (let t = 0; t < K; t++) {
    const w = weights(places, t);
    for (let g = 0; g < pieces[0].body.length; g++)
      out[g * K + t] = pieces.reduce((sum, p, i) => sum ^ times(w[i], p.body[g]), 0);
  }
  return out.subarray(0, pieces[0].length);
}

// A fragment can lie and still carry a good seal, because anyone can seal what they wrote. Only the
// work's name catches it. So when thirty do not give the name, draw another thirty by lot, and go on.
export function* thirties(all, seed, tries = 1000) {
  yield all.slice(0, K);
  if (all.length === K) return; // there is no other thirty to try
  let x = seed >>> 0 || 1;
  for (let t = 0; t < tries; t++) {
    const a = all.slice();
    for (let i = 0; i < K; i++) {
      x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; // xorshift, 32 bits
      const j = i + (x % (a.length - i));
      [a[i], a[j]] = [a[j], a[i]];
    }
    yield a.slice(0, K);
  }
}

export function recover(all, name) {
  if (all.length < K) return null;
  for (const pick of thirties(all, parseInt(name.slice(0, 8), 16))) {
    if (new Set(pick.map((p) => p.number)).size !== K) continue;
    const data = rebuild(pick);
    if (sha(data).toString("hex") === name) return data;
  }
  return null;
}

function main(dir, outdir) {
  const works = new Map();
  for (const file of readdirSync(dir).sort()) {
    const path = join(dir, file);
    const f = statSync(path).isFile() && sound(readFileSync(path));
    if (!f) continue;
    if (!works.has(f.name)) works.set(f.name, new Map());
    works.get(f.name).set(f.number + ":" + f.seal, f); // two that claim one number are both kept
  }
  mkdirSync(outdir, { recursive: true });
  let failed = works.size === 0;
  for (const [name, got] of works) {
    const pieces = [...got.values()];
    const data = recover(pieces, name);
    const good = data !== null;
    if (good) writeFileSync(join(outdir, name), data, { flag: "wx" }); // never overwrites
    else failed = true;
    console.log(`${name.slice(0, 12)}  ${got.size} fragments  ${good ? "rebuilt" : pieces.length < K ? "not enough" : "the name does not match"}`);
  }
  return failed ? 1 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv.length !== 4) console.error("node reader.mjs DIR OUTDIR");
  process.exitCode = process.argv.length === 4 ? main(process.argv[2], process.argv[3]) : 2;
}
