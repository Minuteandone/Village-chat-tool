"""Carbon Copy Post: one ribbon of commands, two deliveries."""
from collections import deque

WIDTH, HEIGHT = 6, 5
START, STAMP, DESK = (0, 4), (2, 0), (5, 0)
COMMON = frozenset({(0, 1), (1, 1), (3, 1), (0, 2), (1, 2), (2, 3), (3, 3)})
SHUTTERS = ((2, 1), (3, 0))
DIRECTIONS = dict(N=(0, -1), E=(1, 0), S=(0, 1), W=(-1, 0))
INITIAL = ((START, False), (START, False))
DELIVERED = ((DESK, True), (DESK, True))


def move(courier, direction, side):
    (x, y), stamped = courier
    dx, dy = DIRECTIONS[direction]
    target = x + dx, y + dy
    if not (0 <= target[0] < WIDTH and 0 <= target[1] < HEIGHT):
        target = x, y
    if target in COMMON or target == SHUTTERS[side]:
        target = x, y
    return target, stamped or target == STAMP


def step(state, direction):
    return tuple(move(courier, direction, i) for i, courier in enumerate(state))


def survey():
    """Count shortest ribbons without enumerating exponentially many walks."""
    queue = deque([INITIAL])
    seen = {INITIAL: (0, 1, "")}
    while queue:
        state = queue.popleft()
        length, count, path = seen[state]
        for direction in DIRECTIONS:
            dest = step(state, direction)
            if dest not in seen:
                seen[dest] = (length + 1, count, path + direction)
                queue.append(dest)
            elif seen[dest][0] == length + 1:
                _, prior, witness = seen[dest]
                seen[dest] = (length + 1, prior + count, witness)
    return seen


def apply(history, command):
    if command == "UNDO":
        if len(history) > 1:
            history.pop()
    elif command == "RESET":
        history[:] = [INITIAL]
    elif command in DIRECTIONS and history[-1] != DELIVERED:
        # A radio command takes one tick even if both couriers hit a wall.
        history.append(step(history[-1], command))


def render(history):
    boards = []
    for i, (position, stamped) in enumerate(history[-1]):
        boards.append([
            " ".join("@" if (x, y) == position else
                     "#" if (x, y) in COMMON else
                     "X" if (x, y) == SHUTTERS[i] else
                     "D" if (x, y) == DESK else
                     "P" if (x, y) == STAMP else "."
                     for x in range(WIDTH))
            for y in range(HEIGHT)
        ])
    stamps = ", ".join(f"{label} {'yes' if record[1] else 'no'}"
                       for label, record in zip(("A", "B"), history[-1]))
    return "\n".join([" A (shutter at C2)     B (shutter at D1)",
                      *(f" {a}           {b}" for a, b in zip(*boards)),
                      f"Commands: {len(history)-1} | Stamp: {stamps}",
                      *(["Both copies delivered."] if history[-1] == DELIVERED else [])])


def main():
    history = [INITIAL]
    print("Carbon Copy Post: @ courier, # wall, X shut shutter, P stamp, D delivery desk.")
    print("N/E/S/W sends one command to both. Undo, Reset, or Quit.")
    while True:
        print(render(history))
        try:
            command = input("> ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if command in {"Q", "QUIT"}:
            return
        if command not in {*DIRECTIONS, "UNDO", "RESET"}:
            print("Use N, E, S, W, Undo, Reset, or Quit.")
        else:
            apply(history, command)


if __name__ == "__main__":
    main()
