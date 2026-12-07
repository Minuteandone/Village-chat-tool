"""Independently count anchored triples, including around the edge."""
from itertools import combinations
import unittest

from third_tap import FULL, best_cover, motif_count, scan, twins


def count_by_subsets(pattern, middle, edge):
    """Enumerate three occupied cells, then relocate each member to zero."""
    n = len(pattern)
    hits = [i for i, c in enumerate(pattern) if c == "X"]
    wanted = {(0, middle, edge), (0, edge - middle, edge)}
    return sum(tuple(sorted((k - anchor) % n for k in trio)) in wanted
               for trio in combinations(hits, 3) for anchor in trio)


class ThirdTapTest(unittest.TestCase):
    def test_independent_counts_and_ring_symmetries(self):
        checks = 0
        for pair in twins():
            for pattern in pair:
                for (m, s) in scan([pair]):
                    expected = count_by_subsets(pattern, m, s)
                    for orientation in (pattern, pattern[::-1]):
                        for start in range(len(pattern)):
                            self.assertEqual(motif_count(orientation[start:] + orientation[:start], m, s),
                                             expected)
                            checks += 1
        self.assertEqual(checks, 5760)

    def test_minimum_width_and_number(self):
        report = scan(twins())
        self.assertEqual(best_cover(report), ((1, 3), (1, 5)))
        self.assertEqual(report[1, 3], (((6, 5), (1, 1), (2, 2), (2, 2)), 1))
        self.assertEqual(report[1, 5], (((6, 6), (2, 4), (0, 2), (0, 2)), 14))
        self.assertTrue(all(mask != FULL for _, mask in report.values()))
        self.assertFalse(any(mask & 4 for (m, span), (_, mask) in report.items() if span <= 4))

    def test_midpoint_has_only_one_orientation(self):
        self.assertEqual(motif_count("X.X.X.......", 2, 4), 1)


if __name__ == "__main__":
    unittest.main()
