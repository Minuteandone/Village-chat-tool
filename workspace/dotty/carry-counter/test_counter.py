from itertools import product
from pathlib import Path
import subprocess
import sys
import unittest

from counter import ACTIONS, GOAL, MODS, PRACTICE, START, routes, step

def table_model(s, key):
    """Independent description: a table of sparse coordinate updates."""
    l,m,r,c=s
    out=list(s)
    if key=='C':
        if m not in {3,5}:return None
        out[3]=1-c
        return tuple(out)
    a,b,carry,scatter,delta = (
        (0,2,(4,2)[c],(2,0)[c],1) if key=='L' else
        (2,0,(0,2)[c],(6,5)[c],-1))
    out[a]=(out[a]+1)%MODS[a]
    if out[a]==carry:
        out[1]=(m+delta)%7
        if out[1]==scatter:
            out[b]=(out[b]+1)%MODS[b]
    return tuple(out)

def forward(start, allowed=ACTIONS):
    """Build distance layers with counts, not a reverse index."""
    layers={start:1}
    visited=set()
    for i in range(420):
        if GOAL in layers:return i,layers[GOAL]
        visited.update(layers)
        nxt={}
        for s,n in layers.items():
            for k in allowed:
                t=table_model(s,k)
                if t is not None and t not in visited:nxt[t]=nxt.get(t,0)+n
        if not nxt:return None,0
        layers=nxt
    raise AssertionError('graph too large')

class CounterTest(unittest.TestCase):
    def test_whole_state_graph(self):
        d,ways,_=routes()
        states=list(product(*(range(m) for m in MODS)))
        self.assertEqual(len(d),420)
        for s in states:
            for k in ACTIONS:self.assertEqual(step(s,k)[0],table_model(s,k))
            self.assertEqual((d[s],ways[s]),forward(s))
    def test_terminal_routes(self):
        d,ways,p=routes()
        self.assertEqual((d[START],ways[START],p[START]),(15,1,'CLRRRRRCLLLLLLL'))
        self.assertEqual((d[PRACTICE],ways[PRACTICE],p[PRACTICE]),(3,1,'RLL'))
        self.assertEqual(forward(START,'LR'),(18,3576))
        for start,opt in [(START,[]),(PRACTICE,['--practice'])]:
            args=[sys.executable,'-B',str(Path(__file__).with_name('counter.py'))]+opt
            raw=subprocess.run(args,input='\n'.join(p[start])+'\n',check=True,text=True,capture_output=True).stdout
            self.assertIn('Counter zeroed.',raw)
            self.assertIn(f'{d[start]} steps',raw)

if __name__=='__main__':
    unittest.main()
