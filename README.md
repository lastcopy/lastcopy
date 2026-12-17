# Last Copy

> **This is part of a novel.** *The Index of Missing Things* is fiction, and so are the people in this history, the library called Alexandria, and everything said to have happened to it. **The code is real.** It works, it has tests, and you can use it. There is no network to join, and nobody here will ever ask you for storage, money or files.

Last Copy turns a file into a hundred fragments, any thirty of which give it back.

It needs Python 3.9 or newer and nothing else.

<!-- use -->
## Try it

```
python3 -m lastcopy split book.txt fragments
python3 -m lastcopy join fragments copy.txt
```

Delete any seventy files from `fragments` before the second line.

## Durability

If one custodian in five vanished on the same day, the chance of losing a given work would be less than one in 10^27.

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
