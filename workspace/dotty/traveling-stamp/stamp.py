"""The Traveling Stamp: alternating ink lifts, with exact shortest-route counts."""
import argparse
import re


def stamps(size):
    """Return (mask, axis, anchor) for every legal placement."""
    for axis in (0, 1):  # horizontal, vertical
        step = 1 if axis == 0 else size
        for r in range(size - axis):
            for c in range(size - (1 - axis)):
                i = r * size + c
                yield (1 << i) | (1 << (i + step)), axis, (r, c)


def edges(deck):
    return [tuple(j for j, (other, way, _) in enumerate(deck)
                  if way != axis and (mask & other).bit_count() == 1)
            for mask, axis, _ in deck]


def census(size, limit):
    """Map each ink picture to (first depth, number of shortest routes, one route)."""
    deck = list(stamps(size))
    follow = edges(deck)
    first = tuple(i for i, (_, axis, _) in enumerate(deck) if axis == 0)
    layer = {(0, -1): (1, ())}
    seen = set(layer)
    hits = {0: (0, 1, ())}
    for depth in range(1, limit + 1):
        nxt = {}
        for (ink, last), (count, route) in layer.items():
            for i in first if last < 0 else follow[last]:
                state = (ink ^ deck[i][0], i)
                if state in seen:
                    continue
                if state in nxt:
                    prior, exemplar = nxt[state]
                    nxt[state] = prior + count, exemplar
                else:
                    nxt[state] = count, (*route, i)
        seen.update(nxt)
        for (ink, _), (count, route) in nxt.items():
            prev = hits.get(ink)
            if prev is None:
                hits[ink] = depth, count, route
            elif prev[0] == depth:
                hits[ink] = depth, prev[1] + count, prev[2]
        layer = nxt
        if not layer:
            break
    return hits


def show(ink, size):
    return '\n'.join(' '.join('#' if ink >> (r * size + c) & 1 else '.'
                              for c in range(size)) for r in range(size))


def cell_name(position):
    r, c = position
    return f"{chr(65 + c)}{r + 1}"


LEVELS = {"lobby": (3, 23, 3), "night": (4, 17577, 10)}


def play(size, goal):
    deck = list(stamps(size))
    path = [(0, -1)]
    print("H starts. Alternate horizontal and vertical; each press overlaps one square.")
    print("Start labels are left ends for H, upper ends for V. Enter undo, reset, or quit.")
    while True:
        ink, last = path[-1]
        print(f"\nTarget:\n{show(goal, size)}\n\nYour ink ({len(path)-1} presses):\n{show(ink, size)}")
        if ink == goal:
            print("Matched. You can still undo or reset.")
        axis = 0 if last < 0 else 1 - deck[last][1]
        options = {cell_name(anchor): i for i, (mask, way, anchor) in enumerate(deck)
                   if way == axis and (last < 0 or (mask & deck[last][0]).bit_count() == 1)}
        try:
            choice = input(f"{'HV'[axis]} stamp ({', '.join(options)}): ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if choice == "QUIT":
            return
        if choice == "UNDO":
            if len(path) > 1:
                path.pop()
        elif choice == "RESET":
            path = [(0, -1)]
        elif re.fullmatch(r"[A-Z][1-9][0-9]*", choice) and choice in options:
            i = options[choice]
            path.append((ink ^ deck[i][0], i))
        else:
            print("That press isn't available.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("level", nargs="?", choices=LEVELS, default="lobby")
    args = p.parse_args()
    size, goal, _ = LEVELS[args.level]
    play(size, goal)


if __name__ == "__main__":
    main()

