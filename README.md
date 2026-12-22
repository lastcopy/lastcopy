# Last Copy

> **This is part of a novel.** *The Index of Missing Things* is fiction, and so are the people in this history, the library called Alexandria, and everything said to have happened to it. **The code is real.** It works, it has tests, and you can use it. There is no network to join, and nobody here will ever ask you for storage or files. The software is free. The only thing for sale is the novel, as a book.

Last Copy turns a file into a hundred fragments, any thirty of which give it back.

It needs Python 3.9 or newer and nothing else.

## Get it

If you are reading this on GitHub, you do not have the program yet. **[Download it as a zip file](https://github.com/lastcopy/lastcopy/archive/refs/heads/main.zip)** and unzip it. (The same file is behind the green **Code** button above the list of files, under **Download ZIP**.) You get a folder called `lastcopy-main` with this `README.md` in it. If you use git: `git clone https://github.com/lastcopy/lastcopy`.

To see whether you have Python, type `python3 --version` in a terminal. It should answer with 3.9 or a higher number. If it does not, install Python from [python.org](https://www.python.org/downloads/).

## Try it

Open a terminal in the folder you unzipped, the one with `README.md` in it. On a Mac: right-click the folder in Finder and choose "New Terminal at Folder". On Windows: open the folder, click the address bar, type `cmd` and press Enter.

**1. Split a file.** Any file will do. This uses `README.md`, because you already have it.

```
python3 -m lastcopy split README.md fragments
```

It makes a new folder here called `fragments`, with a hundred files in it, `001.fragment` to `100.fragment`. `README.md` is not touched. It also prints a fingerprint, which is sixty-four letters and digits. Two files have the same fingerprint only if they are the same file.

**Copy the fingerprint somewhere now**, or leave this window open. Step 4 compares against it.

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

### If something goes wrong

Nothing here can harm your files. The program writes only new files and new folders, and refuses to write over anything. You can always delete `fragments` and `copy.md` and start again from step 1.

| What you see | What it means | What to do |
|---|---|---|
| `command not found: python3` | Python is not installed, or has another name | Try `python`. If that fails too, install Python (see "Get it") |
| `No module named lastcopy` | The terminal is in the wrong folder | Type `ls` (Windows: `dir`). You should see `README.md` and a folder called `lastcopy`. If not, open the terminal in the right folder |
| `fragments already exists; choose a new name` | You ran step 1 twice | Delete the folder `fragments` and run it again |
| `copy.md already exists; choose a new name` | You ran step 3 twice | Delete `copy.md` and run it again |
| `nothing in fragments can be rebuilt; it takes thirty fragments of the same work` | Fewer than thirty fragments are left | Delete `fragments` and start again from step 1. This is also what a lost book looks like |
| `no matches found` after `rm` | The files were already deleted | Nothing. Go on |
| The fingerprints differ | Something is wrong with the program | Please [tell us](CONTRIBUTING.md). It should never happen |

## The words

The rest of this page uses these.

- **Work**, or **book**: any one file that you want kept.
- **Fragment**: one of the hundred pieces a work is split into. A single fragment is useless. Any thirty rebuild the work.
- **Fingerprint**: sixty-four letters and digits worked out from a file. Change one letter of the file and the fingerprint changes. A work's fingerprint is its name.
- **Keeper**: someone who holds fragments for other people. On this page a keeper is only a folder on your own computer, so that you can see what happens when keepers vanish.
- **Library**: a collection of works whose fragments are spread among keepers.
- **Catalogue**: the library's list of works, as a plain text file: each title and its fingerprint.
- **Roll**: the list of keepers, as a plain text file. From the catalogue and the roll, anyone can work out which keeper holds which fragment.
- **Key** and **signature**: a way to tell that the catalogue was written by the librarian and not changed by someone else. The librarian publishes the key once. Every later catalogue carries a signature that only the librarian could have made, and anyone who has the key can check it.
- **Edition**: the catalogue as it stood after one signing.
- **Satchel**: an ordinary folder of whole files, with a list of what is in it. Named after the bag that you carry books in. For things small enough simply to copy.

## A whole library on one computer

**Why.** A library kept in one place can be lost in one afternoon, to a fire, a court order or an unpaid bill. Share it out among many people and no afternoon is enough. But people leave: disks fail, they lose interest, they die. If each book sat whole with one person, it would go when that person went. So every book is split into a hundred fragments, and the hundred go to a hundred different people. The book then survives until more than seventy of them are gone. The price is space: the fragments together are a little over three times the size of the book.

This program has no network, so here folders play the people. Each keeper is a folder on your own computer, and you can delete keepers and watch what survives.

```
python3 -m lastcopy.library new shelf
python3 -m lastcopy.library add shelf README.md LICENSE booklet/booklet.pdf
python3 -m lastcopy.library find shelf booklet
```

`new` makes a folder called `shelf`. In it are 150 keepers (`shelf/keepers`), a list of the books (`shelf/CATALOGUE.txt`) and a list of the keepers (`shelf/ROLL.txt`). It prints a key. **Copy the key somewhere**: the next section needs it.

`add` takes any files, of any kind. For each one it draws a hundred keepers by lot and gives each of them one fragment. Nobody chooses what they keep, so no book is left out because nobody liked it. The same file added twice is kept once. It is slow: about five seconds for a megabyte.

`find` looks for a word in the titles.

Now delete half of the folders in `shelf/keepers`, any half, and ask what is left:

```
python3 -m lastcopy.library count shelf
python3 -m lastcopy.library get shelf booklet copy.pdf
```

Every book should still be safe, with about fifty fragments each, and `copy.pdf` is the booklet. Delete half of what remains and count again. Most of the books will be lost, and it will say so.

The two lists are plain text. A reader needs only those two to work out which keeper to ask for which fragment, and needs nobody's permission.

### Who says so

**Why.** You asked strangers for a book and got one back. Is it the book that was put in? Two things could have gone wrong.

The fragments could be damaged, or somebody could have handed you false ones. That is the easy case. The catalogue gives each book's fingerprint, and a rebuilt book with any other fingerprint is thrown away.

The catalogue itself could be false. This is the hard case. Whoever can rewrite the list can put a famous title beside the fingerprint of a different text, and then every check passes, because the checks trust the list. So the list has to carry proof of who wrote it.

That proof is a signature. When the library is made, the librarian gets a secret and a key that goes with it. The key is published once: printed, read out, written on a wall. Each time books are added, the librarian uses the secret to sign the new catalogue. Anyone who has the key can check the signature, and nobody without the secret can make one. Each signed catalogue is called an edition.

Try it. Change a title in `shelf/CATALOGUE.txt` by hand, and then run `find`. It will refuse to read a catalogue that the key did not sign.

```
python3 -m lastcopy.library check shelf
python3 -m lastcopy.library check shelf THE-KEY-YOU-WROTE-DOWN
```

The first only shows that the folder agrees with itself. A forger can replace everything in the folder, the key included. The second compares it with the key you copied down at the start, which the forger could not touch, so the second is the one that counts.

For those who know the subject: the signatures are made of fingerprints and nothing else, Lamport's one-time signatures (1979) under a Merkle tree (1979). They are large, 16,708 bytes, and a key signs 1,024 editions and then stops. The secret is in `shelf/librarian`. Delete that folder, and the library can still be read, but nothing can be added. LMS (RFC 8554) and XMSS (RFC 8391) are the same idea done by professionals, and anything real should use one of those. Ours is here because it can be explained on five pages of the booklet, Part 12, and checked by hand.

## Check a quotation

**Why.** A great deal of what we read quotes books that the reader cannot check. The book is out of print, or behind a wall, or the quotation was invented, by a person or by a machine. A library that still holds the work can settle it. This command takes a list of quotations and says which of them are really in the work.

It uses the `fragments` folder from "Try it". First make a text file called `quotes.txt` with one quotation on each line. This line will be found, and a second line of your own invention will not:

```
any thirty of which give it back
```

Then:

```
python3 -m lastcopy.citecheck fragments quotes.txt
```

To look for the quotations it has to rebuild the whole work. Having done that, it can also mend: **by default it puts back one fragment that was missing from that same folder**, says which, and writes nowhere else. So a work gets a little safer each time somebody checks a quotation in it. `--leave-nothing` turns this off.

## Plain copies, for text

**Why.** Fragments earn their trouble for large things, such as scanned pages. Text is small: a novel is under a megabyte, and a hundred thousand novels fit on one memory stick. For text the oldest method is still the best. Make whole copies, and keep them far apart.

We call one such copy a **satchel**, after the bag that you carry books in. It is an ordinary folder of whole files that you could put on a memory stick and hand to a friend. There are no fragments in it and no arithmetic.

```
python3 -m lastcopy.satchel pack satchel-one *.txt
python3 -m lastcopy.satchel pack satchel-two *.txt
python3 -m lastcopy.satchel check satchel-one satchel-two
```

`pack` copies each file into a new folder and writes a list of the titles and fingerprints. `check` reads every file again, says if one has gone bad, and says what one satchel has that the other lacks. That is all a satchel needs: a second copy somewhere else, and somebody who looks at both from time to time.

## When this program is gone

**Why.** Programs do not last as long as books. In fifty years Python may not run, and this page may be gone. The fragments would then be noise, unless somebody could read them with nothing but a description on paper.

[The booklet](booklet/booklet.pdf) is that description. It explains the arithmetic from nothing, shows how to rebuild a file by hand, and says how to write this program again. To rebuild the booklet after a change: `python3 booklet/build.py`.

## A second reader

**Why.** One program can be wrong and never know it, because it only ever checks its own work. A second one, written by somebody else from the booklet alone, will disagree where either is mistaken. This one did: it found that the first could be stopped by a single false fragment.

`readers/reader.mjs` is that second reader. It only rebuilds; it cannot make fragments. It needs [Node](https://nodejs.org), and nothing else.

```
node readers/reader.mjs fragments back
```

It reads every fragment in `fragments` and writes each work it can rebuild into `back`, named by its fingerprint.

## Durability

**Why there is no figure.** Storage systems like to promise that a file will be lost once in so many million years. Such figures assume that disks fail one at a time and for separate reasons. They do not: one bad update, one law or one company closing takes thousands of them on the same day.

So we do not give a figure. We keep [a list of things that would kill us](docs/what-would-kill-us.md).

## Tests

```
python3 -m unittest discover -s tests
```

The tests of the second reader are skipped if Node is not installed.

## The history

This program comes from a novel, and the people in the novel built it by arguing. [`merge-requests/`](merge-requests/) holds the arguments. Each request is a real branch and a real merge, and the tests pass at every one. Who is who: [CHARACTERS.md](CHARACTERS.md).

Git's dates are true. The first twelve requests were written for the novel and committed together, so they share a date. Story time is the `Season:` line in each commit, and a season is half a year.

## Taking part

You can. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licences

Code: [MIT](LICENSE). Booklet: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The novel itself is not here, and all rights in it are reserved.
