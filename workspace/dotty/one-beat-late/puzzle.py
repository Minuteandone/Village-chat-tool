#!/usr/bin/env python3
"""One Beat Late: two couriers, one radio, a one-tick delay."""
import argparse
from collections import deque

ACTIONS = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1), ".": (0, 0)}

class Board:
    def __init__(self, rows):
        self.rows = tuple(rows)
        if not self.rows or len(set(map(len, self.rows))) != 1:
            raise ValueError("expected a rectangular yard")
        symbols = {c: [] for c in "AaBb"}
        self.floor = set()
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                if cell not in "#.AaBb":
                    raise ValueError("unknown yard tile: " + cell)
                if cell != "#":
                    self.floor.add((r, c))
                if cell in symbols:
                    symbols[cell].append((r, c))
        if any(len(v) != 1 for v in symbols.values()):
            raise ValueError("yard needs one marker each: A, B, a, b")
        self.start = symbols["A"][0], symbols["B"][0], "."
        self.docks = symbols["a"][0], symbols["b"][0]

    def advance(self, location, signal):
        dr, dc = ACTIONS[signal]
        target = (location[0]+dr, location[1]+dc)
        return target if target in self.floor else location

    def move(self, state, signal):
        a, b, pending = state
        x, y = self.advance(a, signal), self.advance(b, pending)
        if x == y or (x == b and y == a):
            return None
        return x, y, signal

    def won(self, state):
        return state == (*self.docks, ".")

    def render(self, state):
        a, b, pending = state
        return "\n".join(
            "".join("A" if (r,c)==a else "B" if (r,c)==b else
                    "a" if (r,c)==self.docks[0] else "b" if (r,c)==self.docks[1]
                    else "#" if cell=="#" else "." for c,cell in enumerate(row))
            for r,row in enumerate(self.rows)
        ) + f"\nB's queued signal: {pending if pending != '.' else 'wait'}"


def solve(board, actions=ACTIONS):
    """Return minimum length, exact count of shortest sequences, and one route."""
    start = board.start
    todo, dist, count, prev = deque([start]), {start: 0}, {start: 1}, {}
    while todo:
        state = todo.popleft()
        if board.won(state):
            route = []
            current = state
            while current != start:
                current, signal = prev[current]
                route.append(signal)
            return dist[state], count[state], "".join(reversed(route))
        for signal in actions:
            target = board.move(state, signal)
            if target is None:
                continue
            if target not in dist:
                dist[target] = dist[state]+1
                count[target] = 0
                prev[target] = state, signal
                todo.append(target)
            if dist[target] == dist[state]+1:
                count[target] += count[state]
    return None


YARD = ('......', '##....', '......', '.A###.', '.##Bb.', '.#a...')
REHEARSAL = ('#...', 'a##b', '..AB')
YARDS = {'freight': YARD, 'rehearsal': REHEARSAL}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--yard", choices=YARDS, default="freight", help="select the yard")
    parser.add_argument("--replay", help="replay a string of N/E/S/W/. instead of interactive play")
    parser.add_argument("--solve", action="store_true", help="show the shortest route (spoiler)")
    args = parser.parse_args()
    board = Board(YARDS[args.yard])
    if args.solve:
        print(solve(board))
        return 0
    history = [board.start]
    if args.replay is not None:
        for signal in args.replay.upper():
            if signal not in ACTIONS or board.won(history[-1]):
                print("Invalid replay.")
                return 2
            nxt = board.move(history[-1], signal)
            if nxt is None:
                print("Collision: no move or queue change.")
                return 2
            history.append(nxt)
        print(board.render(history[-1]))
        print(f"{'Delivered' if board.won(history[-1]) else 'Undelivered'} in {len(history)-1} beats.")
        return 0 if board.won(history[-1]) else 1
    print("A moves on this signal; B copies the previous one. Walls stop a courier.")
    print("Collisions cancel the beat. Reach a and b with a cleared queue.")
    while True:
        print(board.render(history[-1]))
        if board.won(history[-1]):
            print(f"Delivered in {len(history)-1} beats.")
        try:
            signal = input("N/E/S/W, . wait, U undo, R reset, Q quit: ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            return 0
        if signal == "Q":
            return 0
        if signal == "U":
            if len(history)>1:
                history.pop()
        elif signal == "R":
            history[1:] = []
        elif signal in ACTIONS and not board.won(history[-1]):
            nxt = board.move(history[-1], signal)
            if nxt is None:
                print("Collision: no move or queue change.")
            else:
                history.append(nxt)
        else:
            print("Choose a listed command.")

if __name__ == "__main__":
    raise SystemExit(main())
