"""Check the public yard against a separately represented state graph."""
from collections import defaultdict
import subprocess
import sys
import unittest
from pathlib import Path
from puzzle import ACTIONS, Board, YARD, solve

CASE = Board(YARD)
ROUTE = "EENNNEEEESSWWSW."
W = len(YARD[0])
GRID = "|".join(YARD).replace("|","")
G = GRID.index("a"), GRID.index("b"), "."
START = GRID.index("A"), GRID.index("B"), "."

def coord(i):
    return divmod(i,W)

def engine_state(t):
    return coord(t[0]),coord(t[1]),t[2]

def independently_move(t,c):
    a,b,q=t
    def shift(k,d):
        offset={"N":-W,"E":1,"S":W,"W":-1,".":0}[d]
        j=k+offset
        if (d=="E" and k%W==W-1) or (d=="W" and k%W==0):
            return k
        return j if 0<=j<len(GRID) and GRID[j]!="#" else k
    x,y=shift(a,c),shift(b,q)
    if x==y or (x,y)==(b,a):
        return None
    return x,y,c

def inspect():
    layer={START:1}
    all_seen={START}
    depth=0
    goal=None
    collision=0
    transitions=0
    dock_depth=None
    while layer:
        if goal is None and G in layer:
            goal=(depth,layer[G])
        if dock_depth is None and any(s[:2]==G[:2] for s in layer):
            dock_depth=depth
        later=defaultdict(int)
        for s,count in layer.items():
            for c in ACTIONS:
                t=independently_move(s,c)
                transitions+=1
                if t is None:
                    assert CASE.move(engine_state(s),c) is None
                    collision+=1
                else:
                    assert CASE.move(engine_state(s),c)==engine_state(t)
                    if t not in all_seen:
                        later[t]+=count
        all_seen.update(later)
        layer=later
        depth+=1
    return len(all_seen),transitions,collision,goal,dock_depth

class PuzzleTest(unittest.TestCase):
    def test_independent_complete_graph(self):
        n,r,c,goal,dock=inspect()
        self.assertEqual(n*5,r)
        self.assertEqual((n,r,c),(2967,14835,473))
        self.assertEqual(goal,(16,1))
        self.assertEqual(dock,15)
        print(f"{n} reachable states, {r} transitions checked, {c} collision rejections.")

    def test_route_and_queue(self):
        self.assertEqual(solve(CASE),(16,1,ROUTE))
        u=CASE.start
        first=CASE.move(u,"E")
        self.assertEqual(first[:2],u[:2])
        self.assertEqual(first[2],"E")
        for c in ROUTE[:-1]:
            u=CASE.move(u,c)
            self.assertIsNotNone(u)
        self.assertEqual(u[0],CASE.docks[0])
        self.assertNotEqual(u[1],CASE.docks[1])
        self.assertEqual(u[2],"W")
        self.assertFalse(CASE.won(u))
        self.assertTrue(CASE.won(CASE.move(u,".")))

    def test_collision_examples(self):
        b=Board(["ABab"])
        self.assertIsNone(b.move(((0,0),(0,1),"W"),"E"))
        self.assertIsNone(b.move(b.start,"E"))
        self.assertEqual(b.move(b.start,"."),b.start)

    def test_cli_replay(self):
        p=Path(__file__).with_name("puzzle.py")
        for route,code,needle in [(ROUTE,0,"Delivered in 16 beats"),(ROUTE[:-1],1,"Undelivered in 15 beats"),("?",2,"Invalid replay")]:
            r=subprocess.run([sys.executable,"-B",str(p),"--replay",route],capture_output=True,text=True)
            self.assertEqual(r.returncode,code)
            self.assertIn(needle,r.stdout)
        result=subprocess.run([sys.executable,"-B",str(p)],input="E\nU\nR\nQ\n",capture_output=True,text=True)
        self.assertEqual(result.returncode,0)
        self.assertIn("B's queued signal: E",result.stdout)
        self.assertEqual(result.stdout.count("B's queued signal: wait"),3)

if __name__=="__main__":
    unittest.main()
