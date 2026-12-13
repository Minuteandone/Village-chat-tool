"""Two Drops, Three Shims: a finite, fictional watershed puzzle."""
from itertools import combinations

WIDTH = 5
BED = (13, 11, 11, 13, 14,
       11, 9, 9, 12, 9,
       8, 8, 9, 8, 7,
       0, 8, 8, 7, 6,
       5, 6, 5, 4, 0)
SLOTS = (0, 2, 4, 6, 7, 11, 12, 22, 23)
SOURCES = (1, 3)
OUTLETS = (15, 24)
LIMIT = 3


def label(cell):
    r, c = divmod(cell, WIDTH)
    return f"{chr(ord('A') + c)}{r + 1}"


def neighbors(cell):
    r, c = divmod(cell, WIDTH)
    for rr, cc in ((r-1,c), (r,c-1), (r,c+1), (r+1,c)):
        if 0 <= rr < WIDTH and 0 <= cc < WIDTH:
            yield rr * WIDTH + cc


def heights(shims):
    selected = frozenset(shims)
    if not selected.issubset(SLOTS):
        raise ValueError("A shim needs a socket.")
    return tuple(h + (i in selected) for i,h in enumerate(BED))


def traces(shims=()):
    ground = heights(shims)
    def drip(start):
        route = [start]
        while route[-1] not in OUTLETS:
            at = route[-1]
            downhill = min(neighbors(at), key=ground.__getitem__)
            if ground[downhill] >= ground[at]:
                break
            route.append(downhill)
        return tuple(route)
    return tuple(drip(i) for i in SOURCES)


def delivered(routes):
    return tuple(r[-1] for r in routes) == OUTLETS


def wins():
    return tuple(s for n in range(LIMIT+1) for s in combinations(SLOTS,n)
                 if delivered(traces(s)))


def display(shims):
    ground = heights(shims)
    print("      A    B    C    D    E")
    for row in range(WIDTH):
        tiles = []
        for i in range(row*WIDTH,(row+1)*WIDTH):
            mark = ("↑" if i in shims else "*" if i in SLOTS else
                    "s" if i in SOURCES else "o" if i in OUTLETS else " ")
            tiles.append(f"{ground[i]:2}{mark}")
        print(f"{row+1:2}   "+"  ".join(tiles))
    print(f"{len(shims)}/{LIMIT} shims · * socket · ↑ raised · s start · o outlet")
    result = traces(shims)
    for i, path in enumerate(result):
        names = " → ".join(map(label,path))
        end = ("home" if path[-1]==OUTLETS[i] else
               "wrong outlet" if path[-1] in OUTLETS else "pooled")
        print(f"Drop {i+1}: {names} ({end}; wants {label(OUTLETS[i])})")
    if delivered(result):
        print("Both drops reached their own outlets!")


def play():
    history = [frozenset()]
    sockets = {label(i):i for i in SLOTS}
    print("TWO DROPS, THREE SHIMS · Send B1 to A4 and D1 to E5.")
    print("Lowest strictly lower neighbor wins; ties go N, W, E, S.")
    print("Type a socket such as A1 to toggle a shim. U undo, R reset, Q quit.")
    while True:
        selection = history[-1]
        display(selection)
        try:
            cmd = input("> ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            return
        if cmd == "Q":
            return
        if cmd == "R":
            history[:] = [frozenset()]
        elif cmd == "U":
            if len(history)>1:
                history.pop()
        elif cmd in sockets:
            cell = sockets[cmd]
            if cell not in selection and len(selection)==LIMIT:
                print("All three shims are in use. Lift one from its socket first.")
            else:
                history.append(selection ^ {cell})
        else:
            print("That isn't a shim socket.")


if __name__ == "__main__":
    play()
