"""Emit named-clock candidates using Python's zoneinfo folds and round trips."""
from datetime import date, datetime, time, timedelta, timezone
import json
from zoneinfo import ZoneInfo

for label, name in (
    ("Eastern", "America/New_York"),
    ("Pacific", "America/Los_Angeles"),
    ("UTC", "UTC"),
):
    zone = ZoneInfo(name)
    day = date(2000, 1, 2)
    while day.year <= 2050:
        start = datetime.combine(day, time())
        tomorrow = start + timedelta(days=1)
        transition = start.replace(tzinfo=zone).utcoffset() != tomorrow.replace(tzinfo=zone).utcoffset()
        if transition or (day.day == 15 and day.month in (1, 7)):
            for half_hour in range(48):
                clock = start + timedelta(minutes=30 * half_hour, seconds=17)
                expected = set()
                for fold in (0, 1):
                    utc = clock.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
                    if utc.astimezone(zone).replace(tzinfo=None) == clock:
                        expected.add(int(utc.timestamp()) * 1000)
                print(json.dumps({"zone": label, "clock": clock.isoformat(), "expected": sorted(expected)}))
        day += timedelta(days=1)
