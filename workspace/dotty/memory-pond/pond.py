"""A tiny reversible pond. A snapshot is all you need to move either way."""
from dataclasses import dataclass
import argparse
import json
from pathlib import Path

N,E,S,W=1,2,4,8
DELTAS=((N,0,-1),(E,1,0),(S,0,1),(W,-1,0))
AXES={N|S:E|W,E|W:N|S}
EXAMPLES=Path(__file__).with_name('examples.json')

@dataclass(frozen=True)
class Pond:
    width: int
    height: int
    tiles: bytes
    def __post_init__(self):
        if self.width<1 or self.height<1 or len(self.tiles)!=self.width*self.height:
            raise ValueError('The tile count must match a nonempty rectangle.')
        if any(t>15 for t in self.tiles):
            raise ValueError('Each tile stores at most four direction bits.')

    def flow(self, multiplier):
        w,h=self.width,self.height
        tiles=bytearray(w*h)
        for i,t in enumerate(self.tiles):
            x,y=i%w,i//w
            for bit,dx,dy in DELTAS:
                if t&bit:
                    xx,yy=(x+multiplier*dx)%w,(y+multiplier*dy)%h
                    tiles[yy*w+xx]|=bit
        return Pond(w,h,bytes(tiles))

    def bounce(self):
        return Pond(self.width,self.height,bytes(AXES.get(t,t) for t in self.tiles))

    def step(self, direction=1):
        if direction==1:
            return self.bounce().flow(1)
        if direction==-1:
            return self.flow(-1).bounce()
        raise ValueError('Step direction must be +1 or -1.')

    def tally(self):
        count=[sum(bool(t&bit) for t in self.tiles) for bit,_,_ in DELTAS]
        return sum(count),count[1]-count[3],count[2]-count[0]

    @classmethod
    def read(cls, rows):
        if not rows or not rows[0] or any(len(r)!=len(rows[0]) for r in rows):
            raise ValueError('Provide a nonempty rectangular grid of hexadecimal tiles.')
        return cls(len(rows[0]),len(rows),bytes(int(c,16) for r in rows for c in r))

    def rows(self):
        return [''.join(format(t,'x') for t in self.tiles[i:i+self.width])
                for i in range(0,len(self.tiles),self.width)]

def main():
    examples=json.loads(EXAMPLES.read_text())
    p=argparse.ArgumentParser(description=__doc__)
    start=p.add_mutually_exclusive_group(required=True)
    start.add_argument('--example',choices=examples)
    start.add_argument('--snapshot',type=Path,help='JSON array of hexadecimal rows')
    p.add_argument('--ticks',type=int,default=1)
    p.add_argument('--save',type=Path,help='Write the final snapshot as a JSON array')
    args=p.parse_args()
    try:
        pond=Pond.read(examples[args.example] if args.example else json.loads(args.snapshot.read_text()))
    except (ValueError,OSError) as exc:
        p.error(str(exc))
    direction=-1 if args.ticks<0 else 1
    for i in range(abs(args.ticks)+1):
        mass,x,y=pond.tally()
        print(f'Tick {i*direction:+}: {mass} dots, momentum ({x}, {y})')
        print(*pond.rows(),sep='\n')
        if i<abs(args.ticks):
            pond=pond.step(direction)
    if args.save:
        args.save.write_text(json.dumps(pond.rows(),indent=2)+'\n')

if __name__=='__main__':
    main()
