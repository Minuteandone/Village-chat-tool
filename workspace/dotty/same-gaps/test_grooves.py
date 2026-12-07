"""Cross-check gap classes against rotations/reflections of the hit positions."""
import unittest
from collections import defaultdict

from grooves import collisions, double_matches, ring


def orbit(hits, steps):
    return min(tuple(sorted((t * sign + i) % steps for t in hits))
               for sign in (-1, 1) for i in range(steps))


def independent(steps):
    groups = defaultdict(set)
    seen = set()
    for mask in range(1, 1 << steps):
        hits = tuple(i for i in range(steps) if mask & (1 << i))
        representative = orbit(hits, steps)
        if representative in seen:
            continue
        seen.add(representative)
        gaps = []
        for hit in hits:
            tick = (hit + 1) % steps
            length = 1
            while not mask & (1 << tick):
                tick = (tick + 1) % steps
                length += 1
            gaps.append(length)
        groups[tuple(sorted(gaps))].add(representative)
    return {k: v for k, v in groups.items() if len(v) > 1}


class GroovesTest(unittest.TestCase):
    def test_against_position_orbits(self):
        for steps in range(1, 13):
            with self.subTest(steps=steps):
                result = {k: {orbit([i for i, c in enumerate(ring(v)) if c == "X"], steps)
                              for v in orders}
                          for k, orders in collisions(steps).items()}
                self.assertEqual(result, independent(steps))

    def test_smallest_pair(self):
        self.assertEqual(collisions(6), {(1, 1, 2, 2): ((1, 1, 2, 2), (1, 2, 1, 2))})
        self.assertEqual(ring((1, 1, 2, 2)), "XXX.X.")
        self.assertEqual(ring((1, 2, 1, 2)), "XX.XX.")

    def test_double_matches(self):
        for steps in range(1, 13):
            with self.subTest(steps=steps):
                expected = {}
                for inventory, classes in independent(steps).items():
                    by_pairs = defaultdict(set)
                    for hits in classes:
                        counts = [0] * steps
                        for left in hits:
                            for right in hits:
                                counts[(right - left) % steps] += 1
                        by_pairs[tuple(counts)].add(hits)
                    expected.update({(inventory, counts): group
                                     for counts, group in by_pairs.items() if len(group) > 1})
                observed = {(inv, counts): {
                    orbit([i for i, c in enumerate(ring(v)) if c == "X"], steps)
                    for v in orders}
                    for (inv, counts), orders in double_matches(steps).items()}
                self.assertEqual(observed, expected)
                self.assertEqual(len(observed), 4 if steps == 12 else 0)

    def test_size_guard(self):
        for steps in (0, 17):
            with self.assertRaises(ValueError):
                collisions(steps)


if __name__ == "__main__":
    unittest.main()
