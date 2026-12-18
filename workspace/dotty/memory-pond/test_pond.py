import json
import random
from unittest import TestCase
from census import census
from pond import Pond, EXAMPLES

class PondTest(TestCase):
    def test_flow_collision_and_reversal(self):
        t=Pond.read(json.loads(EXAMPLES.read_text())['crossing'])
        a=t.step()
        self.assertEqual(a.rows()[2],'0000a0000')
        b=a.step()
        self.assertEqual(b.rows()[1],'000010000')
        self.assertEqual(b.rows()[3],'000040000')
        self.assertEqual(b.step(-1).step(-1),t)

    def test_flow_wrap(self):
        t=Pond.read(json.loads(EXAMPLES.read_text())['seam'])
        self.assertEqual(t.step().rows()[2],'a00000000')
        self.assertEqual(t.step().step(-1),t)

    def test_triple_does_not_bounce(self):
        t=Pond.read(['b'])
        self.assertEqual(t.step(),t)

    def test_larger_snapshots(self):
        rng=random.Random(1306)
        for w,h in ((1,5),(6,1),(3,4),(10,7)):
            for _ in range(64):
                p=Pond(w,h,bytes(rng.randrange(16) for _ in range(w*h)))
                q=p
                for i in range(17):
                    moved=q.step()
                    self.assertEqual(moved.step(-1),q)
                    self.assertEqual(moved.tally(),p.tally())
                    q=moved
                for i in range(17):
                    q=q.step(-1)
                self.assertEqual(q,p)

    def test_exhaustive_cycle_census(self):
        from pathlib import Path
        expected=json.loads(Path(__file__).with_name('cycles.json').read_text())
        self.assertEqual(census(),expected)
