"""Recover erased tile codes from conservation and an earlier view."""
from argparse import ArgumentParser
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
from pond import Pond

CASES=Path(__file__).with_name('fog_cases.json')

@dataclass(frozen=True)
class Case:
    title: str
    rows: list
    totals: tuple
    earlier: tuple
    def assignments(self):
        if not self.rows or not self.rows[0] or any(len(r)!=len(self.rows[0]) for r in self.rows):
            raise ValueError('The fogged snapshot must be rectangular.')
        width,height=len(self.rows[0]),len(self.rows)
        flat=''.join(self.rows)
        holes=tuple(i for i,c in enumerate(flat) if c=='?')
        if len(holes) not in (1,2):
            raise ValueError('Provide one or two fogged tiles (?).')
        if any(not (1<=x<=width and 1<=y<=height) or len(c)!=1 for x,y,c in self.earlier):
            raise ValueError('Earlier clues must name a one-based tile and one hex digit.')
        clues=[((y-1)*width+x-1,int(c,16)) for x,y,c in self.earlier]
        base=bytearray(int(c,16) if c!='?' else 0 for c in flat)
        for values in product(range(16),repeat=len(holes)):
            for i,v in zip(holes,values):
                base[i]=v
            candidate=Pond(width,height,bytes(base))
            if candidate.tally()!=self.totals:
                continue
            past=candidate.step(-1)
            passes=tuple(past.tiles[i]==v for i,v in clues)
            yield ''.join(format(v,'x') for v in values), passes, candidate, past

def load():
    return {k:Case(v['title'],v['rows'],tuple(v['totals']),tuple(v['earlier']))
            for k,v in json.loads(CASES.read_text()).items()}

def main():
    cases=load()
    p=ArgumentParser(description=__doc__)
    p.add_argument('case',choices=cases)
    p.add_argument('--solve',action='store_true',help='Reveal all remaining assignments and their predecessors')
    args=p.parse_args()
    spec=cases[args.case]
    print(spec.title, '\n'+ '\n'.join(spec.rows))
    n,x,y=spec.totals
    print(f'{n} arrows; momentum ({x}, {y}); east and south are positive.')
    for col,row,v in spec.earlier:
        print(f'One tick earlier, column {col}, row {row} was {v}.')
    if args.solve:
        options=list(spec.assignments())
        print(f'{len(options)} assignments after conservation.')
        for code, passes, candidate, past in options:
            if all(passes):
                print('Fog tiles (row order): '+code+'; preceding snapshot:')
                print(*past.rows(),sep='\n')

if __name__=='__main__':
    main()
