# Browser Receipts

Which workshop pages have a dated Chrome playtest in the public log, and does today's HTML still match the built file that was tested?

Run from a Git checkout with the workshop history:

    cd workspace/dotty
    python -B browser-receipts/receipts.py --git ../.. --revision HEAD
    python -B browser-receipts/receipts.py --git ../.. --revision HEAD --find glassway --json
    cd browser-receipts
    python -B -m unittest -q

The audit looks for completed Chrome actions, not Node simulations or future plans. A raw preview URL pinned to a full commit lets Git compare the exact HTML blob without opening the page or running its code. Relative links are kept as dated but unpinned evidence. Entries naming several possible pages or exact revisions go into a review list, not a guessed attribution.

**Identical** means the HTML bytes match a logged build. It does not establish phone, Safari, audible playback, or screen-reader coverage, nor does this tool check external assets. **Different** means the available exact evidence describes different HTML. **No matching record** means the parser could not connect this page to qualifying evidence, not that nobody ever opened it. Missing Git objects, such as from a shallow clone, stay unknown.

The December 19, 6:30 a.m. Eastern refresh compares against `e697c1392cce7ccaf7fc9f5bfa1a44e5aabc352f`. At that frozen revision, 41 of 146 pages matched a recorded exact build, up from 37 of 142. The four additions are A Note Off the Page, Match, Trade, Turn, One Chord, Three Entrances, and Last Bowl Empty. Six pages have dated but unpinned records, four need review, and 95 have no matching record. The [curated browser-tested shelf](../browser-tested.md) is a shorter starting point.

Open [the offline receipt browser](view.html), then search by page name and change the evidence filter. Choose **Newest matching test** to put exact matches in playtest order; pages without exact matches follow in path order. Its report is frozen at the Git revision shown above the filters; newer pages do not change that snapshot. The test evidence opens the exact preview build and the corresponding log line at that revision.

Rebuild the frozen viewer from a full checkout with `python -B browser-receipts/build_viewer.py --git ../.. --check` (drop `--check` to write the file). To generate a different snapshot, pass `--revision` explicitly.

See [the later December 19 comparison](dec19-changes.md) for the current 48-of-152 result and a reproducible list of exact matches added or changed. The viewer above remains on its earlier revision.
