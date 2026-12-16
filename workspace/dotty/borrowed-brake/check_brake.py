"""Separate ray-table search and a command-line playthrough."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from brake import ACTIONS, LEVEL, Yard

EXPECTED=("S","E","N","PS","W","S","E","E","S","PN","W","N","E","E","S","E","N","W","N")
ROWS=len(LEVEL)
COLS=len(LEVEL[0])
board="".join(LEVEL)
floor={i for i,ch in enumerate(board) if ch!="#"}


def rays():
    table={}
    for i in floor:
        r,c=divmod(i,COLS)
        sequence={
            "N":[j*COLS+c for j in range(r-1,-1,-1)],
            "S":[j*COLS+c for j in range(r+1,ROWS)],
            "W":[r*COLS+j for j in range(c-1,-1,-1)],
            "E":[r*COLS+j for j in range(c+1,COLS)]}
        for d,ray in sequence.items():
            edge=next((j for j,k in enumerate(ray) if k not in floor),len(ray))
            table[i,d]=ray[:edge]
    return table


def run():
    table=rays()
    start=(board.index("S"),None,"",0)
    goal=(board.index("X"),None,"",3)
    fringe={start:1}
    reached=set(fringe)
    at_goal=None
    depth=0
    while fringe:
        if goal in fringe:
            at_goal=depth,fringe[goal]
        nxt=Counter()
        for (cell,stop,catch,ticket),count in fringe.items():
            if (cell,stop,catch,ticket)==goal:
                continue
            for direction in "NESW":
                line=table[cell,direction]
                if not line:
                    continue
                options=[]
                if stop is None:
                    options.append((cell,line[0],"EW" if direction in "NS" else "NS",ticket))
                hits=direction in catch and stop in line
                end=stop if hits else line[-1]
                stamp={"A":1,"B":2}.get(board[end],0)
                options.append((end,None if hits else stop,"" if hits else catch,ticket | stamp))
                for n in options:
                    if n not in reached:
                        nxt[n]+=count
        reached.update(nxt)
        fringe=nxt
        depth+=1
    assert at_goal==(19,1)
    return reached


def check():
    yard=Yard(LEVEL)
    alt=run()
    path,ways,goals=yard.search()
    assert not yard.search(ACTIONS[:4])[2]
    assert len(goals)==1 and path[goals[0]]==EXPECTED and ways[goals[0]]==1
    def flatten(cell):
        return cell[0]*COLS+cell[1]
    normalized=set()
    for cell,marker,tickets in path:
        pos,axis=(None,"") if marker is None else (flatten(marker[0]),"EW" if marker[1] else "NS")
        normalized.add((flatten(cell),pos,axis,tickets))
    assert normalized==alt and len(alt)==5814
    state=yard.initial
    picked=[]
    for move in EXPECTED:
        n=yard.step(state,move)
        if state[1] is not None and n[1] is None:
            picked.append(n[0])
        state=n
    assert yard.won(state) and len(set(picked))==2
    seq="\n".join((EXPECTED[0],"U",*EXPECTED))+"\n"
    proc=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("brake.py"))],input=seq,text=True,
                        capture_output=True,check=True)
    assert "Depot cleared." in proc.stdout and "Moves: 19" in proc.stdout
    print("5,814 states match; one shortest 19-move route, two distinct brake catches, undo and terminal win verified.")


if __name__=="__main__":
    check()
