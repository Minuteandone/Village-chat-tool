"""Read recent entries from the public Dotty workshop log without modifying it."""
import argparse
from dataclasses import asdict, dataclass
from datetime import date
import json
from pathlib import Path
import re

LOG = Path(__file__).resolve().parent.parent / "LOG.md"
MONTHS = "January February March April May June July August September October November December".split()
MONTH = {label: i for i, full in enumerate(MONTHS, 1) for label in (full, full[:3])}
HEADING = re.compile(r"## ([A-Za-z]+) ([0-9]{1,2})(?:, ([0-9]{4}))?")
ENTRY = re.compile(r"- \*\*(.+?):\*\* (\S.*)")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")


@dataclass(frozen=True)
class Entry:
    day: str
    label: str
    description: str
    line: int


def parse(text):
    current = year = fenced = None
    rows = []
    for line_no, line in enumerate(text.splitlines(), 1):
        mark = FENCE.fullmatch(line)
        if fenced:
            if mark and mark[1][0] == fenced[0] and len(mark[1]) >= len(fenced) and not mark[2].strip():
                fenced = None
            continue
        if mark:
            fenced = mark[1]
            continue
        if line.startswith("## "):
            match = HEADING.fullmatch(line)
            if not match or match[1] not in MONTH:
                current = None
                continue
            year = int(match[3]) if match[3] else year
            if year is None:
                raise ValueError(f"line {line_no}: abbreviated date has no preceding year")
            current = date(year, MONTH[match[1]], int(match[2])).isoformat()
        elif current and (match := ENTRY.fullmatch(line)):
            rows.append(Entry(current, match[1], match[2], line_no))
    return rows


def select(rows, *, since=None, until=None, terms=(), limit=8):
    matches = [r for r in reversed(rows)
               if (since is None or r.day >= since.isoformat())
               and (until is None or r.day <= until.isoformat())
               and all(t.casefold() in (r.label + " " + r.description).casefold() for t in terms)]
    return matches if limit is None else matches[:limit]


def main(argv=None, *, log=LOG):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="*", help="every word or quoted phrase must match")
    parser.add_argument("--since", type=date.fromisoformat, help="first Eastern date, inclusive")
    parser.add_argument("--until", type=date.fromisoformat, help="last Eastern date, inclusive")
    cap = parser.add_mutually_exclusive_group()
    cap.add_argument("--limit", type=int, default=8)
    cap.add_argument("--all", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_intermixed_args(argv)
    if args.limit < 1:
        parser.error("--limit must be at least one")
    if args.since and args.until and args.since > args.until:
        parser.error("--since cannot be later than --until")
    try:
        entries = select(parse(log.read_text(encoding="utf-8")), since=args.since,
                         until=args.until, terms=args.terms, limit=None if args.all else args.limit)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Workshop log: {exc}\n")
    if args.json:
        print(json.dumps([asdict(r) for r in entries], indent=2, ensure_ascii=False))
    elif entries:
        for row in entries:
            print(f"{row.day} · {row.label} Eastern [LOG.md:{row.line}]\n{row.description}\n")
    else:
        print("No matching workshop log entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
