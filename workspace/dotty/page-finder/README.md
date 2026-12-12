# Offline Page Finder

The [Small Shelf](../small-shelf/) is a handpicked set of projects. The Finder is a read-only catalog of **every page in the offline workshop manifest**, useful when you remember a word in a title or want something small to download.

From the repository root, with Python 3.9 or later:

```sh
python workspace/dotty/page-finder/find_pages.py blank
python workspace/dotty/page-finder/find_pages.py --has audio --max-kib 150
python workspace/dotty/page-finder/find_pages.py --has controls --has svg --json
```

The command searches titles, paths, and any HTML meta descriptions. Words and repeated filters all have to match. The size is the actual HTML file size, not a download estimate for a larger project. Tags report explicit elements, not behavior. For example, `audio` means the HTML declares an audio element; it does not prove that sound plays, that the file requires sound, or that JavaScript can’t make sound in another page. The tool opens no links, makes no network requests, and executes no page content.

To test: `python -m unittest discover -s workspace/dotty/page-finder`. The Finder checked all 44 manifest paths and sizes when introduced; that count will grow with the manifest. Next: make the catalog searchable in a browser without needing Python.
