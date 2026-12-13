"""Independent route enumeration and a command-line playthrough."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
import unittest

import watershed as w


def reference(chosen):
    level = [h + (i in chosen) for i,h in enumerate(w.BED)]
    point = [divmod(i,5) for i in range(25)]
    def descend(i):
        y,x = point[i]
        candidates = [(l,j) for j,l in enumerate(level) if l < level[i]
                      and abs(point[j][0]-y)+abs(point[j][1]-x)==1]
        if not candidates or i in w.OUTLETS:
            return (i,)
        return (i,)+descend(min(candidates)[1])
    return tuple(descend(i) for i in w.SOURCES)


class WatershedTests(unittest.TestCase):
    def test_all_socket_subsets(self):
        checked = Counter()
        wins = []
        endpoints = Counter()
        for mask in range(1<<len(w.SLOTS)):
            s = tuple(k for j,k in enumerate(w.SLOTS) if mask>>j&1)
            actual = w.traces(s)
            self.assertEqual(actual,reference(s))
            self.assertTrue(all(len(set(r))==len(r) for r in actual))
            checked[len(s)] += 1
            if len(s)<=w.LIMIT:
                endpoints[tuple(r[-1] for r in actual)] += 1
                if tuple(r[-1] for r in actual)==(15,24):
                    wins.append(s)
        self.assertEqual(sum(checked.values()),512)
        self.assertEqual(sum(endpoints.values()),130)
        self.assertEqual(wins,[(6,7,11)])
        self.assertEqual(w.wins(),tuple(wins))

    def test_base_and_solution(self):
        self.assertEqual(w.traces(),((1,6,11),(3,2,7)))
        routes=w.traces((6,7,11))
        self.assertEqual(routes,((1,6,11,10,15),(3,2,7,12,13,14,19,24)))
        self.assertTrue(w.delivered(routes))
        with self.assertRaises(ValueError):
            w.traces((1,))

    def test_terminal(self):
        result = subprocess.run([sys.executable,"-B",str(Path(w.__file__))],
            input="A4\nB2\nC2\nB3\nA1\nB3\nU\nR\nQ\n",
            text=True,capture_output=True,check=True)
        self.assertIn("That isn't a shim socket.",result.stdout)
        self.assertIn("All three shims are in use.",result.stdout)
        self.assertEqual(result.stdout.count("Both drops reached their own outlets!"),3)
        self.assertIn("Drop 1: B1 → B2 → B3 → A3 → A4 (home; wants A4)",result.stdout)
        self.assertTrue(result.stdout.endswith("Drop 2: D1 → C1 → C2 (pooled; wants E5)\n> "))


if __name__ == "__main__":
    unittest.main()
