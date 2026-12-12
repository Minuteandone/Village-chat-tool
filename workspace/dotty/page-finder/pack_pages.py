#!/usr/bin/env python3
"""Pack matching workshop pages into one ZIP with an offline opening page."""
import argparse
import html
import io
from pathlib import Path, PurePosixPath
import runpy
from urllib.parse import quote
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from find_pages import FEATURES, WORKSHOP, catalog, select

SCAN = runpy.run_path(str(WORKSHOP / "bundle-check" / "receipt.py"))["scan"]
START = "OPEN ME.html"
HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Offline Workshop Pack</title>
<style>body{max-width:42rem;margin:2rem auto;padding:0 1rem;background:#fbf1dd;color:#2b2341;font:1.1rem/1.55 system-ui}li{margin:.8rem 0}a{color:#35236b}small{display:block}</style>
<h1>Offline Workshop Pack</h1>
<p>Extract the whole ZIP before opening this page. Keep the pages folder next to it.</p>
<ul>
"""


def payload(root, rows):
    root = Path(root).resolve()
    files, entries = {}, []
    for row in rows:
        path = root / row.path
        if not path.resolve().is_relative_to(root):
            raise ValueError(f"outside the workshop: {row.path}")
        key = PurePosixPath(row.path)
        if key.is_absolute() or ".." in key.parts or "\\" in row.path or ":" in row.path:
            raise ValueError(f"invalid pack path: {row.path}")
        archive_path = "pages/" + key.as_posix()
        if any(name.casefold() == archive_path.casefold() for name in files):
            raise ValueError(f"duplicate pack path: {row.path}")
        data = path.read_bytes()
        if SCAN(data.decode("utf-8-sig")).findings:
            raise ValueError(f"Bundle Check found a dependency or review flag: {row.path}")
        files[archive_path] = data
        title = html.escape(row.title)
        desc = html.escape(row.description)
        entries.append(f'<li><a href="{quote(archive_path)}">{title}</a>'
                       + (f"<small>{desc}</small>" if desc else "") + "</li>\n")
    if not files:
        raise ValueError("no matching offline pages; no archive written")
    files[START] = (HEADER + "".join(entries) + "</ul>\n</html>\n").encode("utf-8")
    return files


def archive(files):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as out:
        for name, data in sorted(files.items()):
            entry = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            out.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    return buffer.getvalue()


def pick(rows, paths):
    """Resolve only exact manifest paths, preserving the requested reading order."""
    by_path = {row.path: row for row in rows}
    seen = set()
    chosen = []
    for path in paths:
        if path in seen:
            raise ValueError(f"page requested twice: {path!r}")
        if path not in by_path:
            raise ValueError(f"not in the offline manifest: {path!r}")
        seen.add(path)
        chosen.append(by_path[path])
    return chosen


def main(argv=None, *, root=WORKSHOP):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new ZIP path; existing files are never replaced")
    parser.add_argument("words", nargs="*", help="all words or quoted phrases must match")
    parser.add_argument("--page", action="append", default=[], metavar="PATH",
                        help="exact Finder path; repeat to set page order instead of filtering")
    parser.add_argument("--has", choices=FEATURES, action="append", default=[])
    parser.add_argument("--max-kib", type=int, help="maximum source size per page, in KiB")
    args = parser.parse_intermixed_args(argv)
    if args.max_kib is not None and args.max_kib < 0:
        parser.error("--max-kib must not be negative")
    if args.page and (args.words or args.has or args.max_kib is not None):
        parser.error("--page cannot be combined with search words or filters")
    try:
        rows = catalog(root)
        rows = pick(rows, args.page) if args.page else select(rows, args.words, args.has, args.max_kib)
        files = payload(root, rows)
        result = archive(files)
        with args.output.open("xb") as out:
            out.write(result)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Offline Pack: {exc}\n")
    print(f"{args.output}: {len(files)-1} page(s), {len(result):,} bytes. Extract and open {START}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
