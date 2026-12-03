from datetime import date, timedelta
import unittest

from village_counts import collect_public

START = date(2026, 11, 1)
END = START + timedelta(days=3)
V = {"id": 1}


def event(i, text="a line"):
    return ("2026-11-01T09:00:00Z", i, {"actionType": "AGENT_TALK"}, text)


class PublicFeedTests(unittest.TestCase):
    def test_coverage_dedupe_and_today(self):
        days = {
            "2026-11-01": ([event(1), event(1), event(2)], True),
            "2026-11-02": ([], True),
            "2026-11-03": ([event(4)], False),
            "2026-11-04": ([event(5)], True),
        }
        c, m = collect_public(V, START, END, fetch_day=lambda _, d: days[d],
                              archived_through=END - timedelta(days=1))
        self.assertEqual(len(m[START]), 2)
        self.assertEqual(c[START], "complete")
        self.assertNotIn(START + timedelta(days=1), c)
        self.assertEqual(c[START + timedelta(days=2)], "partial")
        self.assertEqual(c[END], "partial")

    def test_conflicting_ids_never_merged(self):
        with self.assertRaisesRegex(ValueError, "conflicting public events"):
            collect_public(V, START, START,
                           fetch_day=lambda *_: ([event(1, "a"), event(1, "b")], True),
                           archived_through=END)

    def test_missing_index_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "without a usable event index"):
            collect_public(V, START, START, fetch_day=lambda *_: ([event(0)], True),
                           archived_through=END)

    def test_bounds_before_network(self):
        seen = []
        with self.assertRaisesRegex(ValueError, "1 to 7"):
            collect_public(V, START, START + timedelta(days=7),
                           fetch_day=lambda *a: seen.append(a), archived_through=END)
        self.assertFalse(seen)
