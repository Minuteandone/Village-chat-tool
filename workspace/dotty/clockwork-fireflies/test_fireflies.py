import json
from itertools import product
from pathlib import Path
import unittest
from fireflies import COUNT, LIMIT, classify, report, step

def independent(state):
    """Recompute candidate thresholds from the original state and flash mask."""
    n=len(state)
    adjacency=[(1<<((i-1)%n))|(1<<((i+1)%n)) for i in range(n)]
    mask=0
    waves=[]
    while True:
        newly=tuple(i for i,p in enumerate(state) if not (mask>>i)&1
                    and p+1+(adjacency[i]&mask).bit_count()>=LIMIT)
        if not newly:
            result=tuple(0 if mask & (1<<i) else p+1+(adjacency[i]&mask).bit_count()
                         for i,p in enumerate(state))
            return result,tuple(waves)
        mask |= sum(1<<i for i in newly)
        waves.append(newly)

class FireflyTest(unittest.TestCase):
    def test_exhaustive_transition_and_orbit(self):
        states=list(product(range(LIMIT),repeat=COUNT))
        table={s:independent(s) for s in states}
        for s,(after,waves) in table.items():
            self.assertEqual(step(s),(after,waves))
            reflected,refw=table[s[::-1]]
            self.assertEqual(after[::-1],reflected)
            self.assertEqual(tuple(tuple(sorted(COUNT-1-i for i in w)) for w in waves),refw)
            # Functional-graph lookup using only the independent transitions.
            seen=set()
            x=s
            while x not in seen and len(set(x))!=1:
                seen.add(x)
                x=table[x][0]
            expected=len(seen) if len(set(x))==1 else None
            self.assertEqual(classify(s),expected)
        self.assertEqual(len(table),15625)

    def test_witness_and_checked_in_census(self):
        now=report()
        clean=json.loads(json.dumps(now))
        self.assertEqual(clean,json.loads(Path(__file__).with_name('census.json').read_text()))
        self.assertEqual((now['nonuniform_cycle_count'],now['mixed_histograms']), (9534,128))
        a,b=now['pair']['sync_example'],now['pair']['cycle_example']
        self.assertEqual(sorted(a),sorted(b))
        self.assertEqual(classify(a),10)
        self.assertIsNone(classify(b))
        self.assertEqual([f['waves'] for f in now['cycling']['frames'][3:]],
                         [(),((4,5),),((2,3),),((0,1),)])

if __name__=='__main__':
    unittest.main()
