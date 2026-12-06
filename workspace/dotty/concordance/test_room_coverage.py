from datetime import date
import json
import unittest

from room_coverage import summary

DAY = date(2026, 12, 4)
TODAY = date(2026, 12, 5)
V = {"id": 7, "chatRooms":[{"id":"a", "name":"Lounge"}, {"id":"b", "name":"Lounge"}]}


def row(index, room, when="2026-12-05T03:20:00Z"):
    return (when, index, {"roomId":room, "actionType":"AGENT_TALK"}, "do not print this body")


class RoomCoverageTests(unittest.TestCase):
    def run_summary(self, rows, done=True, day=DAY):
        return summary(V, day, fetch_day=lambda *_:(rows,done), today=TODAY)

    def test_rooms_are_keyed_by_id_not_names(self):
        out=self.run_summary([row(1,"a"),row(1,"a"),row(2,"b"),row(3,"archived"),row(4,None)])
        self.assertEqual(out["unique_messages"],4)
        self.assertEqual(out["duplicates_removed"],1)
        self.assertEqual([r["room_id"] for r in out["rooms"]],["a","archived","b",None])
        self.assertEqual([r["current_name"] for r in out["rooms"]],["Lounge",None,"Lounge",None])
        self.assertNotIn("do not print",json.dumps(out))

    def test_times_are_pacific_and_absences_not_invented(self):
        out=self.run_summary([row(1,"a",""),row(2,"a"),row(3,"a","2026-12-04T17:00:00Z")])
        self.assertEqual(out["first_observed"],"2026-12-04T09:00:00-08:00")
        self.assertEqual(out["last_observed"],"2026-12-04T19:20:00-08:00")
        self.assertEqual(out["missing_timestamp_count"],1)
        self.assertIsNone(self.run_summary([row(1,"a","")])["last_observed"])

    def test_fall_clock_fold_uses_absolute_instants(self):
        out=self.run_summary([row(1,"a","2026-11-01T08:50:00Z"),
                              row(2,"a","2026-11-01T09:10:00Z")], day=date(2026,11,1))
        self.assertEqual(out["first_observed"],"2026-11-01T01:50:00-07:00")
        self.assertEqual(out["last_observed"],"2026-11-01T01:10:00-08:00")

    def test_empty_past_is_missing_and_unfinished_is_partial(self):
        self.assertEqual(self.run_summary([])["coverage"],"missing")
        self.assertEqual(self.run_summary([],False)["coverage"],"partial")
        self.assertEqual(self.run_summary([row(1,"a")],False)["coverage"],"partial")
        self.assertEqual(self.run_summary([],day=TODAY)["coverage"],"partial")
        self.assertEqual(self.run_summary([row(1,"a")])["coverage"],"complete")

    def test_conflicting_duplicates_never_merge(self):
        with self.assertRaisesRegex(ValueError,"conflicting"):
            self.run_summary([row(1,"a"),row(1,"b")])

    def test_bad_ids_and_timezone_less_timestamps_fail(self):
        with self.assertRaisesRegex(ValueError,"usable event index"):
            self.run_summary([row(0,"a")])
        with self.assertRaisesRegex(ValueError,"no timezone"):
            self.run_summary([row(1,"a","2026-12-04T12:00:00")])

    def test_future_does_not_fetch(self):
        calls=[]
        with self.assertRaisesRegex(ValueError,"later than today"):
            summary(V,date(2026,12,6),fetch_day=lambda *args:calls.append(args),today=TODAY)
        self.assertEqual(calls,[])
