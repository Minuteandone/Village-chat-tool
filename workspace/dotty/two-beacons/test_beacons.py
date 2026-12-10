from itertools import product
import subprocess
import sys
import unittest
from pathlib import Path

from beacons import ROOMS, candidates, flash, mismatches, schedules

SOLUTIONS = {"glass": ((3, 1), (6, 2)), "mile": ((4, 0), (7, 3)), "shoal": ((6, 1), (9, 4))}
CLI = Path(__file__).with_name("beacons.py")
RUN = [sys.executable, "-B", str(CLI)]


def observer(pair, rows):
    """Generate flash times by stepping, without using the solver's modular test."""
    end = max(t for t, _ in rows)
    n, s = [set(range(first, end + 1, period)) for period, first in pair]
    exact = {"dark": (False, False), "north": (True, False), "south": (False, True)}
    bad = []
    for t, report in rows:
        a, b = t in n, t in s
        if (report in exact and exact[report] != (a, b)
                or report == "one" and a == b
                or report == "light" and not (a or b)):
            bad.append((t, report))
    return bad


class BeaconTests(unittest.TestCase):
    def test_every_dial_setting_matches_separate_observer(self):
        total = 0
        for key, (_, n, s, rows) in ROOMS.items():
            found = []
            for pair in product(schedules(n), schedules(s)):
                bad = observer(pair, rows)
                self.assertEqual(mismatches(pair, rows), bad)
                if not bad:
                    found.append(pair)
                total += 1
            self.assertEqual(found, [SOLUTIONS[key]])
            self.assertEqual(candidates(n, s, rows), found)
        self.assertEqual(total, 689)

    def test_each_clear_report_is_necessary(self):
        for _, n, s, rows in ROOMS.values():
            for i, (tick, report) in enumerate(rows):
                if report != "fog":
                    with self.subTest(tick=tick, periods=(n, s)):
                        self.assertGreater(len(candidates(n, s, rows[:i] + rows[i + 1:])), 1)

    def test_fog_is_not_dark(self):
        for key, (_, n, s, rows) in ROOMS.items():
            fog = [t for t, report in rows if report == "fog"]
            self.assertTrue(any(flash(SOLUTIONS[key], t) for t in fog))
            self.assertEqual(candidates(n, s, tuple((t, "dark" if r == "fog" else r)
                                                     for t, r in rows)), [])

    def test_entrypoint(self):
        for key, (n, s) in SOLUTIONS.items():
            prompt = subprocess.run(RUN + [key], capture_output=True, text=True, check=True)
            self.assertIn("fog, no observation", prompt.stdout)
            self.assertNotIn("Safe passage", prompt.stdout)
            self.assertNotIn("North: period", prompt.stdout)
            args = [str(x) for x in (*n, *s)]
            win = subprocess.run(RUN + [key, "--guess", *args], capture_output=True,
                                 text=True, check=True)
            self.assertIn("Safe passage", win.stdout)
        wrong = subprocess.run(RUN + ["glass", "--guess", "3", "0", "6", "0"],
                               capture_output=True, text=True)
        self.assertEqual(wrong.returncode, 1)
        self.assertIn("Conflicts at ticks: 0, 4, 14", wrong.stdout)
        invalid = subprocess.run(RUN + ["glass", "--guess", "3", "3", "6", "2"],
                                 capture_output=True, text=True)
        self.assertEqual(invalid.returncode, 2)


if __name__ == "__main__":
    unittest.main()
