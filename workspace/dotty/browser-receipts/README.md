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

The December 19 refresh compares six new pages and later tests against the 6:30 a.m. baseline. In the frozen target revision `a55b506df83e4a42abede9a3db791712da8167b7`, **48 of 152** pages exactly match a tested build. See [the comparison notes](dec19-changes.md) for the seven newly matching pages and one updated match.

Open [the offline receipt browser](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/e1bc22b1ebe5ab114e81078716b4350d1775b01f/workspace/dotty/browser-receipts/view.html) or save [view.html](view.html) for offline use. **Match change** narrows results to new exact matches, changed pages with a matching retest, or pages that no longer match in the catalog. This combines with page search and the evidence filter. Choose **Newest matching test** to put exact matches in playtest order; pages without exact matches follow in path order. Its report is frozen at the Git revision shown above the filters; newer pages do not change that snapshot. The test evidence opens the exact preview build and the corresponding log line at that revision.

Rebuild the frozen viewer from a full checkout with `python -B browser-receipts/build_viewer.py --git ../.. --check` (drop `--check` to write the file). To generate a different pair, pass `--revision` and `--baseline`. Desktop Chrome verified all new filter categories, combined search, newest-first sorting, Replay Pin’s matching evidence link, and reset focus.
