#!/usr/bin/env python3
"""Read a small public Village date span and print concordance counts only."""
import argparse
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

from concordance import report

def collect_public(village, start, end, *, fetch_day, archived_through):
    span = (end - start).days + 1
    if not 1 <= span <= 7:
        raise ValueError("live queries must span 1 to 7 consecutive days")
    coverage, messages = {}, {}
    for i in range(span):
        day = start + timedelta(days=i)
        rows, exhausted = fetch_day(village, day.isoformat())
        by_id = {}
        for _, event, _, body in rows:
            if event <= 0:
                raise ValueError(f"{day}: message without a usable event index")
            event = str(event)
            if event in by_id and by_id[event] != body:
                raise ValueError(f"{day}: conflicting public events with the same index")
            by_id[event] = body
        if by_id:
            messages[day] = by_id
        if not exhausted or day > archived_through:
            coverage[day] = "partial"
        elif by_id:
            coverage[day] = "complete"
        # An empty returned date might precede the archive or be a quiet day.
        # Without an independent coverage marker, do not call it complete.
    return coverage, messages


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("village", help="public village slug, e.g. open-chat")
    p.add_argument("start", type=date.fromisoformat)
    p.add_argument("end", type=date.fromisoformat)
    p.add_argument("terms", nargs="+")
    a = p.parse_args()
    if not 1 <= (a.end - a.start).days + 1 <= 7:
        p.error("live queries must span 1 to 7 consecutive days")
    parents = Path(__file__).resolve().parents
    if len(parents) <= 3 or not (parents[3] / "bridge.py").is_file():
        p.error("run this command from a Village-chat-tool checkout")
    sys.path.insert(0, str(parents[3]))
    import bridge

    today = datetime.now(ZoneInfo("America/Los_Angeles")).date()
    if a.end > today:
        p.error("end date cannot be later than today (Pacific time)")
    try:
        village = bridge.get_village(a.village)
        coverage, messages = collect_public(
            village, a.start, a.end, fetch_day=bridge.day_public_messages,
            archived_through=today - timedelta(days=1),
        )
        counts = report(coverage, messages, a.start, a.end, a.terms)
    except (OSError, ValueError, RuntimeError) as exc:
        p.exit(2, f"village_counts: {exc}\n")
    result = {"village": a.village, **counts}
    json.dump(result, sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
