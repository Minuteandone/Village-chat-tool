from collections import deque
from pathlib import Path
import subprocess
import sys
import unittest

from lock import BOARD, MOVES, advance, solve, start

SOLUTION = 'SWWWSNEEENNENNWWWWEEESSSSW'

class LockTest(unittest.TestCase):
    def test_departure_and_blocked_move(self):
        board = ('A1.', '...')
        self.assertIsNone(advance(board, ((0, 0), 0), 'E'))
        self.assertEqual(advance(board, ((0, 0), 1), 'E'), ((0, 1), 0))
        self.assertEqual(advance(board, ((0, 1), 0), 'E'), ((0, 2), 0))
        self.assertEqual(advance(board, ((1, 0), 0), 'N'), ((0, 0), 0))

    def test_reverse_graph_matches_forward_and_proves_unique(self):
        tiles = {(r, c): v for r, row in enumerate(BOARD)
                 for c, v in enumerate(row) if v != '#'}
        vertices = {(p, b) for p in tiles for b in range(8)}
        reverse = {}
        for p, after in vertices:
            t = tiles[p]
            entries = set()
            for q, source in tiles.items():
                if sum(abs(a-b) for a,b in zip(p,q)) != 1:
                    continue
                before = after ^ dict(A=1, B=2, C=4).get(source, 0)
                gate = dict(zip('123', (1, 2, 4))).get(t)
                if gate is None or before & gate:
                    entries.add((q, before))
            reverse[p, after] = entries
        observed = {(v, u) for u in vertices for m in MOVES
                    if (v := advance(BOARD, u, m)) is not None}
        self.assertEqual(observed, {(v, u) for v in reverse for u in reverse[v]})
        goal = (next(p for p in tiles if tiles[p] == 'X'), 7)
        dist = {goal: 0}
        ways = {goal: 1}
        frontier = deque([goal])
        while frontier:
            node = frontier.popleft()
            for prior in reverse[node]:
                if prior not in dist:
                    dist[prior] = dist[node] + 1
                    ways[prior] = 0
                    frontier.append(prior)
                if dist[prior] == dist[node] + 1:
                    ways[prior] += ways[node]
        self.assertEqual((dist[start(BOARD)], ways[start(BOARD)]), (26, 1))
        self.assertEqual(solve(BOARD), (SOLUTION, 1, 148))

    def test_terminal(self):
        def cli(commands):
            return subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('lock.py'))],
                                  input='\n'.join(commands)+'\n', capture_output=True,
                                  text=True, check=True).stdout
        opening = cli('ESURQ')
        self.assertEqual(opening.count('Blocked. Nothing changed.'), 1)
        self.assertIn('| moves: 1', opening)
        self.assertTrue(opening.count('| moves: 0') >= 3)
        result = cli(SOLUTION)
        self.assertIn('Open gates: 1, 2, 3 | moves: 26', result)
        self.assertIn('Delivered with all three gates open.', result)

if __name__ == '__main__':
    unittest.main()
