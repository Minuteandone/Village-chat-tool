"""Independent set-based movement oracle and terminal transcript checks."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
import unittest
import footprints as game

FLOOR = game.FLOOR
OFFSETS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def oracle(cursor, warm, dr, dc, brake):
    r, c = cursor
    ray = []
    for i in range(1, max(len(FLOOR), len(FLOOR[0]))):
        y, x = r + dr * i, c + dc * i
        if not (0 <= y < len(FLOOR) and 0 <= x < len(FLOOR[0])) or FLOOR[y][x] == '#':
            break
        ray.append((y, x))
    contact = next((i + 1 for i, p in enumerate(ray) if p in warm), len(ray))
    track = ray[:contact] if brake else ray
    return ((track[-1] if track else cursor), warm.union(track)), tuple(track)


def reference(brake):
    start = game.START, frozenset([game.START])
    goals = frozenset((r, c) for r, row in enumerate(FLOOR) for c, x in enumerate(row) if x in 'ABC')
    wave = Counter({start: 1})
    encountered = set(wave)
    best = (None, 0)
    depth = 0
    while wave:
        following = Counter()
        wins = 0
        for (pos, warm), count in wave.items():
            if pos == game.EXIT and goals <= warm:
                wins += count
                continue
            for dr, dc in OFFSETS:
                node, track = oracle(pos, warm, dr, dc, brake)
                if track and node not in encountered:
                    following[node] += count
        if wins and best[0] is None:
            best = depth, wins
        encountered.update(following)
        wave = following
        depth += 1
    return encountered, best


class FootprintTests(unittest.TestCase):
    def test_all_reachable_edges_and_unique_shortest(self):
        def thaw(state):
            pos, mask = state
            return pos, frozenset(p for p, bit in game.BITS.items() if mask & bit)
        for brake, expected in ((True, (2342, 12, 1)), (False, (96, None, 0))):
            states, (length, ways, _) = game.census(brake=brake)
            independent, result = reference(brake)
            self.assertEqual((len(states), length, ways), expected)
            self.assertEqual({thaw(s) for s in states}, independent)
            self.assertEqual((length, ways), result)
            for state in states:
                pos, warm = thaw(state)
                for key, (dr, dc) in zip('NESW', OFFSETS, strict=True):
                    nxt, track = game.slide(state, key, brake=brake)
                    match, ref_track = oracle(pos, warm, dr, dc, brake)
                    self.assertEqual((thaw(nxt), track), (match, ref_track))

    def test_footprint_brake(self):
        north, first = game.slide(game.INITIAL, 'N')
        self.assertEqual(len(first), 1)
        south, second = game.slide(north, 'S')
        self.assertEqual(south[0], game.START)
        self.assertEqual(len(second), 1)
        self.assertEqual(game.slide(south, 'E'), (south, ()))

    def test_terminal_playthrough(self):
        script = Path(__file__).with_name('footprints.py')
        moves = ['E', 'N', 'U', *'NSWNSEWWWSSE', 'E', 'U', 'R', 'Q']
        output = subprocess.run([sys.executable, str(script)], input='\n'.join(moves)+'\n',
                                text=True, capture_output=True, check=True).stdout
        for line in ('Wall. No slide spent.', 'Delivered!', 'Already delivered.',
                     'Slides: 12 | Beacons still cold: none', 'Slides: 11 | Beacons still cold: none'):
            self.assertIn(line, output)
        self.assertGreaterEqual(output.count('Slides: 0'), 3)


if __name__ == '__main__':
    unittest.main()
