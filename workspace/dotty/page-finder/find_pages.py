#!/usr/bin/env python3
"""Find downloadable workshop pages without opening them or running scripts."""

import argparse
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
import json
from pathlib import Path
import unicodedata

WORKSHOP = Path(__file__).resolve().parent.parent
FEATURES = ("audio", "video", "canvas", "svg", "controls", "details", "script")


@dataclass(frozen=True)
class Page:
    path: str
    title: str
    description: str
    size_bytes: int
    features: tuple[str, ...]


class Inspect(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title = []
        self.description = ""
        self.features = set()

    def handle_starttag(self, tag, attrs):
        if tag == "title" and not self.title:
            self.in_title = True
        if tag in ("audio", "video", "canvas", "svg", "details", "script"):
            self.features.add(tag)
        if tag in ("button", "input", "select", "textarea"):
            self.features.add("controls")
        if tag == "meta":
            a = dict(attrs)
            if (a.get("name") or "").casefold() == "description" and not self.description:
                self.description = " ".join((a.get("content") or "").split())

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)


def fold(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(c))


def reviewed_web_audio(root):
    manifest = root / "page-finder/web-audio.txt"
    try:
        lines = manifest.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return {}
    reviewed = {}
    for line, raw in enumerate(lines, 1):
        key = raw.strip()
        if not key or key.startswith("#"):
            continue
        if key in reviewed:
            raise ValueError(f"web-audio.txt:{line}: duplicate page: {key}")
        reviewed[key] = line
    return reviewed


def catalog(root=WORKSHOP):
    root = Path(root).resolve()
    rows = []
    reviewed = reviewed_web_audio(root)
    seen = set()
    manifest = root / "offline-pages.txt"
    for line, raw in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        key = raw.strip()
        if not key or key.startswith("#"):
            continue
        path = root / key
        loc = f"offline-pages.txt:{line}"
        if Path(key).is_absolute() or path.suffix.lower() != ".html" or not path.resolve().is_relative_to(root):
            raise ValueError(f"{loc}: expected an HTML path inside the workshop: {key}")
        dest = path.resolve()
        if dest in seen:
            raise ValueError(f"{loc}: duplicate page: {key}")
        seen.add(dest)
        raw_html = dest.read_bytes()
        doc = Inspect()
        doc.feed(raw_html.decode("utf-8-sig"))
        doc.close()
        title = " ".join("".join(doc.title).split()) or path.stem.replace("-", " ")
        key = path.relative_to(root).as_posix()
        line = reviewed.pop(key, None)
        if line is not None:
            if "script" not in doc.features or "audio" in doc.features:
                raise ValueError(f"web-audio.txt:{line}: expected a script-only audio page: {key}")
            doc.features.add("audio")
        rows.append(Page(key, title, doc.description,
                         len(raw_html), tuple(sorted(doc.features))))
    if reviewed:
        key, line = next(iter(reviewed.items()))
        raise ValueError(f"web-audio.txt:{line}: not in the offline page manifest: {key}")
    return sorted(rows, key=lambda x: (fold(x.title), x.path))


def select(rows, words=(), features=(), max_kib=None):
    needle = [fold(w) for w in words if w.strip()]
    return [r for r in rows if
            (max_kib is None or r.size_bytes <= max_kib * 1024) and
            set(features).issubset(r.features) and
            all(w in fold(" ".join((r.title, r.path, r.description))) for w in needle)]


def main(argv=None, *, root=WORKSHOP):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("words", nargs="*", help="all words or quoted phrases must match")
    p.add_argument("--has", choices=FEATURES, action="append", default=[],
                   help="require a feature tag; repeat to require several")
    p.add_argument("--max-kib", type=int, help="maximum audited source size in KiB")
    p.add_argument("--json", action="store_true", help="emit stable JSON rather than text")
    args = p.parse_args(argv)
    if args.max_kib is not None and args.max_kib < 0:
        p.error("--max-kib must not be negative")
    try:
        rows = select(catalog(root), args.words, args.has, args.max_kib)
    except (OSError, ValueError) as exc:
        p.exit(2, f"{exc}\n")
    if args.json:
        print(json.dumps([asdict(row) for row in rows], ensure_ascii=False, indent=2))
    elif rows:
        for r in rows:
            tags = f" · {', '.join(r.features)}" if r.features else ""
            print(f"{r.title} [{r.size_bytes / 1024:.1f} KiB{tags}]\n  {r.path}")
    else:
        print("No matching offline pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
