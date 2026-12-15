"""Independent corridor search and terminal route replay for Corner Press."""
from collections import Counter
from heapq import heappop, heappush
from press import TARGET, INITIAL, EXIT, census, step

# Junctions linked by whole corridors. Left/right are indices in NESW order.
EDGES={
    1:{1:(2,2),2:(4,2)}, 2:{1:(3,2),2:(5,2),3:(1,2)},
    3:{2:(6,2),3:(2,2)}, 4:{0:(1,2),1:(5,2),2:(7,2),3:(0,1)},
    5:{0:(2,2),1:(6,2),2:(8,2),3:(4,2)}, 6:{0:(3,2),1:(10,1),2:(9,2),3:(5,2)},
    7:{0:(4,2),1:(8,2)}, 8:{0:(5,2),1:(9,2),3:(7,2)},
    9:{0:(6,2),3:(8,2)}, 0:{1:(4,1)}, 10:{}
}
GOAL=sum(" LR".index(c)*3**i for i,c in enumerate(TARGET))


def corridors(immutable=False):
    first=(0,1,0)
    dist={first:0}
    ways=Counter({first:1})
    heap=[(0,first)]
    while heap:
        cost,s=heappop(heap)
        if cost!=dist[s]:
            continue
        node,bearing,ink=s
        if node==10 and ink==GOAL:
            return cost,ways[s]
        for facing,(dst,length) in EDGES[node].items():
            curve=(facing-bearing)%4
            if curve==2:
                continue
            color=1 if curve==3 else 2
            changed=ink
            if curve and 1<=node<=9:
                power=3**(node-1)
                old=ink//power%3
                if immutable and old not in (0,color):
                    continue
                changed=ink+(color-old)*power
            nxt=(dst,facing,changed)
            n=cost+length
            if n<dist.get(nxt,10**9):
                dist[nxt]=n
                ways[nxt]=0
                heappush(heap,(n,nxt))
            if dist[nxt]==n:
                ways[nxt]+=ways[s]


if __name__=="__main__":
    exits,n=census(TARGET)
    distance,ways,route=exits[TARGET]
    assert len(exits)==1
    assert (distance,ways)==corridors()==(30,1)
    assert corridors(immutable=True) is None
    assert n==44921, n
    s=INITIAL
    assert step(s,"W")[0] is None
    for command in "EEEEE":
        s,_=step(s,command)
    assert step(s,"E")[0] is None
    s=INITIAL
    corrections=0
    for command in route:
        nxt,_=step(s,command)
        corrections+=sum(a!=b and a!="-" for a,b in zip(s.ink,nxt.ink))
        s=nxt
    assert s.pos==EXIT and s.ink==TARGET and corrections==5
    assert step(s,"E")[0] is None
    print(f"{n:,} legal states; one shortest route ({distance} moves): {route}")
    print(f"{corrections} overwrites on the shortest route; no solution without overwriting.")
