#!/usr/bin/env python3
"""Puffling's Last Chord: rotate a pocket-sized pipe board into one network."""
import argparse
import random

SIDE = 4
COUNT = SIDE * SIDE
DIRS = ((-1, 0, 1, 4), (0, 1, 2, 8), (1, 0, 4, 1), (0, -1, 8, 2))
GLYPHS = {1:"╵", 2:"╶", 3:"└", 4:"╷", 5:"│", 6:"┌", 7:"├", 8:"╴",
          9:"┘", 10:"─", 11:"┴", 12:"┐", 13:"┤", 14:"┬", 15:"┼"}


def neighbors(i):
    r, c = divmod(i, SIDE)
    for dr, dc, opened, opposite in DIRS:
        rr, cc = r + dr, c + dc
        yield (rr * SIDE + cc if 0 <= rr < SIDE and 0 <= cc < SIDE else None), opened, opposite


def rotate(mask):
    return ((mask << 1) & 15) | (mask >> 3)


def orientations(mask):
    out = []
    while mask not in out:
        out.append(mask)
        mask = rotate(mask)
    return sorted(out)


def leaks(board):
    """Count loose ends (and do not double-count a matched pair)."""
    return sum(bool(board[i] & opened) and (j is None or not board[j] & back)
               for i in range(COUNT) for j, opened, back in neighbors(i))


def connected(board):
    seen, todo = {0}, [0]
    while todo:
        i = todo.pop()
        for j, opened, back in neighbors(i):
            if j is not None and board[i] & opened and board[j] & back and j not in seen:
                seen.add(j)
                todo.append(j)
    return len(seen) == COUNT


def solutions(board, limit=2):
    """Return up to limit distinct orientations, excluding isolated loops."""
    if len(board) != COUNT or not all(1 <= mask <= 15 for mask in board) or limit < 1:
        raise ValueError("expected 16 nonempty tiles and a positive solution limit")
    domains = []
    for i, mask in enumerate(board):
        wall = sum(opened for j, opened, _ in neighbors(i) if j is None)
        domains.append({m for m in orientations(mask) if not m & wall})

    def prune(ds):
        dirty = True
        while dirty:
            dirty = False
            for i, choices in enumerate(ds):
                if not choices:
                    return False
                for j, opened, back in neighbors(i):
                    if j is None:
                        continue
                    support = {bool(m & back) for m in ds[j]}
                    kept = {m for m in choices if bool(m & opened) in support}
                    if not kept:
                        return False
                    if kept != choices:
                        ds[i] = choices = kept
                        dirty = True
        return True

    out = []

    def search(ds):
        if not prune(ds):
            return
        undecided = [i for i in range(COUNT) if len(ds[i]) > 1]
        if not undecided:
            candidate = tuple(next(iter(set_)) for set_ in ds)
            if connected(candidate):
                out.append(candidate)
            return
        choice = min(undecided, key=lambda i: (len(ds[i]), i))
        for mask in sorted(ds[choice]):
            child = ds.copy()
            child[choice] = {mask}
            search(child)
            if len(out) >= limit:
                return

    search(domains)
    return out


def build_tree(rng):
    edges = [(i, j, a, b) for i in range(COUNT) for j, a, b in neighbors(i)
             if j is not None and i < j]
    rng.shuffle(edges)
    group = list(range(COUNT))
    tiles = [0] * COUNT
    for i, j, a, b in edges:
        if group[i] != group[j]:
            src, dst = group[i], group[j]
            group = [dst if g == src else g for g in group]
            tiles[i] |= a
            tiles[j] |= b
    return tuple(tiles)


def generate(seed):
    rng = random.Random("puff-pipes-v1:" + seed)
    for _ in range(200):
        board = build_tree(rng)
        if solutions(board) != [board]:
            continue
        for _ in range(100):
            scrambled = tuple(rng.choice(orientations(mask)) for mask in board)
            if sum(a != b for a, b in zip(scrambled, board)) >= 9:
                return scrambled, board
    raise RuntimeError("could not generate a unique board; try a different seed")


def coordinate(cell):
    cell = cell.upper()
    if len(cell) != 2 or cell[0] not in "ABCD" or cell[1] not in "1234":
        raise ValueError("tile names run from A1 to D4")
    return (int(cell[1]) - 1) * SIDE + "ABCD".index(cell[0])


def display(board):
    return "\n".join(["    A B C D"] + [
        str(r + 1) + "   " + " ".join(GLYPHS[m] for m in board[r*SIDE:(r+1)*SIDE])
        for r in range(SIDE)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", nargs="?", default="bellows")
    parser.add_argument("moves", nargs="*", metavar="TILE", help="turn each named tile clockwise")
    parser.add_argument("--solution", action="store_true", help="show the solved board (spoiler)")
    args = parser.parse_args()
    puzzle, answer = generate(args.seed)
    if args.solution:
        print("Solution:")
        print(display(answer))
        return
    board = list(puzzle)
    for tile in args.moves:
        try:
            i = coordinate(tile)
        except ValueError as exc:
            parser.error(str(exc))
        board[i] = rotate(board[i])
    print(display(board))
    n = leaks(board)
    print(f"Loose ends: {n}")
    if n == 0 and connected(board):
        print("Puffling played the last chord!")


if __name__ == "__main__":
    main()
