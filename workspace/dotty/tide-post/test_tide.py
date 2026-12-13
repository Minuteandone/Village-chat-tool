"""Independent exact-length route counts, plus checks of the terminal entry point."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
import unittest

import tide


def arrivals(limit, wait=True):
    """Build adjacency from arrival squares, not from the game's move routine."""
    floors = {(y, x): t for y, row in enumerate(tide.BOARD)
              for x, t in enumerate(row) if t != "#"}
    live = {(cell, phase, has): 0 for cell, tile in floors.items()
            for phase in range(3) for has in (0, 1)
            if not (tile in "PE" and not has)
            and (not tile.isdigit() or phase == int(tile))}
    current = Counter({((0, 0), 0, 0): 1})
    heard = set(current)
    finish = []
    exit_at = next(cell for cell, tile in floors.items() if tile == "E")
    for _ in range(limit):
        following = Counter()
        for dest, phase, has in live:
            tile = floors[dest]
            earlier = (phase - 1) % 3
            for src in floors:
                distance = sum(abs(i - j) for i, j in zip(src, dest))
                if src == exit_at or not (distance == 1 or
                        distance == 0 and wait and tile == "B"):
                    continue
                parcels = (0, 1) if tile == "P" else (has,)
                following[(dest, phase, has)] += sum(
                    current[(src, earlier, p)] for p in parcels)
        current = +following
        heard.update(current)
        finish.append(sum(n for (cell, _, _), n in current.items() if cell == exit_at))
    return finish, heard


class TideTests(unittest.TestCase):
    def test_shortest_and_reachability(self):
        finish, reached = arrivals(60)
        self.assertEqual((next(i + 1 for i, n in enumerate(finish) if n), finish[21]),
                         (22, 1))
        self.assertEqual(tide.solve(), (22, 1, "ese.sses.eensnswwnwwws", len(reached)))
        self.assertEqual(len(reached), 65)

    def test_no_wait_variant(self):
        finish, _ = arrivals(28, wait=False)
        self.assertEqual(finish, [0] * 27 + [176])
        self.assertEqual(tide.solve("nesw")[:2], (28, 176))

    def test_good_arrival_not_departure(self):
        before = tide.State(1, 2, 1)
        self.assertEqual(tide.step(before, "s")[0], tide.State(2, 2, 2))
        self.assertEqual(tide.step(tide.State(1, 2, 2), "s")[0], tide.State(1, 2, 2))
        self.assertEqual(tide.step(tide.State(), ".")[0], tide.State())

    def test_scripted_session(self):
        route = tide.solve()[2]
        commands = ["s", "e", "u", "r", *route, "e", "u", "s", "r", "q"]
        run = subprocess.run([sys.executable, "-B", str(Path(tide.__file__))],
                             input="\n".join(commands), text=True, capture_output=True, check=True)
        self.assertEqual(run.stdout.count("Parcel delivered!"), 2)
        self.assertIn("Already delivered.", run.stdout)
        self.assertIn("Phase 1 → 2 | Actions 22 | Parcel: held", run.stdout)
        self.assertTrue(run.stdout.endswith("Parcel: waiting at P\n> "))


if __name__ == "__main__":
    unittest.main()
