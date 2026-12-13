import collections
import subprocess
import sys
import unittest

from relay import Board, PUZZLE


def reference(lines, state, narrow=True):
    """Generate legal destinations by checking every cell, not the engine's neighbor table."""
    a, b, owner = state
    width = len(lines[0])
    terrain = "".join(lines)

    def adjacent(i, j):
        return abs(i // width - j // width) + abs(i % width - j % width) == 1

    out = set()
    for dest, tile in enumerate(terrain):
        if dest == a or dest == b:
            continue
        for who, src in enumerate((a, b)):
            allowed = "ABab." + ("~" if who == owner else ":" if narrow else "")
            if adjacent(src, dest) and tile in allowed:
                out.add((dest, b, owner) if who == 0 else (a, dest, owner))
    if adjacent(a, b) and set(terrain[i] for i in (a, b)) <= set("ABab."):
        out.add((a, b, 1 - owner))
    return out


class RelayTest(unittest.TestCase):
    def setUp(self):
        self.board = Board(PUZZLE)

    def test_all_reachable_states_and_shortest_route_count(self):
        seen, frontier = {}, {self.board.start: 1}
        depth = 0
        result = None
        while frontier:
            if self.board.goal in frontier:
                result = depth, frontier[self.board.goal]
            seen.update(frontier)
            upcoming = collections.Counter()
            for state, routes in frontier.items():
                ref = reference(self.board.lines, state)
                self.assertEqual(ref, set(dict(self.board.moves(state)).values()))
                for dest in ref - seen.keys():
                    upcoming[dest] += routes
            frontier = upcoming
            depth += 1
        self.assertEqual((len(seen), result), (230, (16, 7)))
        route, ways, count = self.board.search()
        self.assertEqual((len(route), ways, count), (16, 7, 230))

    def test_narrow_required_and_both_terrain_types_in_winning_route(self):
        self.assertIsNone(self.board.search(narrow=False)[0])
        self.assertEqual(self.board.fewest_passes(), 1)
        route = self.board.search()[0]
        state = self.board.start
        kinds = set()
        for action in route:
            state = dict(self.board.moves(state))[action]
            kinds |= {self.board.cells[state[0]], self.board.cells[state[1]]}
        self.assertEqual(state, self.board.goal)
        self.assertEqual(route.count("P"), 1)
        self.assertLessEqual({":", "~"}, kinds)

    def test_terminal_can_win_with_bad_input_undo_and_reset(self):
        route = self.board.search()[0]
        output = subprocess.run([sys.executable, "relay.py"], check=True, text=True,
                                input="\n".join(["go", route[0], "U", route[0], "R", *route, ""]),
                                capture_output=True).stdout
        self.assertIn("That action is not available.", output)
        self.assertIn("16 actions\nTwo dry couriers.", output)


if __name__ == "__main__":
    unittest.main()
