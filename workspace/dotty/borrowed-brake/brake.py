"""Slide across the cold depot with one reusable brake."""
from collections import deque
import argparse
import json

DIRECTIONS={"N":(-1,0),"E":(0,1),"S":(1,0),"W":(0,-1)}
SLIDES=tuple(DIRECTIONS)
ACTIONS=SLIDES+tuple("P"+d for d in SLIDES)
LEVEL=("..##.X.#", ".A.##...", "#......#", "S.B....#", "....#...", "..#.....")


class Yard:
    def __init__(self,rows):
        self.rows=tuple(rows)
        assert all(len(row)==len(rows[0]) for row in rows)
        symbols={k:[] for k in "SABX"}
        self.floor=set()
        for r,row in enumerate(rows):
            for c,ch in enumerate(row):
                assert ch in "#.SABX"
                if ch!="#":
                    self.floor.add((r,c))
                if ch in symbols:
                    symbols[ch].append((r,c))
        assert all(len(loc)==1 for loc in symbols.values())
        self.start,self.a,self.b,self.exit=(symbols[k][0] for k in "SABX")
        self.initial=(self.start,None,0)

    def won(self,state):
        at,marker,tickets=state
        return at==self.exit and marker is None and tickets==3

    def step(self,state,action):
        if action not in ACTIONS or self.won(state):
            return None
        at,marker,tickets=state
        dr,dc=DIRECTIONS[action[-1]]
        ahead=(at[0]+dr,at[1]+dc)
        if ahead not in self.floor:
            return None
        if action.startswith("P"):
            return (at,(ahead,bool(dr)),tickets) if marker is None else None
        while ahead in self.floor:
            at=ahead
            if marker is not None and marker==(at,not bool(dr)):
                marker=None
                break
            ahead=at[0]+dr,at[1]+dc
        return at,marker,tickets | (1 if at==self.a else 2 if at==self.b else 0)

    def search(self,actions=ACTIONS):
        path={self.initial:()}
        ways={self.initial:1}
        q=deque([self.initial])
        goals=[]
        while q:
            s=q.popleft()
            if self.won(s):
                goals.append(s)
                continue
            for action in actions:
                n=self.step(s,action)
                if n is None:
                    continue
                depth=len(path[s])+1
                if n not in path:
                    path[n]=(*path[s],action)
                    ways[n]=ways[s]
                    q.append(n)
                elif len(path[n])==depth:
                    ways[n]+=ways[s]
        return path,ways,goals

    def display(self,state):
        at,marker,tickets=state
        copy=[list(row) for row in self.rows]
        copy[self.start[0]][self.start[1]]="."
        for flag,(r,c) in ((1,self.a),(2,self.b)):
            if tickets&flag:
                copy[r][c]="."
        if marker is not None:
            (r,c),vertical=marker
            copy[r][c]="h" if vertical else "v"
        copy[at[0]][at[1]]="@"
        return "\n".join(map("".join,copy))


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--audit",action="store_true",help="enumerate shortest routes (spoilers)")
    args=cli.parse_args()
    yard=Yard(LEVEL)
    if args.audit:
        paths,ways,goals=yard.search()
        win=min(goals,key=lambda s:len(paths[s]))
        print(json.dumps({"states":len(paths),"shortest":paths[win],"ways":ways[win]}))
        return
    s=yard.initial
    past=[]
    print("BORROWED BRAKE")
    print("Slide N/E/S/W. PN/PE/PS/PW place the brake one square away.")
    print("The brake catches only across the placement axis. h catches E/W; v catches N/S.")
    print("You pick it back up when it stops you. Land on A and B, then X with the brake.")
    print("U undo · R reset · Q quit")
    while True:
        print(yard.display(s))
        print(f"Tickets: {'A' if s[2]&1 else '–'} {'B' if s[2]&2 else '–'} | Brake: {'carried' if s[1] is None else 'placed'} | Moves: {len(past)}")
        if yard.won(s):
            print("Depot cleared.")
            return
        try:
            action=input("> ").strip().upper()
        except EOFError:
            return
        if action=="Q":
            return
        if action=="U":
            if past:
                s=past.pop()
            continue
        if action=="R":
            s=yard.initial
            past.clear()
            continue
        n=yard.step(s,action)
        if n is None:
            print("That move is blocked.")
            continue
        past.append(s)
        s=n


if __name__=="__main__":
    main()
