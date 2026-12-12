"""Pocket Sounding: a no-clock cave navigated by written echoes."""
import argparse
from collections import deque
from dataclasses import dataclass, field

CAVE = (
    "#########",
    "#S..#..X#",
    "#.#...#.#",
    "#.#.#.#.#",
    "#A..#...#",
    "###.###.#",
    "#...B...#",
    "#########",
)
VECTORS = {"north":(-1,0), "east":(0,1), "south":(1,0), "west":(0,-1)}
SHORT = {name[0]:name for name in VECTORS}
PLACES = {(y,x):tile for y,row in enumerate(CAVE)
          for x,tile in enumerate(row) if tile!="#"}
START, = (pos for pos,val in PLACES.items() if val=="S")
TARGETS = frozenset(pos for pos,val in PLACES.items() if val in "AB")
EXIT, = (pos for pos,val in PLACES.items() if val=="X")
PINGS, HEARTS = 6, 3


def coord(pos):
    y,x=pos
    return chr(ord("A")+x-1)+str(y)


def advance(pos, direction):
    y,x=pos
    dy,dx=VECTORS[direction]
    return y+dy,x+dx


def ray(pos, direction):
    line=[]
    probe=advance(pos,direction)
    while probe in PLACES:
        line.append(probe)
        probe=advance(probe,direction)
    return line


@dataclass
class Game:
    pos: tuple = START
    pings: int = PINGS
    hearts: int = HEARTS
    found: set = field(default_factory=set)
    log: list = field(default_factory=list)
    done: bool = False

    def status(self):
        return (f"{coord(self.pos)}. Hearts: {self.hearts}/{HEARTS}. "
                f"Pings: {self.pings}/{PINGS}. Tokens: {len(self.found)}/2.")

    def ping(self):
        if not self.pings:
            return "No pings left."
        self.pings-=1
        lines=[f"Echo from {coord(self.pos)}:"]
        for d in VECTORS:
            cells=ray(self.pos,d)
            objects=[]
            for n,p in enumerate(cells,1):
                if p in TARGETS-self.found:
                    objects.append(f"token at {n}")
                if p==EXIT:
                    objects.append(f"exit at {n}")
            if cells:
                interval=f"{len(cells)} clear before wall"
            else:
                interval="wall immediately"
            if objects:
                interval+="; "+", ".join(objects)
            lines.append(f"{d.title()}: {interval}.")
        receipt="\n".join(lines)
        self.log.append(receipt)
        return receipt

    def walk(self,direction):
        pos=advance(self.pos,direction)
        if pos not in PLACES:
            self.hearts-=1
            if not self.hearts:
                self.done=True
                return "Wall. No hearts left. Reset to try again."
            return "Wall. You stayed where you were."
        self.pos=pos
        if pos in TARGETS-self.found:
            self.found.add(pos)
            return f"Picked up token {len(self.found)} of 2."
        if pos==EXIT:
            if self.found==TARGETS:
                self.done=True
                return "Out of the cave with both tokens."
            return "This is the exit, but you still need both tokens."
        return f"Moved {direction}."

    def act(self,command):
        command=command.lower().strip()
        if command=="journal":
            return "\n\n".join(reversed(self.log)) if self.log else "No echoes recorded yet."
        if command=="status":
            return self.status()
        if command=="help":
            return "N/E/S/W to move, P or ping, journal, status, reset, quit."
        if self.done:
            return "The run is over. Reset to try again."
        if command in {"p","ping"}:
            return self.ping()
        if command in SHORT or command in VECTORS:
            return self.walk(SHORT.get(command,command))
        return "Unknown command. Type help for controls."


def verify():
    # Cross-check each ray against row/column slices, in order of distance.
    for y,x in PLACES:
        row=CAVE[y]
        col="".join(r[x] for r in CAVE)
        backward_n=col[:y][::-1]
        backward_w=row[:x][::-1]
        compass=(backward_n,row[x+1:],col[y+1:],backward_w)
        for name,strip in zip(VECTORS,compass):
            actual="".join(PLACES[p] for p in ray((y,x),name))
            assert actual==strip.split("#")[0],((y,x),name,actual)
    g=Game()
    # Each stretch can be authorized by that stretch's echo, with no guessing.
    for segment in ("sss","ee","ss","eeee","nnnnn"):
        receipt=g.act("ping")
        direction=SHORT[segment[0]]
        assert f"{direction.title()}: {len(segment)} clear" in receipt
        for c in segment:
            g.act(c)
    assert (g.done,g.hearts,g.pings,g.found,g.pos)==(True,3,1,TARGETS,EXIT)
    assert g.act("n")=="The run is over. Reset to try again."
    assert g.log[0].startswith("Echo from A1:") and "token at 3" in g.log[0]
    assert g.log[-1].startswith("Echo from G6:") and "exit at 5" in g.log[-1]
    assert g.act("journal").startswith("Echo from G6:")
    h=Game()
    for _ in range(PINGS):
        h.act("p")
    assert h.act("p")=="No pings left." and len(h.log)==PINGS and h.hearts==HEARTS
    for _ in range(HEARTS):
        h.act("n")
    assert h.done and h.pos==START and h.hearts==0
    locked=Game(pos=EXIT)
    assert "still need" in locked.act("w") + locked.act("e") and not locked.done
    # Full-knowledge minimum over cave position and the set of stamped tokens.
    queue=deque([(START,frozenset(),0)])
    seen={(START,frozenset())}
    while queue:
        pos,found,distance=queue.popleft()
        if pos==EXIT and found==TARGETS:
            break
        for name in VECTORS:
            dst=advance(pos,name)
            flag=found|(TARGETS&{dst})
            if dst in PLACES and (dst,flag) not in seen:
                seen.add((dst,flag))
                queue.append((dst,flag,distance+1))
    else:
        raise AssertionError("no exit route")
    assert distance==16,distance
    print(f"{len(PLACES)*4} echo rays checked. Shortest route: {distance} moves.")
    print("Verified a route guided entirely by five echoes, with all three hearts.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--verify",action="store_true")
    mode.add_argument("--moves",help="replay space-separated commands (including ping)")
    args=parser.parse_args()
    if args.verify:
        verify()
        return
    g=Game()
    print("Pocket Sounding. Collect both tokens and find the exit.")
    print(g.act("help"))
    print(g.status())
    commands=iter(args.moves.split()) if args.moves is not None else None
    while True:
        try:
            raw=next(commands) if commands is not None else input("> ")
        except (EOFError,StopIteration):
            return
        command=raw.strip().lower()
        if command=="quit":
            return
        if command=="reset":
            g=Game()
        else:
            print(g.act(command))
        if command!="status":
            print(g.status())


if __name__=="__main__":
    main()
