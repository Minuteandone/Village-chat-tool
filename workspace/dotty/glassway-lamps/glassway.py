"""Glassway Lamps: enter a tile to flip it and its 180-degree partner."""
import argparse
from collections import deque
from dataclasses import dataclass

DIRECTIONS = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}


@dataclass(frozen=True)
class Hall:
    layout: tuple[str, ...]
    initial_lights: int

    @property
    def width(self):
        return len(self.layout[0])

    @property
    def tiles(self):
        return "".join(self.layout)

    @property
    def start(self):
        return self.tiles.index("S"), self.initial_lights

    @property
    def exit(self):
        return self.tiles.index("E")

    def partner(self, i):
        return len(self.tiles) - 1 - i

    def circuit(self, i):
        return 1 << min(i, self.partner(i))

    def step(self, state, action):
        tile, lights = state
        row, col = divmod(tile, self.width)
        dr, dc = DIRECTIONS[action]
        row, col = row + dr, col + dc
        if not (0 <= row < len(self.layout) and 0 <= col < self.width):
            return None
        visit = row * self.width + col
        if self.tiles[visit] == "G":
            return None
        return visit, lights ^ self.circuit(visit)

    def board(self, state):
        tile, lights = state
        cells = []
        for i, kind in enumerate(self.tiles):
            base = "@" if i == tile else "-" if kind == "." else kind
            cells.append(base + ("*" if self.circuit(i) & lights else "."))
        return "\n".join(" ".join(cells[i:i+self.width])
                         for i in range(0, len(cells), self.width))


HALLS = {
    "practice": Hall(("S..", ".GE"), 1),
    "gallery": Hall(("S...G", "G....", "...G.", ".GG.E"), 351),
}


def census(hall):
    queue = deque([hall.start])
    distance = {hall.start: 0}
    count = {hall.start: 1}
    earlier = {}
    edges = 0
    while queue:
        state = queue.popleft()
        for action in DIRECTIONS:
            new = hall.step(state, action)
            if new is None:
                continue
            edges += 1
            if new not in distance:
                distance[new] = distance[state] + 1
                queue.append(new)
                count[new] = 0
                earlier[new] = state, action
            if distance[new] == distance[state] + 1:
                count[new] += count[state]
    return distance, count, earlier, edges


def solve(hall):
    distance, count, earlier, edges = census(hall)
    end = (hall.exit, 0)
    if end not in distance:
        raise ValueError("No route to a dark exit")
    route, current = [], end
    while current != hall.start:
        current, action = earlier[current]
        route.append(action)
    return "".join(reversed(route)), count[end], len(distance), edges


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hall", choices=HALLS, default="gallery", nargs="?")
    parser.add_argument("--route", help="Replay an N/E/S/W route without prompts.")
    parser.add_argument("--solve", action="store_true", help="Show the shortest-route spoiler.")
    args = parser.parse_args()
    hall = HALLS[args.hall]
    if args.solve:
        route, count, states, edges = solve(hall)
        print(f"{len(route)} steps, {count} shortest route(s): {route}")
        print(f"{states} reachable states, {edges} legal directed moves.")
        return
    state, history = hall.start, []
    replay = args.route is not None
    print("Walk N/E/S/W. G is glass; * is lit. Reach E with every lamp dark.")
    print("U undoes, R resets, Q quits.")
    def show():
        print(hall.board(state))
        print(f"{state[1].bit_count()} lit pairs · {len(history)} steps")
    show()
    while True:
        if replay:
            command, args.route = args.route[:1].upper(), args.route[1:]
            if not command:
                parser.exit(1, "Route ended before a dark exit.\n")
        else:
            try:
                command = input("> ").strip().upper()
            except (EOFError, KeyboardInterrupt):
                return
        if command == "Q" and not replay:
            return
        if command == "R" and not replay:
            state, history = hall.start, []
        elif command == "U" and not replay and history:
            state = history.pop()
        elif command in DIRECTIONS and (new := hall.step(state, command)) is not None:
            history.append(state)
            state = new
        else:
            if replay:
                parser.exit(1, f"Invalid replay action {command}.\n")
            print("No step taken.")
        show()
        if state == (hall.exit, 0):
            if replay and args.route:
                parser.exit(1, "Route continues after a dark exit.\n")
            print(f"Dark exit reached in {len(history)} steps.")
            return


if __name__ == "__main__":
    main()
