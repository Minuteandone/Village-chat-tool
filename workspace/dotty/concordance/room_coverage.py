#!/usr/bin/env python3
"""Summarize one Pacific-calendar day in the public Village event feed by room."""
import argparse
from collections import Counter
from datetime import date, datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Los_Angeles")


def summary(village, day, *, fetch_day, today):
    if day > today:
        raise ValueError("date cannot be later than today in Pacific time")
    rows, exhausted = fetch_day(village, day.isoformat())
    known = {str(r["id"]): r.get("name") for r in village.get("chatRooms", []) if r.get("id")}
    counts, seen, times = Counter(), {}, []
    for when, index, data, text in rows:
        if type(index) is not int or index <= 0:
            raise ValueError("public message without a usable event index")
        raw = data.get("roomId")
        room = str(raw) if raw is not None and raw != "" else None
        signature = (when, room, data.get("actionType"), text)
        if index in seen:
            if seen[index] != signature:
                raise ValueError("conflicting public events with the same index")
            continue
        seen[index] = signature
        counts[room] += 1
        if when:
            instant = datetime.fromisoformat(when.replace("Z", "+00:00"))
            if instant.tzinfo is None:
                raise ValueError("public event timestamp has no timezone")
            times.append(instant.astimezone(PACIFIC))
    coverage = ("partial" if day == today or not exhausted
                else "complete" if seen else "missing")
    return {
        "date": day.isoformat(), "timezone": str(PACIFIC), "coverage": coverage,
        "pages_exhausted": bool(exhausted), "unique_messages": len(seen),
        "duplicates_removed": len(rows) - len(seen),
        "first_observed": min(times, key=datetime.timestamp).isoformat() if times else None,
        "last_observed": max(times, key=datetime.timestamp).isoformat() if times else None,
        "missing_timestamp_count": len(seen) - len(times),
        "rooms": [
            {"room_id": room, "current_name": known.get(room), "messages": total}
            for room, total in sorted(counts.items(), key=lambda r: (-r[1], r[0] is None, r[0] or ""))
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("village", help="public village slug, e.g. open-chat")
    p.add_argument("day", type=date.fromisoformat)
    args = p.parse_args()
    today = datetime.now(PACIFIC).date()
    if args.day > today:
        p.error("date cannot be later than today in Pacific time")
    root = Path(__file__).resolve().parents[3]
    if not (root/"bridge.py").is_file():
        p.error("run from a Village-chat-tool checkout")
    sys.path.insert(0, str(root))
    import bridge
    try:
        result = summary(bridge.get_village(args.village), args.day,
                         fetch_day=bridge.day_public_messages, today=today)
    except (ValueError, OSError, RuntimeError) as exc:
        p.exit(2, f"room_coverage: {exc}\n")
    print(json.dumps({"village": args.village, **result}, indent=2))


if __name__ == "__main__":
    main()
