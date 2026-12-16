"""Compare the terminal puzzle with a signed-permutation implementation."""
from collections import deque
from itertools import permutations,product
import subprocess
import sys
from pathlib import Path
from tray import MOVES, PRACTICE, START, TARGET, search, step

HERE=Path(__file__).resolve().parent
NAME="ABCDE"
INVERSE={"L":"R","R":"L","F":"F"}


def sign(s):
    return tuple((NAME.index(c.upper())+1)*(1 if c.isupper() else -1) for c in s)


def signed_step(s,move):
    # Route from source slots into destination slots, before changing the face.
    pos={"L":[4,0,1,2,3],"R":[1,2,3,4,0],"F":[2,1,0,3,4]}[move]
    result=[None]*5
    for i,j in enumerate(pos):
        result[j]=-s[i] if move=="F" and i<3 else s[i]
    return tuple(result)


def invariant(s):
    inversions=sum(abs(a)>abs(b) for i,a in enumerate(s) for b in s[i+1:])
    backwards=sum(a<0 for a in s)
    return (inversions+backwards)%2


def distances_from_goal():
    goal=sign(TARGET)
    distance={goal:0}
    q=deque([goal])
    while q:
        state=q.popleft()
        for move in MOVES:
            nbr=signed_step(state,INVERSE[move])
            if nbr not in distance:
                distance[nbr]=distance[state]+1
                q.append(nbr)
    return distance


def terminal(route,start,switch=()):
    reset_to=start[0].upper()+("+" if start[0].isupper() else "−")
    commands=["U","L","U","R","X",*route,"F","U",route[-1],"Q"]
    proc=subprocess.run([sys.executable,"-B",str(HERE/"tray.py"),*switch],
                        input="\n".join(commands)+"\n",text=True,capture_output=True,check=True)
    out=proc.stdout
    assert "Nothing to undo." in out and out.count("Tray sorted.")==3
    assert out.count(f"Flip window: {reset_to} ")>=4
    assert "Already sorted." in out
    assert f"Moves: {len(route)-1}" in out
    assert out.rstrip().endswith(">")
    assert not proc.stderr


def check():
    distances=distances_from_goal()
    candidates={tuple(a*b for a,b in zip(order,directions))
                for order in permutations(range(1,6))
                for directions in product((-1,1),repeat=5)}
    assert len(candidates)==3840
    assert set(distances)=={s for s in candidates if invariant(s)==0}
    def ways(s):
        counts={sign(TARGET):1}
        for n in sorted(distances,key=distances.get):
            if distances[n]==0:
                continue
            counts[n]=sum(counts[t] for move in MOVES
                if distances[t:=signed_step(n,move)]==distances[n]-1)
        return counts[s]
    for start,length,switch in ((START,16,()),(PRACTICE,2,("--practice",))):
        d,w,f=search(start)
        assert set(map(sign,d))==set(distances)
        assert len(d)==1920 and d[TARGET]==distances[sign(start)]==length
        assert w[TARGET]==ways(sign(start))==1
        terminal(f[TARGET],start,switch)
    for s in search(TARGET)[0]:
        for m in MOVES:
            t=step(s,m)
            assert sign(t)==signed_step(sign(s),m) and step(t,INVERSE[m])==s
    assert sum(b<0 for b in sign("aBCDE"))==1 and sign("aBCDE") not in distances
    print("1,920 reachable states, 5,760 transitions. Parity class exact; one shortest 16-move route and one two-move practice route.")


if __name__=="__main__":
    check()
