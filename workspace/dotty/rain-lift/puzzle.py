"""Rain in the Lift: tilt both drops, let matching wicks catch them."""
import argparse
from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path

DIRECTIONS={'N':(0,-1),'E':(1,0),'S':(0,1),'W':(-1,0)}
DATA=Path(__file__).with_name('rooms.json')


@dataclass(frozen=True)
class Room:
    rows: tuple

    def __post_init__(self):
        if (not self.rows or not self.rows[0] or
            any(len(r)!=len(self.rows[0]) for r in self.rows) or
            set(''.join(self.rows))-set('#.ABab') or
            any(sum(r.count(c) for r in self.rows)!=1 for c in 'ABab')):
            raise ValueError('Provide a rectangle with exactly one each of A, B, a, b.')
        cells={(x,y):c for y,row in enumerate(self.rows) for x,c in enumerate(row) if c!='#'}
        by_label={c:p for p,c in cells.items()}
        object.__setattr__(self,'cells',cells)
        object.__setattr__(self,'start',(by_label['A'],by_label['B']))
        object.__setattr__(self,'goal',(by_label['a'],by_label['b']))

    def trace(self,s,a):
        """Settle the front drop first; return both paths, including starts."""
        dx,dy=DIRECTIONS[a]
        p=list(s)
        paths=[[q] for q in p]
        for i in sorted(range(2),key=lambda j:-(s[j][0]*dx+s[j][1]*dy)):
            while p[i]!=self.goal[i]:
                x,y=p[i]
                q=(x+dx,y+dy)
                if q not in self.cells or q==p[1-i]:
                    break
                p[i]=q
                paths[i].append(q)
        return tuple(tuple(path) for path in paths)

    def step(self,s,a):
        return tuple(path[-1] for path in self.trace(s,a))

    def draw(self,s):
        def cell(x,y,c):
            if (x,y) in s:
                i=s.index((x,y))
                return 'AB'[i]+('*' if (x,y)==self.goal[i] else ' ')
            return ('.' if c in 'AB' else c)+' '
        return '\n'.join(' '.join(cell(x,y,c) for x,c in enumerate(row)).rstrip() for y,row in enumerate(self.rows))


def scan(room):
    q=deque([room.start])
    distance={room.start:0}
    routes={room.start:''}
    counts={room.start:1}
    while q:
        s=q.popleft()
        for a in DIRECTIONS:
            t=room.step(s,a)
            if t==s:
                continue
            if t not in distance:
                distance[t]=distance[s]+1
                counts[t]=0
                routes[t]=routes[s]+a
                q.append(t)
            if distance[t]==distance[s]+1:
                counts[t]+=counts[s]
    return routes.get(room.goal),counts.get(room.goal,0),len(distance)


def main():
    rooms=json.loads(DATA.read_text())
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('room',choices=rooms)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument('--solve',action='store_true')
    modes.add_argument('--replay')
    args=p.parse_args()
    r=Room(tuple(rooms[args.room]))
    if args.solve:
        print(*scan(r))
        return
    history=[r.start]
    if args.replay is not None:
        for a in args.replay.upper():
            if a not in DIRECTIONS or history[-1]==r.goal or (s:=r.step(history[-1],a))==history[-1]:
                p.error(f'Invalid tilt {a} at move {len(history)}')
            history.append(s)
        print(r.draw(history[-1]))
        print(f'{len(history)-1} tilts; '+('both caught' if history[-1]==r.goal else 'not caught'))
        return
    while True:
        print(r.draw(history[-1]),f'\n{len(history)-1} tilts')
        if history[-1]==r.goal:
            print('Both drops caught.')
            return
        try:
            a=input('N/E/S/W, U undo, R reset, Q quit: ').strip().upper()
        except EOFError:
            return
        if a=='Q':
            return
        if a=='U':
            if len(history)>1:
                history.pop()
        elif a=='R':
            history[:]=[r.start]
        elif a in DIRECTIONS and (s:=r.step(history[-1],a))!=history[-1]:
            history.append(s)
        else:
            print('No change; no tilt spent.')


if __name__=='__main__':
    main()
