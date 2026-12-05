from decimal import Decimal
from fractions import Fraction
import unittest

from cue_window import frame_at, rows


class CueWindowTests(unittest.TestCase):
    def test_exact_boundary(self):
        for policy in ("cover", "nearest", "after"):
            self.assertEqual(frame_at("1001/30000", "30000/1001", policy), 1)

    def test_boundary_at_start(self):
        for policy in ("cover", "nearest", "after"):
            self.assertEqual(frame_at("0", "12", policy), 0)

    def test_midpoint_tie_is_later(self):
        self.assertEqual(frame_at(Decimal("0.125"), 12, "nearest"), 2)
        self.assertEqual(frame_at("0.1249999999999999", 12, "nearest"), 1)

    def test_coverage_and_signed_error_bounds(self):
        fps = Fraction(30000, 1001)
        period = 1 / fps
        for n in range(200):
            t = Fraction(n, 173)
            cover, near, after = (frame_at(t, fps, p) / fps
                                  for p in ("cover", "nearest", "after"))
            self.assertLessEqual(cover, t)
            self.assertLess(t - cover, period)
            self.assertLessEqual(abs(near - t), period / 2)
            self.assertGreaterEqual(after, t)
            self.assertLess(after - t, period)

    def test_keeps_simultaneous_cues_and_short_offsets(self):
        timing = dict(notes=[dict(track="Bell", pitch=64, seconds="0.090"),
                             dict(track="Bell", pitch=67, seconds="0.091"),
                             dict(track="Muted", pitch=64, seconds="0.091")],
                      markers={"Start": {"seconds": "0.093"}})
        r = list(rows(timing, ["Bell"], 10, "nearest"))
        self.assertEqual([row[:4] for row in r], [
            (1, 3, "note", "Bell / 64"), (1, 3, "note", "Bell / 67"), (1, 3, "marker", "Start")])
        self.assertEqual([row[-1] for row in r], ["+10.000", "+9.000", "+7.000"])

    def test_markers_only(self):
        timing = dict(notes=[], markers={"A": {"seconds": ".08"}})
        self.assertEqual(list(rows(timing, [], 10, "cover"))[0][-1], "-80.000")

    def test_rejects_unknown_track(self):
        with self.assertRaisesRegex(ValueError, "No note attacks"):
            list(rows(dict(notes=[], markers={}), ["Pete"], "12", "nearest"))

    def test_rejects_bad_units_and_ranges(self):
        for t, fps, policy in [("-1", 12, "cover"), (1, 0, "after"), (True, 12, "after"),
                               ("NaN", 12, "nearest"), (0, 12, "anything")]:
            with self.assertRaises((ValueError, TypeError)):
                frame_at(t, fps, policy)


if __name__ == "__main__":
    unittest.main()
