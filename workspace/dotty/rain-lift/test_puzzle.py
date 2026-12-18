from collections import defaultdict
from itertools import permutations
import json
import unittest

from puzzle import DATA, DIRECTIONS, Room, scan
from catch_order import scan_orders

ROOMS=json.loads(DATA.read_text())


def microstep(room,s,direction):
    """Move a single cell per beat, based on occupancy at start of the beat."""
    dx,dy=DIRECTIONS[direction]
    while True:
        next_=list(s)
        for i,(x,y) in enumerate(s):
            dest=(x+dx,y+dy)
            if s[i]!=room.goal[i] and dest in room.cells and dest not in s:
                next_[i]=dest
        t=tuple(next_)
        if t==s:
            return t
        s=t


def reverse(room,states):
    previous=defaultdict(list)
    for s in states:
        for a in DIRECTIONS:
            t=microstep(room,s,a)
            if t!=s:
                previous[t].append(s)
    q=[room.goal]
    distance={q[0]:0}
    count={q[0]:1}
    for t in q:
        for s in previous[t]:
            if s not in distance:
                distance[s]=distance[t]+1
                count[s]=0
                q.append(s)
            if distance[s]==distance[t]+1:
                count[s]+=count[t]
    return distance.get(room.start),count.get(room.start,0)


class RainLift(unittest.TestCase):
    def test_occupancy_and_routes(self):
        cases=0
        for name,expected in [('practice',('SENW',22)),('freight',('WSESWNWNESESW',33)),('sorting',('ENWSENWSEN',46))]:
            with self.subTest(name=name):
                r=Room(tuple(ROOMS[name]))
                states=list(permutations(r.cells,2))
                for s in states:
                    for a in DIRECTIONS:
                        self.assertEqual(r.step(s,a),microstep(r,s,a),(s,a))
                        cases+=1
                route, size=expected
                self.assertEqual(scan(r),(route,1,size))
                self.assertEqual(reverse(r,states),(len(route),1))
        self.assertEqual(cases,4432)

    def test_sorting_has_two_catch_orders(self):
        r=Room(tuple(ROOMS['sorting']))
        states=list(permutations(r.cells,2))
        # Independently walk backwards over microstep edges, rejecting only
        # first-catch edges that don't match the requested order.
        for order, route in [('A','ENWSENWNESWNES'),('B','ENWSENWSEN'),('AB',None)]:
            parent=defaultdict(list)
            for st in states:
                for d in DIRECTIONS:
                    t=microstep(r,st,d)
                    if t==st:
                        continue
                    prior=any(st[i]==r.goal[i] for i in range(2))
                    caught=''.join(c for i,c in enumerate('AB') if t[i]==r.goal[i])
                    if not prior and caught and caught!=order:
                        continue
                    parent[t].append(st)
            q=[r.goal]
            distances={r.goal:0}
            counts={r.goal:1}
            for t in q:
                for st in parent[t]:
                    if st not in distances:
                        distances[st]=distances[t]+1
                        counts[st]=0
                        q.append(st)
                    if distances[st]==distances[t]+1:
                        counts[st]+=counts[t]
            observed=scan_orders(r).get(order)
            if route is None:
                self.assertIsNone(observed)
                self.assertNotIn(r.start,distances)
            else:
                self.assertEqual(observed,(route,1))
                self.assertEqual((distances[r.start],counts[r.start]),(len(route),1))

    def test_freight_uses_caught_drop_as_a_stop(self):
        r=Room(tuple(ROOMS['freight']))
        route=scan(r)[0]
        s=r.start
        uses=[]
        for a in route:
            t=r.step(s,a)
            dx,dy=DIRECTIONS[a]
            for i,(x,y) in enumerate(t):
                if t[i]!=r.goal[i] and t[i]!=s[i] and (x+dx,y+dy)==s[1-i]==r.goal[1-i]:
                    uses.append((i,a))
            s=t
        self.assertTrue(uses)
        self.assertEqual(s,r.goal)

    def test_foreign_wick_does_not_catch(self):
        room=Room(('Ab.B','..a.'))
        self.assertEqual(room.trace(room.start,'E')[0],((0,0),(1,0),(2,0)))
        self.assertEqual(room.trace(room.start,'W')[1][-1],(1,0))
        self.assertEqual(room.step(((0,0),(1,0)),'S')[1],(1,0))


if __name__=='__main__':
    unittest.main()
