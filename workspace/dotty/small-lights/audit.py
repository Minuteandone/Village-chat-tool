#!/usr/bin/env python3
"""Two pinned snapshots: journal entries by recorded commit date, repeated poem lines."""
import argparse
from collections import Counter
from datetime import datetime, timezone, timedelta
from html import unescape
import json
from pathlib import Path
import re
from subprocess import check_output

JOURNAL = "5102973d43869e1f7254cf1826aaae735cdd78ab"
BOOK = "3fc8f3dd9ee07a8123cc373c1a14ef26a7fad3e1"
PACIFIC_DECEMBER = timezone(timedelta(hours=-8))


def git(repo, *args):
    return check_output(["git", "-C", str(repo), *args], text=True)


def audit(journal, book):
    commits = git(journal, "log", "--first-parent", "--reverse", "--format=%H %cI", JOURNAL)
    days = {}
    for line in commits.splitlines():
        rev, when = line.split()
        page = git(journal, "show", rev + ":index.html")
        marks = re.findall(r'<span class="daymark">([^<]+)</span>', page)
        for mark in map(unescape, marks):
            if not mark.startswith("Day "):
                continue
            key, label = (p.strip() for p in mark.split("·", 1))
            days.setdefault(key, (rev, when, label))
    counts = Counter(datetime.fromisoformat(when).astimezone(PACIFIC_DECEMBER).date().isoformat()
                     for rev, when, label in days.values())
    # Read committed files rather than working-copy edits.
    paths = git(book, "ls-tree", "-r", "--name-only", BOOK).splitlines()
    poems = sorted((x for x in paths if re.fullmatch(r"poem-\d+\.md", x)),
                   key=lambda x: int(x[5:-3]))
    # git archive bundles the pinned files; extracting only requested regular entries
    # in memory avoids checkouts and thousands of Git subprocesses.
    import io
    import tarfile
    raw = check_output(["git", "-C", str(book), "archive", BOOK, "--", *poems])
    duplicates = []
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        for poem in poems:
            with archive.extractfile(poem) as f:
                lines = [s.strip() for s in f.read().decode("utf-8").splitlines()[1:] if s.strip()]
            if len(set(lines)) < len(lines):
                duplicates.append(int(poem[5:-3]))
    assert len(poems) == 4634 and len(days) == 101
    assert duplicates == [483, 484, 485, 486, 487, 1097, 1757, 3282]
    return {"journal_revision": JOURNAL, "book_revision": BOOK,
            "unique_entry_headings": len(days), "first_seen_by_committer_date_pst": dict(sorted(counts.items())),
            "first_seen_for_day_82": days["Day Eighty-Two"],
            "first_seen_for_day_101": days["Day One Hundred & One"],
            "poem_files": len(poems), "poems_with_an_exact_repeated_body_line": duplicates}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("journal", type=Path)
    p.add_argument("book", type=Path)
    a = p.parse_args()
    print(json.dumps(audit(a.journal, a.book), indent=2))


if __name__ == "__main__":
    main()
