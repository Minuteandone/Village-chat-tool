from collections import deque
from itertools import product
import json
import unittest

from puzzle import DATA, Room, solve

ROOMS = json.loads(DATA.read_text())


def reverse(room):
    """Undo legal departures using the resulting plate, not the forward step."""
    cells = [(x, y) for y, row in enumerate(room.rows) for x, c in enumerate(row) if c != '#']
    plates = [p for p in cells if room.rows[p[1]][p[0]] in '-|']
    indices = {p: i for i, p in enumerate(plates)}
    seeds = [(room.goal, bars) for bars in product((False, True), repeat=len(plates))]
    queue = deque(seeds)
    dist = {s: 0 for s in seeds}
    count = {s: 1 for s in seeds}
    while queue:
        q, bars = s = queue.popleft()
        for p in cells:
            if abs(q[0] - p[0]) + abs(q[1] - p[1]) != 1:
                continue
            flipped = list(bars)
            if p in indices:
                i = indices[p]
                axis_was_vertical = not bars[i]
                if axis_was_vertical != (q[0] == p[0]):
                    continue
                flipped[i] = axis_was_vertical
            t = (p, tuple(flipped))
            if t not in dist:
                dist[t] = dist[s] + 1
                count[t] = 0
                queue.append(t)
            if dist[t] == dist[s] + 1:
                count[t] += count[s]
    p = next(p for p in cells if room.rows[p[1]][p[0]] == 'S')
    initial = (p, tuple(room.rows[y][x] == '|' for x, y in plates))
    return dist.get(initial), count.get(initial, 0)


class Afterstep(unittest.TestCase):
    def test_both_searches(self):
        for name, expected in [('practice', ('ENSEE', 52)), ('dispatch', ('EWENNEESNENNWWW', 168))]:
            with self.subTest(name=name):
                room = Room(tuple(ROOMS[name]))
                route, states = expected
                self.assertEqual(solve(room), (route, 1, states))
                self.assertEqual(reverse(room), (len(route), 1))
                self.assertIsNone(solve(room, turn=False)[0])
                s = room.start
                for a in route:
                    self.assertNotEqual(s[0], room.goal)
                    s = room.step(s, a)
                    self.assertIsNotNone(s)
                self.assertEqual(s[0], room.goal)

    def test_entry_free_exit_restricted_and_turns_only_on_success(self):
        room = Room(('S|.G', '#.##'))
        at_plate = room.step(room.start, 'E')
        self.assertEqual(at_plate, ((1, 0), 1))
        self.assertIsNone(room.step(at_plate, 'E'))
        self.assertIsNone(room.step(at_plate, 'N'))
        below = room.step(at_plate, 'S')
        self.assertEqual(below, ((1, 1), 0))
        back = room.step(below, 'N')
        self.assertEqual(back, ((1, 0), 0))
        self.assertEqual(room.step(back, 'E'), ((2, 0), 1))
        self.assertIn('↔', room.draw(back))


if __name__ == '__main__':
    unittest.main()
