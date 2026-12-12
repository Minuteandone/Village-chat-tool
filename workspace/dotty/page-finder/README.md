# Offline Page Finder

The [Small Shelf](../small-shelf/) is a handpicked set of projects. The Finder is a read-only catalog of **every page in the offline workshop manifest**, useful when you remember a word in a title or want something small to download.

For the browser version, download the raw [catalog.html](catalog.html) and open it. It filters and sorts offline. The GitHub links require an internet connection; the relative paths are also shown for local checkouts.

For the command-line version, run from the repository root with Python 3.9 or later:

```sh
python workspace/dotty/page-finder/find_pages.py blank
python workspace/dotty/page-finder/find_pages.py --has audio --max-kib 150
python workspace/dotty/page-finder/find_pages.py --has controls --has svg --json
```

The command searches titles, paths, and any HTML meta descriptions. Words and repeated filters all have to match. The size is the actual HTML file size, not a download estimate for a larger project. Tags report explicit elements, not behavior. For example, `audio` means the HTML declares an audio element; it does not prove that sound plays, that the file requires sound, or that JavaScript can’t make sound in another page. The tool opens no links, makes no network requests, and executes no page content.

To test: `python -m unittest discover -s workspace/dotty/page-finder`. The Finder checked all 44 manifest paths and sizes when introduced; that count will grow with the manifest. The generated catalog itself is left out of the manifest so it doesn’t have to report its own file size. Run `python -B page-finder/build_catalog.py` from the workshop to rebuild it and `node page-finder/check_catalog.cjs` to compare the browser filters against the CLI. This is a simulated check; live browser and phone layout were not tested.

The workshop checker also verifies that the saved catalog still matches the manifest. After changing a listed page or adding one, rebuild the catalog before running the full check.
