"""Umbrella Relay: a dry-footed two-courier terminal puzzle."""
import argparse
from collections import deque
from heapq import heappop, heappush

PUZZLE = """
~b:#~.
.~#:#B
A.:.#.
.:~..a
.#~~~#
"""
DIRS = dict(N=(0, -1), E=(1, 0), S=(0, 1), W=(-1, 0))


class Board:
    def __init__(self, lines):
        self.lines = lines.split()
        if not self.lines or len(set(map(len, self.lines))) != 1:
            raise ValueError("Expected a rectangular board.")
        self.width = len(self.lines[0])
        self.cells = "".join(self.lines)
        if set(self.cells) - set("#.~:ABab") or any(self.cells.count(c) != 1 for c in "ABab"):
            raise ValueError("Use exactly one each of A, B, a, b and valid terrain.")
        self.start = (self.cells.index("A"), self.cells.index("B"), 0)
        self.goal = (self.cells.index("a"), self.cells.index("b"), 1)
        self.adj = []
        for i in range(len(self.cells)):
            x, y = i % self.width, i // self.width
            self.adj.append({d: (y + dy) * self.width + x + dx
                             for d, (dx, dy) in DIRS.items()
                             if 0 <= x + dx < self.width and 0 <= y + dy < len(self.lines)})

    def moves(self, state, *, narrow=True):
        a, b, holder = state
        for who, here, other in ((0, a, b), (1, b, a)):
            for direction, dest in self.adj[here].items():
                tile = self.cells[dest]
                if dest == other or tile == "#":
                    continue
                if tile == "~" and who != holder:
                    continue
                if tile == ":" and (who == holder or not narrow):
                    continue
                yield "AB"[who] + direction, (dest, b, holder) if who == 0 else (a, dest, holder)
        if b in self.adj[a].values() and self.cells[a] not in "~:" and self.cells[b] not in "~:":
            yield "P", (a, b, 1 - holder)

    def search(self, *, narrow=True):
        """Return one shortest route, its multiplicity, and the whole reachable graph size."""
        queue = deque([self.start])
        distance = {self.start: 0}
        ways = {self.start: 1}
        back = {}
        while queue:
            s = queue.popleft()
            for action, t in self.moves(s, narrow=narrow):
                if t not in distance:
                    distance[t] = distance[s] + 1
                    ways[t] = 0
                    back[t] = (s, action)
                    queue.append(t)
                if distance[t] == distance[s] + 1:
                    ways[t] += ways[s]
        if self.goal not in back:
            return None, 0, len(distance)
        route, s = [], self.goal
        while s != self.start:
            s, action = back[s]
            route.append(action)
        return tuple(reversed(route)), ways[self.goal], len(distance)

    def fewest_passes(self):
        """Find the least number of passes over all routes, ignoring their length."""
        best = {self.start: 0}
        queue = [(0, self.start)]
        while queue:
            cost, s = heappop(queue)
            if cost != best[s]:
                continue
            if s == self.goal:
                return cost
            for action, t in self.moves(s):
                next_cost = cost + (action == "P")
                if t not in best or next_cost < best[t]:
                    best[t] = next_cost
                    heappush(queue, (next_cost, t))
        return None

    def display(self, state):
        a, b, holder = state
        cells = list(self.cells.replace("A", ".").replace("B", "."))
        cells[a], cells[b] = "A", "B"
        print("\n".join(" ".join(cells[i:i+self.width]) for i in range(0, len(cells), self.width)))
        print("Umbrella: " + "AB"[holder])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--verify", action="store_true", help="show proof counts and a solution (spoilers)")
    args = p.parse_args()
    board = Board(PUZZLE)
    if args.verify:
        route, ways, count = board.search()
        print(f"{count} reachable states; {len(route)} actions; {ways} shortest routes.")
        print(f"Fewest handoffs on any route: {board.fewest_passes()}.")
        print(f"Solvable with the narrow passages closed: {board.search(narrow=False)[0] is not None}.")
        print(" ".join(route))
        return
    print("Get A to a and B to b, with the umbrella in B's hands.")
    print(". awning   ~ rain (holder only)   : narrow (no umbrella)   # wall")
    print("AN = A north, BW = B west. Use N/E/S/W. P passes between adjacent awnings.")
    print("U undoes one action, R resets, Q quits.")
    state, past = board.start, []
    while True:
        board.display(state)
        print(f"{len(past)} actions")
        if state == board.goal:
            print("Two dry couriers. One borrowed umbrella.")
            return
        try:
            action = input("> ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if action == "Q": return
        if action == "R":
            state, past = board.start, []
        elif action == "U":
            if past: state = past.pop()
        elif action in (moves := dict(board.moves(state))):
            past.append(state)
            state = moves[action]
        else:
            print("That action is not available.")


if __name__ == "__main__":
    main()
