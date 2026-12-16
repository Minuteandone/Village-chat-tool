"""Return five two-sided tiles to their front-face order."""
import argparse
from collections import deque
import json

TARGET="ABCDE"
START="eacdB"
PRACTICE="EcbaD"
MOVES=("L","R","F")
HELP="L: roll left. R: roll right. F: flip the first three as a packet. U: undo. X: reset. Q: quit."


def step(state,move):
    if move=="L":
        return state[1:]+state[0]
    if move=="R":
        return state[-1]+state[:-1]
    if move=="F":
        return state[2::-1].swapcase()+state[3:]
    raise ValueError(move)


def search(start):
    distance={start:0}
    paths={start:1}
    first={start:""}
    pending=deque([start])
    while pending:
        s=pending.popleft()
        for move in MOVES:
            n=step(s,move)
            depth=distance[s]+1
            if n not in distance:
                distance[n]=depth
                paths[n]=0
                first[n]=first[s]+move
                pending.append(n)
            if distance[n]==depth:
                paths[n]+=paths[s]
    return distance,paths,first


def show(state,hist):
    face=lambda c:c.upper()+("+" if c.isupper() else "−")
    cells=list(map(face,state))
    print("Flip window:", " ".join(cells[:3]), "|", " ".join(cells[3:]))
    print("Moves:",len(hist))
    if state==TARGET:
        print("Tray sorted. Undo or reset to try again.")


def play(start):
    hist=[]
    state=start
    print("TURN THREE")
    print("Goal: A+ B+ C+ D+ E+. Plus is front; minus is back.")
    print("The window is fixed. F reverses the three tiles AND turns each face over.")
    print(HELP)
    show(state,hist)
    while True:
        try:
            choice=input("> ").strip().upper()
        except (EOFError,KeyboardInterrupt):
            print()
            return
        if choice=="Q":
            return
        if choice=="U":
            if hist:
                state=hist.pop()
            else:
                print("Nothing to undo.")
        elif choice=="X":
            state=start
            hist.clear()
        elif choice in MOVES:
            if state==TARGET:
                print("Already sorted.")
            else:
                hist.append(state)
                state=step(state,choice)
        else:
            print(HELP)
        show(state,hist)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--practice",action="store_true")
    p.add_argument("--audit",action="store_true",help="show a shortest route (spoiler)")
    args=p.parse_args()
    start=PRACTICE if args.practice else START
    if args.audit:
        d,w,f=search(start)
        print(json.dumps(dict(reachable=len(d),moves=d[TARGET],shortest_routes=w[TARGET],route=f[TARGET])))
    else:
        play(start)
