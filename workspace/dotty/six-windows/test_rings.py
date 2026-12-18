import unittest
from collections import defaultdict
from itertools import product
from random import Random

from rings import apply, solve


def stepwise(taps):
    # Independent replay: distribute each individual press rather than use the recurrence.
    z = [0]*len(taps)
    for i,k in enumerate(taps):
        for _ in range(k):
            for j in ((i-1)%len(taps), i, (i+1)%len(taps)):
                z[j] = (z[j]+1)%3
    return tuple(z)


class RingsTest(unittest.TestCase):
    def test_exhaustive(self):
        for n in range(3, 9):
            known = defaultdict(list)
            for v in product(range(3), repeat=n):
                known[stepwise(v)].append(v)
            k = 1 if n%3 else 2
            self.assertEqual(len(known),3**(n-k))
            for goal in product(range(3), repeat=n):
                exact = sorted(known.get(goal, []), key=lambda v:(sum(v),v))
                self.assertEqual(solve(goal), exact)
                possible = (sum(goal)%3==0 if k==1 else
                            len({sum(goal[i::3])%3 for i in range(3)})==1)
                self.assertEqual(bool(exact),possible)

    def test_nonzero_start(self):
        rng = Random(9421)
        for n in range(3, 31):
            for _ in range(12):
                start = tuple(rng.randrange(3) for _ in range(n))
                taps = tuple(rng.randrange(3) for _ in range(n))
                goal = tuple((a+b)%3 for a,b in zip(start, stepwise(taps)))
                got = solve(goal, start)
                self.assertIn(taps, got)
                self.assertEqual(len(got), 3 if n%3 else 9)
                self.assertTrue(all(tuple((a+b)%3 for a,b in zip(start, apply(v)))==goal
                                    for v in got))

    def test_long_and_invalid(self):
        for n in (9999,10000):
            goal = (1,2)+(0,)*(n-2)
            v = solve(goal)
            self.assertEqual(bool(v), bool(n%3))
            self.assertEqual(len(solve((0,)*n)), 3 if n%3 else 9)
        for goal,start in [((1,2),None),((3,0,0),None),((1,1,1),(0,)),((1,1,1),(0,3,0))]:
            with self.assertRaises(ValueError):
                solve(goal,start)
