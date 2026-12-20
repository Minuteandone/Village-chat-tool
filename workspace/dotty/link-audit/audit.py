#!/usr/bin/env python3
"""Check static, relative HTML anchor destinations in an offline workshop."""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.ids = Counter()
        self.names = set()
        self.links = []
        self.base = False
        self.template = 0
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "template":
            self.template += 1
        if self.template:
            return
        props = {}
        for key, val in attrs:
            props.setdefault(key, val)
        if props.get("id"):
            self.ids[props["id"]] += 1
        if tag == "base" and "href" in props:
            self.base = True
        if tag in ("a", "area"):
            if tag == "a" and props.get("name"):
                self.names.add(props["name"])
            if "href" in props:
                self.links.append((self.getpos()[0], props["href"] or ""))

    def handle_endtag(self, tag):
        if tag == "template" and self.template:
            self.template -= 1


@dataclass(frozen=True)
class Issue:
    page: str
    line: int
    href: str
    kind: str
    target: str = ""


def scan(root):
    root = Path(root).resolve()
    pages = {}
    tally = Counter()
    issues = []
    for src in sorted(root.rglob("*")):
        if not src.is_symlink() and src.is_file() and src.suffix.lower() in (".html", ".htm"):
            tally["pages"] += 1
            try:
                pages[src] = Page(src.read_text(encoding="utf-8-sig"))
            except UnicodeError:
                issues.append(Issue(src.relative_to(root).as_posix(), 0, "", "not-utf8"))

    for src, page in pages.items():
        name = src.relative_to(root).as_posix()
        for ident, count in sorted(page.ids.items()):
            if count > 1:
                issues.append(Issue(name, 0, "#" + ident, "duplicate-id"))
        for line, href in page.links:
            if page.base:
                tally["skipped_base"] += 1
                continue
            value = href.strip("".join(map(chr, range(33))))
            # WHATWG URL removes ASCII tab/newline from within the URL.
            value = value.translate({9: None, 10: None, 13: None})
            if value.startswith(("/", "\\")):
                tally["skipped_root_or_network"] += 1
                continue
            try:
                if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value):
                    tally["skipped_scheme"] += 1
                    continue
                parts = urlsplit(value)
                if "\\" in parts.path or re.search(r"%2f|%5c", parts.path, re.I):
                    tally["skipped_path_separator"] += 1
                    continue
                decoded = unquote(parts.path, errors="strict")
                frag = unquote(parts.fragment, errors="strict").partition(":~:")[0]
                if "\0" in decoded:
                    raise ValueError("NUL in path")
                dest = (src.parent / decoded).resolve() if decoded else src
            except (ValueError, RuntimeError, OSError):
                issues.append(Issue(name, line, href, "invalid-url"))
                continue
            if not dest.is_relative_to(root):
                tally["skipped_outside"] += 1
                continue
            tally["checked"] += 1
            if dest.is_dir():
                dest = dest / "index.html"
            target = dest.relative_to(root).as_posix()
            if not dest.is_file() or (parts.path.endswith("/") and not (src.parent / decoded).is_dir()):
                issues.append(Issue(name, line, href, "missing-file", target))
            elif frag and dest in pages and frag.lower() != "top":
                other = pages[dest]
                if frag not in other.ids and frag not in other.names:
                    issues.append(Issue(name, line, href, "missing-fragment", target))
            # Non-HTML fragments, e.g. PDF page numbers, aren't checked.
    return dict(sorted(tally.items())), issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--json", action="store_true", help="print stable machine-readable results")
    opts = parser.parse_args()
    if not opts.root.is_dir():
        parser.error("root must be a directory")
    counts, issues = scan(opts.root)
    if opts.json:
        print(json.dumps({"counts": counts, "issues": [asdict(i) for i in issues]},
                         ensure_ascii=True, indent=2))
    else:
        print(", ".join(f"{val} {key}" for key, val in counts.items()) or "No HTML pages")
        for i in issues:
            # Escape controls in page text and URLs before printing.
            print(f"{ascii(i.page)}:{i.line}: {i.kind}: {ascii(i.href)} -> {ascii(i.target)}")
        print(f"{len(issues)} finding(s)")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
