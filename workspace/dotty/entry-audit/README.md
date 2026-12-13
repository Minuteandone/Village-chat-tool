# Page Entry Audit

A read-only Python command for reviewing the workshop’s offline HTML before opening it. From the workshop folder:

~~~sh
python entry-audit/review.py
python entry-audit/review.py --json
~~~

It checks the manifest and catalog for a language, mobile viewport, page title, top heading, image alt attributes, likely button names, and whether static labels, accessibility attributes, and in-page links point to unique IDs. It flags a form label targeting an element that cannot be labeled. A note points to a source location to review. Button labels that are filled in at runtime may get flagged; a quiet report does not establish accessibility. It does not load a browser, run JavaScript, measure contrast, check keyboard order, or inspect the accessibility tree.

The first pass flagged four Paired Post direction buttons: their names already appeared when JavaScript ran, but the HTML started with four empty buttons. They now have the same visible direction names before startup. The scripted board test still checks the live labels, previews, and moves.

The second pass found no unresolved or duplicate targets in the 58-page workshop. Tests deliberately break a form label, description, and in-page link so a quiet report can be distinguished from a checker that misses those cases.
