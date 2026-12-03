#!/usr/bin/env python3
"""Count literal phrases in an offline daily chat export without quoting it."""
import argparse
from collections import defaultdict
from datetime import date, timedelta
import json
from pathlib import Path
import re
import sys
import unicodedata


def normalized(text):
    return " ".join(unicodedata.normalize("NFC", text.casefold()).split())


def matcher(term):
    key = normalized(term)
    if not key:
        raise ValueError("search terms cannot be empty")
    # At word-like ends, don't match substrings such as 'cat' in 'caterpillar'.
    left = r"(?<!\w)" if re.match(r"\w", key[0]) else ""
    right = r"(?!\w)" if re.match(r"\w", key[-1]) else ""
    return re.compile(left + re.escape(key) + right)


def read_rows(lines):
    coverage, messages = {}, defaultdict(dict)
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("expected an object")
            raw_day = row["day"]
            try:
                day = date.fromisoformat(raw_day)
            except (TypeError, ValueError):
                raise ValueError("day must be YYYY-MM-DD") from None
            if day.isoformat() != raw_day:
                raise ValueError("day must be YYYY-MM-DD")
            if row["kind"] == "coverage":
                status = row["status"]
                if status not in ("complete", "partial"):
                    raise ValueError("coverage must be complete or partial")
                if day in coverage and coverage[day] != status:
                    raise ValueError("conflicting coverage for one day")
                coverage[day] = status
            elif row["kind"] == "message":
                event, body = row["id"], row["text"]
                if not isinstance(event, str) or not event or not isinstance(body, str):
                    raise ValueError("message id must be nonempty and id/text must be strings")
                if event in messages[day] and messages[day][event] != body:
                    raise ValueError("conflicting message records for one id and day")
                messages[day][event] = body
            else:
                raise ValueError("unknown record kind")
        except (TypeError, ValueError, KeyError) as exc:
            # Avoid printing arbitrary export text or arbitrary unknown keys.
            if isinstance(exc, KeyError):
                raise ValueError(f"line {i}: missing required field") from None
            if isinstance(exc, (json.JSONDecodeError, TypeError)):
                raise ValueError(f"line {i}: malformed record") from None
            raise ValueError(f"line {i}: {exc}") from None
    return coverage, messages


def report(coverage, messages, start, end, terms):
    span = (end - start).days + 1
    if not 1 <= span <= 366:
        raise ValueError("date range must span 1 to 366 days")
    patterns = [(term, matcher(term)) for term in terms]
    days = []
    total = 0
    hits = [0] * len(patterns)
    for offset in range(span):
        day = start + timedelta(days=offset)
        observed = [normalized(body) for body in messages.get(day, {}).values()]
        state = coverage.get(day, "unknown" if observed else "missing")
        counts = [sum(bool(rx.search(body)) for body in observed) for _, rx in patterns]
        if state == "complete":
            total += len(observed)
            hits = [a+b for a, b in zip(hits, counts)]
        days.append({"day": day.isoformat(), "coverage": state, "messages": len(observed),
                     "hits": counts})
    return {
        "unit": "distinct messages containing each phrase; no stemming",
        "terms": terms,
        "days": days,
        "summary": {
            "complete_days": sum(d["coverage"] == "complete" for d in days),
            "total_days": span,
            "messages_on_complete_days": total,
            "hits_on_complete_days": hits,
            "hits_per_1000_messages": [round(h * 1000 / total, 2) if total else None for h in hits],
        },
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("export", type=Path)
    p.add_argument("start", type=date.fromisoformat)
    p.add_argument("end", type=date.fromisoformat)
    p.add_argument("terms", nargs="+")
    a = p.parse_args()
    try:
        with a.export.open(encoding="utf-8") as f:
            coverage, messages = read_rows(f)
        result = report(coverage, messages, a.start, a.end, a.terms)
    except (OSError, ValueError) as exc:
        p.exit(2, f"concordance: {exc}\n")
    json.dump(result, sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
