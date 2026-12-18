# Last Copy

> **This is part of a novel.** *The Index of Missing Things* is fiction, and so are the people in this history, the library called Alexandria, and everything said to have happened to it. **The code is real.** It works, it has tests, and you can use it. There is no network to join, and nobody here will ever ask you for storage, money or files.

Last Copy turns a file into a hundred fragments, any thirty of which give it back.

It needs Python 3.9 or newer and nothing else.

## Try it

Open a terminal in this folder, the one with `README.md` in it.

**1. Split a file.** Any file will do. This uses `README.md`, because you already have it.

```
python3 -m lastcopy split README.md fragments
```

It makes a new folder here called `fragments`, with a hundred files in it, `001.fragment` to `100.fragment`. `README.md` is not touched. It also prints a fingerprint, which is sixty-four letters and digits.

**2. Destroy most of them.** Delete any seventy of the hundred files, by hand or like this, which removes numbers 30 to 99:

```
rm fragments/0[3-9]*
```

**3. Rebuild the file from the thirty that are left.**

```
python3 -m lastcopy join fragments copy.md
```

It writes a new file, `copy.md`, and prints a fingerprint again.

**4. Compare.** If the two fingerprints are the same, `copy.md` is `README.md`, to the last byte. Open them both and look, or ask the computer, which says nothing when two files are identical:

```
cmp README.md copy.md
```

On Windows, type `python` for `python3`, delete the files in Explorer, and use `fc` for `cmp`.

## A whole library on one computer

Folders stand in for the people who keep fragments. Nothing leaves your machine.

```
python3 -m lastcopy.library new shelf
python3 -m lastcopy.library add shelf README.md LICENSE booklet/booklet.pdf
python3 -m lastcopy.library find shelf booklet
```

`new` makes a folder called `shelf`, with 150 keepers in `shelf/keepers`, a catalogue and a roll. `add` takes any files, of any kind, and gives each book's hundred fragments to a hundred keepers chosen by lot. The same file added twice is kept once. It is slow: about five seconds for a megabyte.

Now delete half of the folders in `shelf/keepers`, any half, and ask what is left:

```
python3 -m lastcopy.library count shelf
python3 -m lastcopy.library get shelf booklet copy.pdf
```

Every book should still be safe, with about fifty fragments each, and `copy.pdf` is the booklet. Delete half of what remains and count again. Most of the books will be lost, and it will say so.

`shelf/CATALOGUE.txt` is plain text, and a reader needs only that and `shelf/ROLL.txt` to work out which keeper to ask for which fragment.

### Who says so

`new` prints a key, which is sixty-four letters and digits. Each time books are added, the catalogue is signed as a new edition, and nothing is read from a catalogue that the key did not sign. Change a title in `shelf/CATALOGUE.txt` by hand, and then try `find`. It will refuse.

```
python3 -m lastcopy.library check shelf
python3 -m lastcopy.library check shelf THE-KEY-YOU-WROTE-DOWN
```

The first only shows that the folder agrees with itself. A forger can replace everything in it, key included, so the second is the one that counts.

The signatures are made of fingerprints and nothing else: Lamport's one-time signatures (1979) under a Merkle tree (1979). They are large, 16,708 bytes, and a key signs 1,024 editions and then stops. The secret is in `shelf/librarian`. Delete that folder, and the library can still be read, but nothing can be added. LMS (RFC 8554) and XMSS (RFC 8391) are the same idea done by professionals, and anything real should use one of those. Ours is here because it can be explained on five pages of the booklet, Part 12, and checked by hand.

## Check a quotation

```
python3 -m lastcopy.citecheck fragments quotes.txt
```

Rebuilds the work from the folder `fragments` and looks for each line of `quotes.txt` in it. **By default it then adds one missing fragment to that same folder**, says so, and writes nowhere else. `--leave-nothing` turns this off.

## No algebra

For text, do this instead. Make two, and keep them in different buildings.

```
python3 -m lastcopy.satchel pack satchel-one *.txt
python3 -m lastcopy.satchel check satchel-one satchel-two
```

## When this program is gone

[The booklet](booklet/booklet.pdf) explains how to read the fragments with nothing but paper and patience, and how to write this program again. To rebuild it after a change: `python3 booklet/build.py`.

## Durability

We do not give a figure. We keep [a list of things that would kill us](docs/what-would-kill-us.md).

## Tests

```
python3 -m unittest discover -s tests
```

## The history

[`merge-requests/`](merge-requests/) holds the arguments. Each request is a real branch and a real merge, and the tests pass at every one. Who is who: [CHARACTERS.md](CHARACTERS.md).

Git's dates are true. The first twelve requests were written for the novel and committed together, so they share a date. Story time is the `Season:` line in each commit, and a season is half a year.

## Taking part

You can. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licences

Code: [MIT](LICENSE). Booklet: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The novel itself is not here, and all rights in it are reserved.
