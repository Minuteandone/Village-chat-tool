import subprocess
import sys
import unittest
from pathlib import Path

import post

WIN = "EEEENNWWNNSSEENNWWEEE"


class CarbonPostTest(unittest.TestCase):
    def test_unique_shortest(self):
        census = post.survey()
        self.assertEqual(len(census), 1513)
        self.assertEqual(census[post.DELIVERED], (21, 1, WIN))
        # Independent exact-horizon counting: retain revisits, not shortest paths.
        layer = {post.INITIAL: 1}
        for beat in range(1, 22):
            later = {}
            for state, count in layer.items():
                for direction in "NESW":
                    end = post.step(state, direction)
                    later[end] = later.get(end, 0) + count
            self.assertEqual(later.get(post.DELIVERED, 0), int(beat == 21))
            layer = later

    def test_single_copy_minima(self):
        for i, expected in enumerate((13, 17)):
            layer = {(post.START, False)}
            for _ in range(expected):
                self.assertNotIn((post.DESK, True), layer)
                layer = {post.move(s, d, i) for s in layer for d in "NESW"}
            self.assertIn((post.DESK, True), layer)

    def test_split_and_reunite(self):
        state = post.INITIAL
        for i, direction in enumerate(WIN, 1):
            state = post.step(state, direction)
            if i == 10:
                self.assertEqual(state, (((2, 2), False), ((2, 0), True)))
            if i == 12:
                self.assertEqual(state, (((2, 2), False), ((2, 2), True)))
            if i == 19:
                self.assertEqual(state, (((3, 0), True), (post.DESK, True)))
        self.assertEqual(state, post.DELIVERED)

    def test_no_freeze_inside_route(self):
        first_at_desk = ((post.DESK, True), ((4, 0), False))
        after = post.step(first_at_desk, "W")
        self.assertEqual(after[0], ((4, 0), True))

    def test_actual_cli(self):
        path = Path(__file__).with_name("post.py")
        commands = ["W", "Undo", *WIN, "W", "Undo", WIN[-1], "Reset", "Quit"]
        run = subprocess.run([sys.executable, "-B", str(path)],
                             input="\n".join(commands), text=True,
                             capture_output=True, check=True)
        self.assertIn("Commands: 1 | Stamp: A no, B no", run.stdout)
        self.assertEqual(run.stdout.count("Both copies delivered."), 3)
        self.assertEqual(run.stdout.count("Commands: 21"), 3)
        self.assertEqual(run.stdout.count("Commands: 0"), 3)
        self.assertIn("Commands: 20", run.stdout)


if __name__ == "__main__":
    unittest.main()
