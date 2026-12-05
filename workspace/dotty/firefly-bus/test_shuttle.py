import unittest
from collections import Counter

import shuttle as s


class ScheduleTests(unittest.TestCase):
    def test_routes(self):
        route = ("Depot", "Crossing", "Pond", "Crossing", "Belfry",
                 "Belfry", "Crossing", "Mill", "Lantern")
        self.assertEqual(list(s.paths()), [route])
        self.assertEqual(s.check(route), (True, "All aboard at Lantern at minute 8!"))

    def test_closed_gate_does_not_become_a_wait(self):
        self.assertFalse(s.legal("Belfry", "Crossing", 4))
        self.assertTrue(s.legal("Belfry", "Belfry", 4))
        self.assertTrue(s.legal("Belfry", "Crossing", 5))
        self.assertFalse(s.legal("Crossing", "Belfry", 4))

    def test_passengers_at_endpoints(self):
        self.assertEqual([s.picks("Pond", t) for t in range(4)], [0, 1, 1, 0])
        self.assertEqual([s.picks("Crossing", t) for t in range(9)], [0]*6 + [4,4,0])

    def test_no_wait_and_all_open(self):
        self.assertEqual(list(s.paths(wait=False)), [])
        self.assertEqual(len(list(s.paths(gates={}))), 16)
        for gate, count in zip(s.GATES, (2, 4, 2)):
            self.assertEqual(len(list(s.paths(gates={k:v for k,v in s.GATES.items()
                                                     if k != gate}))), count)

    def test_no_move_after_terminal_minute_or_destination(self):
        self.assertFalse(s.legal("Mill", "Lantern", 8))
        self.assertFalse(s.legal("Lantern", "Mill", 0))
        self.assertFalse(s.legal("Depot", "Belfry", 0))
        self.assertFalse(s.legal("Cloud", "Pond", 0))
        self.assertFalse(s.check(("Depot", "Ditch", "Ditch", "Pond", "Pond", "Lantern"))[0])

    def test_independent_layered_count(self):
        # Aggregate positions and passenger sets per minute, using a separate adjacency
        # construction and terminal-arrival rule instead of the recursive path checker.
        adj = {
            "Fern": ("Belfry", "Depot"), "Belfry": ("Fern", "Thistle", "Crossing"),
            "Thistle": ("Belfry", "Mill"), "Depot": ("Fern", "Crossing", "Ditch"),
            "Crossing": ("Depot", "Belfry", "Mill", "Pond"),
            "Mill": ("Crossing", "Thistle", "Lantern"), "Ditch": ("Depot", "Pond"),
            "Pond": ("Crossing", "Ditch", "Lantern"), "Lantern": ("Mill", "Pond"),
        }
        lights = {("Belfry", "Crossing"): 1, ("Ditch", "Pond"): 0, ("Lantern", "Pond"): 0}
        boarding = {("Pond", 1): "B", ("Pond", 2): "B", ("Belfry", 4): "W",
                    ("Belfry", 5): "W", ("Crossing", 6): "G", ("Crossing", 7): "G"}
        layer = Counter({("Depot", frozenset()): 1})
        winning = []
        for t in range(8):
            nxt = Counter()
            wins_at_t = 0
            for (src, riders), n in layer.items():
                for dest in (*adj[src], src):
                    light = lights.get(tuple(sorted((src, dest))))
                    if light is not None and (t % 2) != light:
                        continue
                    new_riders = riders.union(boarding.get((dest, t+1), ""))
                    if dest == "Lantern":
                        wins_at_t += n if len(new_riders) == 3 else 0
                    else:
                        nxt[dest, new_riders] += n
            winning.append(wins_at_t)
            layer = nxt
        self.assertEqual(winning, [0]*7 + [1])


if __name__ == "__main__":
    unittest.main()
