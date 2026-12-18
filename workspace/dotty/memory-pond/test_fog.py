from collections import defaultdict
from itertools import product
from unittest import TestCase
from fog import Case, load
from pond import Pond

def reference_tally(tiles):
    dirs=tuple(i for tile in tiles
               for i,c in enumerate(f'{tile:04b}'[::-1]) if c=='1')
    return len(dirs),dirs.count(1)-dirs.count(3),dirs.count(2)-dirs.count(0)

def previous_reference(w,h,now):
    turn={'0101':'1010','1010':'0101'}
    streams=((0,0,-1),(1,1,0),(2,0,1),(3,-1,0))
    prior=[]
    for y in range(h):
        for x in range(w):
            occupancy=[bool(now[((y+dy)%h)*w+(x+dx)%w]&(1<<i))
                       for i,dx,dy in streams]
            raw=''.join('1' if v else '0' for v in reversed(occupancy))
            prior.append(int(turn.get(raw,raw),2))
    return tuple(prior)

class FogTest(TestCase):
    def test_only_surviving_one_tile_ambiguity(self):
        signatures=defaultdict(list)
        for t in range(16):
            signatures[reference_tally([t])].append(t)
        self.assertEqual([v for v in signatures.values() if len(v)>1],[[5,10]])
        p=Case('A missing tile',['?'],(2,0,0),())
        self.assertEqual([v for v,*_ in p.assignments()],['5','a'])

    def test_every_fill_against_independent_previous_tile(self):
        audited=0
        expected={'count':(1,['6']),'ambiguous':(2,['5','a']),
                  'witness':(2,['a']),'two-holes':(18,['aa'])}
        for name,case in load().items():
            w,h=len(case.rows[0]),len(case.rows)
            known=''.join(case.rows)
            computed={}
            for replacement in product(range(16),repeat=known.count('?')):
                choices=iter(replacement)
                tiles=tuple(next(choices) if c=='?' else int(c,16) for c in known)
                audited+=1
                if reference_tally(tiles)!=case.totals:
                    continue
                past=previous_reference(w,h,tiles)
                code=''.join(format(v,'x') for v in replacement)
                computed[code]=tuple(past[(y-1)*w+x-1]==int(v,16)
                                     for x,y,v in case.earlier)
            observed={}
            for code,passed,now,past in case.assignments():
                self.assertEqual(past.step(),now)
                observed[code]=passed
            self.assertEqual(observed,computed)
            self.assertEqual((len(observed),[k for k,v in observed.items() if all(v)]),expected[name])
            if name=='two-holes':
                self.assertEqual([sum(p[i] for p in observed.values()) for i in range(2)],[9,9])
        self.assertEqual(audited,304)
