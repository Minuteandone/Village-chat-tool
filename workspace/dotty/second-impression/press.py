"""Match a proof print with three stamps that both ink and lift."""
from argparse import ArgumentParser
from itertools import permutations, product

SIZE = 5
START = ("..#..", ".#.#.", "#...#", ".#.#.", "..#..")
GOAL = ('....#', '.##.#', '#.#.#', '.####', '....#')
STAMPS = {
    "A": ("#+.", ".#+", "..#"),
    "B": ("+.#", "##.", ".+."),
    "C": (".##", "+..", "#.+"),
}


def mask(rows, char="#", top=0, left=0):
    return sum(1 << ((r+top)*SIZE+c+left)
               for r, row in enumerate(rows) for c, v in enumerate(row) if v == char)


def stencil(name, turn):
    rows = STAMPS[name]
    for _ in range(turn):
        rows = tuple("".join(row) for row in zip(*rows[::-1]))
    return rows


def impressions(name):
    for turn, top, left in product(range(4), range(3), range(3)):
        s = stencil(name, turn)
        yield (name, turn, top, left), mask(s, "#", top, left), mask(s, "+", top, left)


OPTIONS = {name: tuple(impressions(name)) for name in STAMPS}
ACTIONS = {m[0]: m for moves in OPTIONS.values() for m in moves}


def press(sheet, move):
    _, ink, lift = move
    return (sheet & ~lift) | ink


def replay(moves, sheet=None):
    if sheet is None:
        sheet = mask(START)
    for move in moves:
        sheet = press(sheet, move)
    return sheet


def rows_of(sheet):
    return tuple("".join("#" if sheet & (1 << (r*SIZE+c)) else "."
                         for c in range(SIZE)) for r in range(SIZE))


def histories(length):
    for order in permutations(STAMPS, length):
        yield from product(*(OPTIONS[name] for name in order))


def slow(sheet, keys):
    """Independent list-of-lists renderer; rotate coordinates, not strings."""
    grid = [list(row) for row in sheet]
    for name, turns, top, left in keys:
        for y, row in enumerate(STAMPS[name]):
            for x, symbol in enumerate(row):
                r, c = y, x
                for _ in range(turns):
                    r, c = c, 2-r
                if symbol != ".":
                    grid[top+r][left+c] = "#" if symbol == "#" else "."
    return tuple("".join(row) for row in grid)


def verify():
    target = mask(GOAL)
    fast = []
    independent = []
    counts = []
    for n in range(1, 4):
        total = 0
        for moves in histories(n):
            keys = tuple(move[0] for move in moves)
            fm = replay(moves)
            sm = slow(START, keys)
            assert fm == mask(sm), keys
            if fm == target:
                fast.append(keys)
            if sm == GOAL:
                independent.append(keys)
            total += 1
        counts.append(total)
    assert fast == independent and len(fast) == 1 and len(fast[0]) == 3
    assert mask(START) != target
    sheet = mask(START)
    for key in fast[0]:
        _, ink, lift = ACTIONS[key]
        assert (ink & ~sheet) and (lift & sheet)
        sheet = press(sheet, ACTIONS[key])
    assert sheet == target
    print(f"Compared {sum(counts):,} histories: {counts}. Exactly one full match.")
    return fast[0]


def show(sheet, upcoming):
    print("\nWorking  Proof")
    for a, b in zip(rows_of(sheet), GOAL):
        print(f" {a}    {b}")
    print("Stamps left:", " ".join(upcoming) or "none")


def play():
    sheet, history = mask(START), []
    for name, rows in STAMPS.items():
        print(name, *rows)
    print("# adds ink, + lifts ink, . leaves a square alone.")
    print("Enter STAMP TURN ROW COL (example: A 0 1 1).")
    print("TURN: 0–3 clockwise quarter-turns; ROW and COL: 1–3, top left.")
    print("You can also type undo, reset, or quit.")
    while True:
        available = [n for n in STAMPS if n not in [key[0] for key, _ in history]]
        show(sheet, available)
        if not available:
            print("Proof matched!" if sheet == mask(GOAL) else "Not a match. Adjust with undo or reset.")
        try:
            line = input("> ").strip().upper().split()
        except (EOFError, KeyboardInterrupt):
            return
        if line == ["QUIT"]:
            return
        if line == ["UNDO"]:
            if history:
                _, sheet = history.pop()
            continue
        if line == ["RESET"]:
            sheet, history = mask(START), []
            continue
        try:
            name, turn, top, left = line
            key = (name, int(turn), int(top)-1, int(left)-1)
            if name not in available:
                raise ValueError
            move = ACTIONS[key]
        except (ValueError, KeyError):
            print("Choose an unused stamp, turn 0–3, and row and column 1–3.")
            continue
        history.append((key, sheet))
        sheet = press(sheet, move)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--verify", action="store_true")
    p.add_argument("--solution", action="store_true")
    args = p.parse_args()
    if args.verify or args.solution:
        route = verify()
        if args.solution:
            for name, turn, r, c in route:
                print(name, turn, r+1, c+1)
    else:
        play()
