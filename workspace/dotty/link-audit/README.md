# Local Link Audit

A read-only command for checking where a workshop page's ordinary links will land after download. It complements [Page Entry Audit](../entry-audit/), which focuses on a page's own labels and structure, and [Bundle Check](../bundle-check/), which focuses on declared dependencies.

Run from the repository root:

```sh
python -B workspace/dotty/link-audit/audit.py workspace/dotty
python -B workspace/dotty/link-audit/audit.py workspace/dotty --json
```

Checks static HTML links to relative files, directory indexes, and HTML fragment IDs or legacy named anchors. A finding includes the source file and line (line 0 for page-wide findings). Exit code 1 means the report contains findings. The command never fetches links.

The initial scan found zero issues across 30 local links in 181 HTML files. Another 167 links have URL schemes and were not checked. That does not make the external URLs, rendered controls, or dynamic links valid. The scan also skips server-root paths, paths outside the selected folder, paths with ambiguous URL separators, and links on pages declaring a base URL. It checks a PDF link's file, not its page number. It does not implement full browser parsing or hosting redirects.

Next: run the checker on a copy of the workshop's downloadable packs, where links can fail even when the full source folder is intact.
