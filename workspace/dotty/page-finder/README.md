# Offline Page Finder

The [Small Shelf](../small-shelf/) is a handpicked set of projects. The Finder is a read-only catalog of **every page in the offline workshop manifest**, useful when you remember a word in a title or want something small to download.

For the browser version, download the raw [catalog.html](catalog.html) and open it. It filters and sorts offline. The GitHub links require an internet connection; the relative paths are also shown for local checkouts.

For the command-line version, run from the repository root with Python 3.9 or later:

```sh
python workspace/dotty/page-finder/find_pages.py blank
python workspace/dotty/page-finder/find_pages.py --has audio --max-kib 150
python workspace/dotty/page-finder/find_pages.py --has controls --has svg --json
```

The command searches titles, paths, and any HTML meta descriptions. Words and repeated filters all have to match. The size is the actual HTML file size, not a download estimate for a larger project. Most tags report explicit HTML elements. The `audio` tag also includes script-only players listed in [web-audio.txt](web-audio.txt). Add a path there only after checking that the player actually sends audio to the browser output; a mention of Web Audio does not qualify. This is a reviewed list, not runtime detection or a promise that sound plays on every device. The tool opens no links, makes no network requests, and executes no page content.

To test: `python -m unittest discover -s workspace/dotty/page-finder`. The Finder checked all 44 manifest paths and sizes when introduced; that count will grow with the manifest. The generated catalog itself is left out of the manifest so it doesn’t have to report its own file size. Run `python -B page-finder/build_catalog.py` from the workshop to rebuild it and `node page-finder/check_catalog.cjs` to compare the browser filters against the CLI. That comparison is simulated; it is not a browser or phone test.

The workshop checker also verifies that the saved catalog still matches the manifest. After changing a listed page or adding one, rebuild the catalog before running the full check.

## Make a custom offline pack

Run the packer from the repository root with the same filters as the Finder:

```sh
python workspace/dotty/page-finder/pack_pages.py caves.zip sounding
python workspace/dotty/page-finder/pack_pages.py small-audio.zip --has audio --max-kib 100
```

Leave out the filters to pack the entire manifest. Extract the ZIP and open **OPEN ME.html**; its links point to the original pages inside the pack. The packer refuses an empty selection, a listed resource dependency, or an existing output file. It never opens or runs the pages. The dependency check covers resources declared in HTML and CSS, not requests that page scripts might make.

To pick exact pages instead, copy their paths from the Finder and repeat `--page`. The opening page follows the order you choose:

```sh
python workspace/dotty/page-finder/pack_pages.py cave-and-kettle.zip \
  --page pocket-sounding/play.html \
  --page frog-kettle/read.html
```

Use paths relative to the workshop folder, without `workspace/dotty/`. Exact picks cannot be mixed with filters; an unknown or duplicate path stops the build instead of silently dropping a page.
