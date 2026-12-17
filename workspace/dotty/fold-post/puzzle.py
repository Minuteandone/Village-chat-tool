"""Fold Post: one set of arrows for two couriers."""
from collections import deque
from dataclasses import dataclass
import argparse
import json
from pathlib import Path

MOVES = {'N':(0,-1),'E':(1,0),'S':(0,1),'W':(-1,0)}
ACTIONS = (*MOVES, 'F')

@dataclass(frozen=True)
class Room:
    left: tuple[str, ...]
    right: tuple[str, ...]

    @staticmethod
    def locate(board, mark):
        return next((x,y) for y,row in enumerate(board) for x,c in enumerate(row) if c==mark)

    @property
    def start(self):
        return self.locate(self.left,'A'), self.locate(self.right,'B'), False

    @property
    def goal(self):
        return self.locate(self.left,'X'), self.locate(self.right,'Y'), False

    def cell(self, board, pos):
        x,y=pos
        return board[y][x] if 0<=y<len(board) and 0<=x<len(board[y]) else '#'

    def step(self,state,action):
        a,b,folded=state
        if action=='F':
            return (a,b,not folded) if self.cell(self.left,a)=='H' else None
        dx,dy=MOVES[action]
        ax,ay=a
        bx,by=b
        na=(ax+dx,ay+dy)
        nb=(bx+(-dx if folded else dx),by+dy)
        if self.cell(self.left,na)=='#':na=a
        if self.cell(self.right,nb)=='#':nb=b
        nxt=(na,nb,folded)
        return nxt if nxt!=state else None

    def draw(self,state):
        a,b,f=state
        def tray(board,pos,mark):
            return [''.join(mark if (x,y)==pos else '.' if c in 'AB' else c
                            for x,c in enumerate(row)) for y,row in enumerate(board)]
        return '\n'.join(l+'   '+r for l,r in zip(tray(self.left,a,'A'),tray(self.right,b,'B')))+(
            '\nFolded: B reverses east and west.' if f else '\nFlat: both read the same arrows.')

def rooms():
    data=json.loads(Path(__file__).with_name('rooms.json').read_text())
    return {name:Room(tuple(a),tuple(b)) for name,(a,b) in data.items()}

def solve(room):
    """BFS, retaining multiplicities from all equal-depth parents."""
    q=deque([room.start])
    depth={room.start:0}; ways={room.start:1}; route={room.start:''}
    while q:
        s=q.popleft()
        for action in ACTIONS:
            n=room.step(s,action)
            if n is None:continue
            d=depth[s]+1
            if n not in depth:
                depth[n]=d;ways[n]=0;route[n]=route[s]+action;q.append(n)
            if depth[n]==d:ways[n]+=ways[s]
    return route.get(room.goal),ways.get(room.goal,0),len(depth)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('room',nargs='?',default='sorting_room',choices=rooms())
    ap.add_argument('--steps',help='Replay a string of N/E/S/W/F commands')
    ap.add_argument('--solve',action='store_true',help='Show the shortest route and count')
    args=ap.parse_args()
    r=rooms()[args.room]
    if args.solve:
        route,count,states=solve(r)
        print(f"{route}: {len(route)} moves, {count} shortest routes, {states} reachable states")
        return
    history=[r.start]
    def apply(actions):
        for a in actions.strip().upper():
            if a=='U':
                if len(history)>1: history.pop()
            elif a=='R':
                del history[1:]
            elif a in ACTIONS:
                new=r.step(history[-1],a)
                if new is None:print(f'{a} blocked; no move spent.')
                else:history.append(new)
            else:
                print(f'Unknown command: {a}')
        print(r.draw(history[-1]))
        print(f"Moves: {len(history)-1}"+(' · Delivered!' if history[-1]==r.goal else ''))
    apply('')
    if args.steps is not None:
        apply(args.steps);return
    print('N/E/S/W move, F folds at H, U undo, R restart, Q quit.')
    while True:
        try:cmd=input('> ')
        except (EOFError,KeyboardInterrupt):break
        if cmd.strip().upper()=='Q':break
        apply(cmd)

if __name__=='__main__':
    main()
