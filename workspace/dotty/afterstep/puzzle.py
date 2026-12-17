"""Afterstep: a maze whose turnplates flip on departure."""
import argparse
from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path

DIRECTIONS = dict(N=(0,-1), E=(1,0), S=(0,1), W=(-1,0))
DATA = Path(__file__).with_name("rooms.json")


@dataclass(frozen=True)
class Room:
    rows: tuple

    def __post_init__(self):
        if (not self.rows or not self.rows[0] or
            any(len(r) != len(self.rows[0]) for r in self.rows) or
            set(''.join(self.rows)) - set('#.SG|-') or
            any(sum(r.count(c) for r in self.rows) != 1 for c in 'SG')):
            raise ValueError("Room needs a rectangular map with exactly one S and G")
        points = {(x, y): c for y, row in enumerate(self.rows) for x, c in enumerate(row) if c != '#'}
        plates = {p: i for i, p in enumerate(p for p, c in points.items() if c in '|-')}
        object.__setattr__(self, 'points', points)
        object.__setattr__(self, 'plates', plates)
        object.__setattr__(self, 'start', (next(p for p, c in points.items() if c == 'S'),
                                          sum(1 << i for p, i in plates.items() if points[p] == '|')))
        object.__setattr__(self, 'goal', next(p for p, c in points.items() if c == 'G'))

    def step(self, state, action, turn=True):
        p, mask = state
        dx, dy = DIRECTIONS[action]
        q = (p[0] + dx, p[1] + dy)
        if q not in self.points:
            return None
        if p in self.plates:
            bit = 1 << self.plates[p]
            if bool(mask & bit) != bool(dy):
                return None
            if turn:
                mask ^= bit
        return q, mask

    def draw(self, state):
        p, mask = state
        def show(x, y, c):
            q = (x,y)
            if q in self.plates:
                c = '|' if mask & (1 << self.plates[q]) else '-'
                return {'|':'↕','-':'↔'}[c] if q == p else c
            return '@' if q == p else c
        return '\n'.join(' '.join(show(x,y,c) for x,c in enumerate(row)) for y,row in enumerate(self.rows))


def solve(room, turn=True):
    """Return first shortest route, number of shortest routes, and state count."""
    q = deque([room.start])
    distance = {room.start: 0}
    ways = {room.start: 1}
    route = {room.start: ''}
    best, count = None, 0
    while q:
        s = q.popleft()
        if s[0] == room.goal:
            if best is None:
                best = route[s]
            if distance[s] == len(best):
                count += ways[s]
        for a in DIRECTIONS:
            t = room.step(s, a, turn)
            if t is None:
                continue
            if t not in distance:
                distance[t] = distance[s] + 1
                route[t] = route[s] + a
                ways[t] = 0
                q.append(t)
            if distance[t] == distance[s] + 1:
                ways[t] += ways[s]
    return best, count, len(distance)


def main():
    rooms = json.loads(DATA.read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('room', choices=rooms)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--solve', action='store_true')
    mode.add_argument('--replay')
    args = parser.parse_args()
    room = Room(tuple(rooms[args.room]))
    if args.solve:
        print(*solve(room))
        return
    history = [room.start]
    if args.replay is not None:
        for a in args.replay.upper():
            if a not in DIRECTIONS or history[-1][0] == room.goal:
                parser.error(f"Unexpected action {a!r}")
            next_ = room.step(history[-1], a)
            if next_ is None:
                parser.error(f"Blocked action {a} at move {len(history)}")
            history.append(next_)
        print(room.draw(history[-1]))
        print(f"{len(history)-1} moves; {'exit reached' if history[-1][0] == room.goal else 'not at exit'}")
        return
    while True:
        print(room.draw(history[-1]), f"\n{len(history)-1} moves")
        if history[-1][0] == room.goal:
            print("Exit reached.")
            return
        try:
            a = input("N/E/S/W, U undo, R reset, Q quit: ").strip().upper()
        except EOFError:
            return
        if a == 'Q':
            return
        if a == 'U':
            if len(history) > 1:
                history.pop()
        elif a == 'R':
            history[:] = [room.start]
        elif a in DIRECTIONS and (t := room.step(history[-1], a)) is not None:
            history.append(t)
        else:
            print("Blocked; no move or turn.")


if __name__ == '__main__':
    main()
