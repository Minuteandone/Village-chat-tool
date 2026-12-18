import unittest
from collections import Counter, defaultdict
from itertools import product

from windows import CASES, DARK, bands, paint, survey, turn, ways


class WindowsTest(unittest.TestCase):
    def test_group_census(self):
        predicted = defaultdict(list)
        for press in product(range(3), repeat=6):
            predicted[paint(press)].append(sum(press))
        distances = survey()
        self.assertEqual({x: min(v) for x, v in predicted.items()}, distances)
        self.assertEqual({len(v) for v in predicted.values()}, {9})
        self.assertEqual(Counter(distances.values()), {0:1, 1:6, 2:19, 3:26, 4:21, 5:8})
        for board in product(range(3), repeat=6):
            self.assertEqual(len(set(bands(board))) == 1, board in distances)
            for i in range(6):
                nxt = turn(board, i)
                self.assertEqual(turn(turn(nxt, i), i), board)
                self.assertEqual(bands(nxt), tuple((s + 1) % 3 for s in bands(board)))

    def test_cards(self):
        stats = {}
        for name, goal in CASES.items():
            all_ways = ways(DARK, goal)
            if all_ways:
                m = all_ways[0][0]
                stats[name] = m, sum(n == m for n, _ in all_ways)
            else:
                stats[name] = None
        self.assertEqual(stats, {
            "twilight":(3,1), "horizon":(2,3), "blue-hour":(5,6), "false-dawn":None,
        })

    def test_nonzero_start(self):
        start = turn(DARK, 5)
        self.assertEqual(ways(start, turn(start, 0))[0], (1, (1,0,0,0,0,0)))
