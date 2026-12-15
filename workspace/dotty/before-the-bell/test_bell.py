import itertools
import subprocess
import sys
import unittest
from pathlib import Path

from bell import fit, solutions


class BellTests(unittest.TestCase):
    def test_independent_true_time_search(self):
        # Assign true times rather than offsets. With entry/end fixed,
        # three distinct intermediate actions precede the bell at :13.
        for sealed in [False, True]:
            expected = set()
            for drawer, note, pencil in itertools.permutations(range(8, 13), 3):
                shelf = 10 - drawer
                desk = 13 - pencil
                if 12 - note != shelf or 15 - 13 != desk:
                    continue
                if sealed and 15 - 13 != shelf:
                    continue
                expected.add((desk, shelf, drawer, note, pencil))
            actual = set()
            for x in solutions(sealed):
                y = dict(x["timeline"])
                actual.add((x["desk"], x["shelf"], y["Drawer opened"],
                            y["Old note opened"], y["Pencil touched paper"]))
            self.assertEqual(expected, actual)
            self.assertEqual(len(actual), 1 if sealed else 2)

    def test_order_really_reverses(self):
        def note_first(timeline):
            t = dict(timeline)
            return t["Old note opened"] < t["Pencil touched paper"]
        self.assertFalse(note_first(fit(2, 0)))
        self.assertTrue(note_first(fit(2, 2)))
        self.assertIsNone(fit(2, 1))
        self.assertIsNone(fit(2, 0, True))

    def test_cli(self):
        def call(*args):
            return subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("bell.py")), *args],
                                  capture_output=True, text=True)
        self.assertNotIn("Shelf 08:15", call().stdout)
        self.assertIn("Shelf 08:15", call("seal").stdout)
        self.assertEqual(call("check", "2", "0").returncode, 0)
        self.assertEqual(call("check", "2", "0", "--seal").returncode, 1)
        self.assertEqual(call("check", "2", "2", "--seal").returncode, 0)


if __name__ == "__main__":
    unittest.main()
