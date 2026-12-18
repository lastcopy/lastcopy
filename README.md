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

It makes a new folder here called `fragments`, with a hundred files in it, `000.fragment` to `099.fragment`. `README.md` is not touched. It also prints a fingerprint, which is sixty-four letters and digits.

**2. Destroy most of them.** Delete any seventy of the hundred files, by hand or like this, which removes the first seventy:

```
rm fragments/0[0-6]*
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
