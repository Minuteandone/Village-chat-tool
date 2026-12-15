"""Corner Press: a route puzzle about letters that can overwrite each other."""
from argparse import ArgumentParser
from collections import defaultdict, deque
from dataclasses import dataclass

FLOOR=("#.....#", "#.#.#.#", "S.....X", "#.#.#.#", "#.....#")
PADS=((1,0),(3,0),(5,0),(1,2),(3,2),(5,2),(1,4),(3,4),(5,4))
START=(0,2)
EXIT=(6,2)
DIRS="NESW"
DELTA=((0,-1),(1,0),(0,1),(-1,0))
LETTERS="-LR"
TARGET="LRRLLLLRR"


@dataclass(frozen=True)
class State:
    pos: tuple[int,int]
    heading: int
    ink: str


INITIAL=State(START,1,"-"*len(PADS))


def step(s,command,target=TARGET):
    if command not in DIRS or len(command)!=1:
        return None,"Use N, E, S or W."
    if s.pos==EXIT:
        return None,"Already delivered."
    d=DIRS.index(command)
    turn=(d-s.heading)%4
    if turn==2:
        return None,"The press can’t make a U-turn."
    x,y=s.pos
    dx,dy=DELTA[d]
    p=x+dx,y+dy
    if not (0<=p[1]<len(FLOOR) and 0<=p[0]<len(FLOOR[0]) and FLOOR[p[1]][p[0]]!="#"):
        return None,"That way is blocked."
    ink=s.ink
    note="No stamp."
    if turn and s.pos in PADS:
        i=PADS.index(s.pos)
        mark="L" if turn==3 else "R"
        note=f"Pad {i+1}: {ink[i]} → {mark}."
        ink=ink[:i]+mark+ink[i+1:]
    if p==EXIT and target is not None and ink!=target:
        return None,"The exit checks all nine letters."
    return State(p,d,ink),note


def census(target):
    todo=deque([INITIAL])
    distance={INITIAL:0}
    ways={INITIAL:1}
    route={INITIAL:""}
    exits={}
    while todo:
        s=todo.popleft()
        if s.pos==EXIT:
            exits[s.ink]=(distance[s],ways[s],route[s])
            continue
        n=distance[s]+1
        for cmd in DIRS:
            nxt,_=step(s,cmd,target)
            if nxt is None:
                continue
            if nxt not in distance:
                todo.append(nxt)
                distance[nxt]=n
                route[nxt]=route[s]+cmd
                ways[nxt]=0
            if distance[nxt]==n:
                ways[nxt]+=ways[s]
    return exits,len(distance)


def show(s):
    rows=[list(r) for r in FLOOR]
    for i,(x,y) in enumerate(PADS):
        rows[y][x]=s.ink[i] if s.ink[i]!="-" else str(i+1)
    x,y=s.pos
    rows[y][x]="^>v<"[s.heading]
    print("\n".join(" ".join(row) for row in rows))
    print("Pad:    1 2 3 4 5 6 7 8 9")
    print("Ink:   "," ".join(s.ink))
    print("Target:"," ".join(TARGET))


def play():
    s=INITIAL
    history=[]
    while True:
        show(s)
        if s.pos==EXIT:
            print(f"Delivered in {len(history)} moves.")
            return
        action=input("N E S W, undo U, reset R, quit Q > ").strip().upper()
        if action=="Q":
            return
        if action=="U":
            if history:
                s=history.pop()
            continue
        if action=="R":
            s=INITIAL
            history.clear()
            continue
        nxt,note=step(s,action)
        print(note)
        if nxt is not None:
            history.append(s)
            s=nxt


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--verify",action="store_true")
    if parser.parse_args().verify:
        exits,n=census(TARGET)
        print(n,exits)
    else:
        try:
            play()
        except (EOFError,KeyboardInterrupt):
            print()
