from collections import defaultdict, deque
from itertools import product
import unittest
from puzzle import ACTIONS, Room, rooms, solve

def reverse_proof(room, actions=ACTIONS):
    """Build incoming edges across every physically possible pair of cells."""
    lead=defaultdict(list)
    def cells(board):
        return [(x,y) for y,line in enumerate(board) for x,c in enumerate(line) if c!='#']
    for a,b,fold in product(cells(room.left),cells(room.right),(False,True)):
        s=(a,b,fold)
        for action in actions:
            n=room.step(s,action)
            if n is not None:lead[n].append(s)
    q=deque([room.goal]); depth={room.goal:0}; count={room.goal:1}
    while q:
        s=q.popleft()
        for p in lead[s]:
            d=depth[s]+1
            if p not in depth:
                depth[p]=d;count[p]=0;q.append(p)
            if d==depth[p]:count[p]+=count[s]
    return depth.get(room.start),count.get(room.start,0)

class FoldPostTest(unittest.TestCase):
    def test_two_search_directions_and_route(self):
        for name,moves,states in [('practice',5,305),('sorting_room',19,1009)]:
            with self.subTest(name=name):
                r=rooms()[name]
                path,n,s=solve(r)
                self.assertEqual((len(path),n,s),(moves,1,states))
                self.assertEqual(reverse_proof(r),(moves,1))
                self.assertEqual(reverse_proof(r,tuple('NESW')),(None,0) if name=='sorting_room' else (6,3))
                cur=r.start
                for a in path:
                    cur=r.step(cur,a)
                    self.assertIsNotNone(cur)
                self.assertEqual(cur,r.goal)

    def test_bump_and_fold(self):
        room=Room(('AHX',),('B.Y',))
        a,b,f=room.start
        self.assertIsNone(room.step((a,b,f),'W'))
        self.assertIsNone(room.step((a,b,f),'F'))
        h=room.step((a,b,f),'E')
        self.assertEqual(h,((1,0),(1,0),False))
        fold=room.step(h,'F')
        self.assertEqual(fold,((1,0),(1,0),True))
        self.assertEqual(room.step(fold,'E'),((2,0),(0,0),True))
        self.assertEqual(room.step(((2,0),(1,0),False),'E'),((2,0),(2,0),False))
        self.assertNotEqual(((2,0),(2,0),True),room.goal)

if __name__=='__main__':
    unittest.main()
