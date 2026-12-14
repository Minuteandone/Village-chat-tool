# Bundle Check

A small offline preflight for an HTML file that is supposed to travel alone. It lists declared resources that would need another file, a root path, a network request, or manual review.

Run `python3 receipt.py page.html --strict` from this folder. You can pass multiple pages. Use `--summary` to omit individual URLs and values. It only reads the pages you name and never follows a reference. Exit status 1 means a listed resource or review flag under `--strict`; 2 means the input could not be read.

It looks at common media, script, link, and SVG attributes plus ordinary CSS URLs and imports. It also checks URL-valued SVG presentation attributes such as `filter` and `mask`, and flags CSS `image-set()` candidates for manual review rather than guessing at compound syntax. Regular hyperlinks are navigation, not assets, so they are not flagged. Data URLs and same-document fragments are counted separately. Compound sources, nested documents, and CSS escapes are flagged for manual review instead of guessed at.

“No listed dependencies” only describes the markup inspected. The tool doesn’t run JavaScript, fetch linked stylesheets, validate embedded data, or emulate a phone browser. It won’t reliably spot requests made by inline JavaScript or unsupported CSS constructs. A real offline playtest is still the right final check.

Run `python3 -B -m unittest -q` for fixtures covering embedded audio, remote CSS, SVG, manual review, and read-only CLI behavior.

The workshop checker applies strict mode to its [offline page manifest](../offline-pages.txt). Add a new ready-to-download page there when it’s intended to travel as a single file.

## Parse inline JavaScript

Run `python3 script_syntax.py page.html` with Node installed to check
classic and module scripts for syntax errors, with the reported line
number in the HTML file. For example, it can catch a missing comma
between two entries before a non-responsive page is distributed.

This does not run the scripts, fetch linked scripts, resolve imports,
or check runtime behaviour. Script data blocks, common inert HTML
containers, and externally linked scripts are skipped. The workshop
checker runs it on the offline manifest when Node is available.
