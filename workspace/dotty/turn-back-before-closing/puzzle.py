"""Carry three seals out of a hall without leaving a turnstile reversed."""
from argparse import ArgumentParser
from collections import deque
from string import ascii_uppercase

SIDE=4
START,EXIT="A","P"
SEALS="EHM"
HALLS=[('A', 'B'), ('B', 'C'), ('C', 'G'), ('F', 'G'), ('F', 'J'), ('J', 'K'), ('K', 'L'), ('L', 'P'), ('O', 'P')]
GATES=[('B', 'F'), ('D', 'C'), ('H', 'D'), ('F', 'E'), ('L', 'H'), ('J', 'I'), ('I', 'M'), ('O', 'K'), ('M', 'N')]
DIRS={"N":(-1,0),"E":(0,1),"S":(1,0),"W":(0,-1)}
ROOMS=ascii_uppercase[:SIDE*SIDE]


def position(room):
    return divmod(ROOMS.index(room),SIDE)


def neighbor(room,direction):
    y,x=position(room)
    dy,dx=DIRS[direction]
    y+=dy;x+=dx
    return ROOMS[y*SIDE+x] if 0<=y<SIDE and 0<=x<SIDE else None


class Floor:
    def __init__(self,halls,gates,seals=SEALS):
        self.halls=tuple(tuple(e) for e in halls)
        self.gates=tuple(tuple(e) for e in gates)
        self.seals=seals
        self.full=(1<<len(seals))-1
        self.edges={}
        for n,e in enumerate(self.halls+self.gates):
            u,v=e
            assert v in [neighbor(u,d) for d in DIRS]
            assert (u,v) not in self.edges and (v,u) not in self.edges
            bit=0 if n<len(self.halls) else 1<<(n-len(self.halls))
            self.edges[u,v]=(bit,False)
            self.edges[v,u]=(bit,True)

    def start(self):
        return START,0,0

    def move(self,state,direction):
        u,gates,seals=state
        v=neighbor(u,direction)
        edge=self.edges.get((u,v))
        if edge is None:
            return None
        bit,is_back=edge
        if bit and bool(gates&bit)!=is_back:
            return None
        if v in self.seals:
            seals|=1<<self.seals.index(v)
        return v,gates^bit,seals

    def won(self,state):
        return state==(EXIT,0,self.full)

    def picture(self,state):
        current,flips,seals=state
        diagram=[[" " for _ in range(3*SIDE-2)] for _ in range(2*SIDE-1)]
        for room in ROOMS:
            y,x=position(room)
            diagram[2*y][3*x]="@" if room==current else room
        for j,(u,v) in enumerate(self.halls+self.gates):
            y,x=position(u)
            yy,xx=position(v)
            if j<len(self.halls):
                arrow="─" if y==yy else "│"
            else:
                if flips & (1<<(j-len(self.halls))):
                    y,x,yy,xx=yy,xx,y,x
                arrow=">" if xx>x else "<" if xx<x else "v" if yy>y else "^"
            diagram[y+yy][(3*x+3*xx)//2]=arrow
        return "\n".join("".join(line).rstrip() for line in diagram)


def search(floor):
    initial=floor.start()
    queue=deque([initial])
    distance={initial:0}
    count={initial:1}
    sample={initial:""}
    goal=None
    while queue:
        u=queue.popleft()
        if floor.won(u):
            goal=u
            break
        for d in DIRS:
            v=floor.move(u,d)
            if v is None:
                continue
            n=distance[u]+1
            if v not in distance:
                distance[v]=n
                count[v]=0
                sample[v]=sample[u]+d
                queue.append(v)
            if distance[v]==n:
                count[v]+=count[u]
    return (distance[goal],count[goal],sample[goal]) if goal is not None else None


def reference(floor,state,direction):
    # Slow path represents gates as directed corridors, rather than flip bits.
    room,arrows,found=state
    v=neighbor(room,direction)
    if v is None:
        return None
    if (room,v) in arrows:
        arrows=frozenset((arrows-{(room,v)})|{(v,room)})
    elif (room,v) not in floor.halls and (v,room) not in floor.halls:
        return None
    return v,arrows,found|({v} if v in floor.seals else set())


def convert(floor,s):
    u,gates,seals=s
    arrows=frozenset(edge[::-1] if gates&(1<<i) else edge for i,edge in enumerate(floor.gates))
    found=frozenset(v for i,v in enumerate(floor.seals) if seals&(1<<i))
    return u,arrows,found


def verify(floor):
    initial=floor.start()
    queue=deque([initial])
    seen={initial}
    graph={}
    while queue:
        s=queue.popleft()
        edges=graph[s]=[]
        for d in DIRS:
            next_state=floor.move(s,d)
            slow=reference(floor,convert(floor,s),d)
            assert slow==(convert(floor,next_state) if next_state is not None else None),(s,d)
            if next_state is not None:
                edges.append(next_state)
                if next_state not in seen:
                    seen.add(next_state)
                    queue.append(next_state)
    steps,count,route=search(floor)
    # Independently count exact-length walks without filtering by visited depth.
    walks={initial:1}
    for n in range(steps+1):
        wins=sum(num for s,num in walks.items() if floor.won(s))
        assert wins==(1 if n==steps else 0),(n,wins)
        new={}
        for s,num in walks.items():
            for nxt in graph[s]:
                new[nxt]=new.get(nxt,0)+num
        walks=new
    assert (steps,count)==(16,1)
    class ExitWithoutReset(Floor):
        def won(self,s):
            return s[0]==EXIT and s[2]==self.full
    short=search(ExitWithoutReset(floor.halls,floor.gates,floor.seals))
    assert short is not None and short[0]==14
    print("Leaving the turnstiles reversed would save two moves.")
    print(f"{len(seen):,} reachable states; {len(seen)*4:,} move checks; one shortest route in {steps} moves.")
    return route


def play(floor):
    history=[floor.start()]
    print("A to P. Collect every seal and leave every arrow pointing as it did at the start.")
    print("Arrows flip after crossing. Lines are open halls. Commands: N E S W, undo, reset, quit.")
    while True:
        state=history[-1]
        print(floor.picture(state))
        room,gates,seals=state
        left=" ".join(s for i,s in enumerate(floor.seals) if not seals&(1<<i)) or "none"
        print(f"Room {room}. Seals left: {left}. Reversed turnstiles: {gates.bit_count()}. Moves: {len(history)-1}.")
        if floor.won(state):
            print("All seals delivered. The hall looks exactly as it did before.")
        try:
            command=input("> ").strip().upper()
        except (EOFError,KeyboardInterrupt):
            return
        if command=="QUIT":
            return
        if command=="UNDO":
            if len(history)>1:
                history.pop()
            continue
        if command=="RESET":
            history=[floor.start()]
            continue
        if command in DIRS and not floor.won(state):
            state=floor.move(state,command)
            if state is not None:
                history.append(state)
                continue
        print("No move there.")


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--verify",action="store_true")
    ap.add_argument("--solution",action="store_true")
    args=ap.parse_args()
    floor=Floor(HALLS,GATES)
    if args.verify or args.solution:
        route=verify(floor)
        if args.solution:
            print(route)
    else:
        play(floor)
